function dx = vehicle_7dof(t, x, p, driver)
%VEHICLE_7DOF  State derivative of the transient 7DOF vehicle model.
%   dx = vehicle_7dof(t, x, p, driver)
%
%   Reference implementation; python/vd7dof.py mirrors it line for line.
%   ISO 8855 (x fwd, y left, z up). Units SI.
%
%   State x (12):
%     1 vx        longitudinal velocity (body)      [m/s]
%     2 vy        lateral velocity (body)           [m/s]
%     3 r         yaw rate                          [rad/s]
%     4 phidot    roll rate                         [rad/s]
%     5 thetadot  pitch rate                        [rad/s]
%     6 zdot      heave velocity                    [m/s]
%     7 phi       roll angle                        [rad]
%     8 theta     pitch angle                       [rad]
%     9 z         heave position                    [m]
%    10 X         global position X                 [m]
%    11 Y         global position Y                 [m]
%    12 psi       yaw angle (global)                [rad]
%
%   driver: struct of handles steer(t,x), throttle(t,x), brake(t,x).

vx=x(1); vy=x(2); r=x(3); phidot=x(4); thetadot=x(5); zdot=x(6);
phi=x(7); theta=x(8); z=x(9); psi=x(12);
vx = max(vx, 1.0);                      % guard against /0 in slip angles

% ── Driver inputs ────────────────────────────────────────────────
delta = driver.steer(t,x);
thr   = driver.throttle(t,x);
brk   = driver.brake(t,x);

% ── Aerodynamics ─────────────────────────────────────────────────
q        = 0.5*p.rho*vx^2;              % dynamic pressure [Pa]
Fdrag    = q*p.CdA;                     % drag [N], opposes +x
DF_total = q*p.ClA;                     % total downforce [N]
DF_f     = p.aerobal*DF_total;          % front axle downforce
DF_r     = (1-p.aerobal)*DF_total;      % rear  axle downforce

% ── Longitudinal force (lumped) + ax estimate for load transfer ──
Fzr_axle = 2*p.Fzr_static + DF_r;                   % rear normal (approx)
Fx_cap   = min(p.Pmax/vx, p.mu_long*Fzr_axle);      % power & traction cap
Fx_drive = thr*Fx_cap;
Fx_brake = brk*p.mu_long*(p.m*p.g + DF_total);      % braking limited by grip
ax_est   = (Fx_drive - Fx_brake - Fdrag)/p.m;       % for load transfer
ay_est   = vx*r;                                    % centripetal (steady)

% ── Normal loads per wheel (5 load-transfer contributions) ───────
[FzFL,FzFR,FzRL,FzRR] = tire_loads(p, ax_est, ay_est, phi, theta, z, DF_f, DF_r);

% ── Slip angles (per axle) ───────────────────────────────────────
af = atan((vy + p.a*r)/vx) - delta;     % front
ar = atan((vy - p.b*r)/vx);             % rear

% ── Lateral tyre forces (per wheel, then per axle) ───────────────
Fyf = pacejka_lateral(af, FzFL, p) + pacejka_lateral(af, FzFR, p);
Fyr = pacejka_lateral(ar, FzRL, p) + pacejka_lateral(ar, FzRR, p);

% ── Body-frame force sums ────────────────────────────────────────
Fx_body = Fx_drive - Fx_brake - Fdrag - Fyf*sin(delta);
Fy_body = Fyf*cos(delta) + Fyr;

% ── Rigid-body translational accelerations ───────────────────────
vxdot = Fx_body/p.m + vy*r;             % m(vxdot - vy r) = Fx
vydot = Fy_body/p.m - vx*r;             % m(vydot + vx r) = Fy
ay    = vydot + vx*r;                   % true lateral accel [m/s²]

% ── Yaw ──────────────────────────────────────────────────────────
Mz   = p.a*Fyf*cos(delta) - p.b*Fyr;    % yaw moment [N·m]
rdot = Mz/p.Iz;

% ── Roll (sprung mass about roll axis) ───────────────────────────
Mroll   = p.msp*ay*p.h_roll_arm;
phiddot = (Mroll - (p.Kphi_f+p.Kphi_r)*phi - p.Cphi*phidot)/p.Ix;

% ── Pitch (longitudinal accel → load transfer / nose motion) ─────
Mpitch    = p.msp*ax_est*p.h_cg;
thetaddot = (Mpitch - p.Ktheta*theta - p.Ctheta*thetadot)/p.Iy;

% ── Heave (aero downforce compresses the car) ────────────────────
zddot = (-DF_total - p.Kheave*z - p.Cheave*zdot)/p.msp;

% ── Global kinematics ────────────────────────────────────────────
Xdot   = vx*cos(psi) - vy*sin(psi);
Ydot   = vx*sin(psi) + vy*cos(psi);
psidot = r;

dx = [vxdot; vydot; rdot; phiddot; thetaddot; zddot; ...
      phidot; thetadot; zdot; Xdot; Ydot; psidot];
end


% ═════════════════════════════════════════════════════════════════
function [FL,FR,RL,RR] = tire_loads(p, ax, ay, phi, theta, z, DF_f, DF_r)
%TIRE_LOADS  Per-wheel vertical load [N] from the 5 contributions:
%   static · longitudinal · lateral(geometric+elastic) · heave · pitch · aero
%   ISO: ay>0 (accel to left) → right wheels gain, left wheels lose.

% Longitudinal transfer (total between axles; +to rear for ax>0)
dFz_long = p.m*ax*p.h_cg/p.L;

% Lateral transfer per axle = geometric (roll centre) + elastic (roll angle)
dFz_lat_f = p.m*p.wf   *ay*p.hRC_f/p.tf + p.Kphi_f*phi/p.tf;
dFz_lat_r = p.m*(1-p.wf)*ay*p.hRC_r/p.tr + p.Kphi_r*phi/p.tr;

% Heave (equal all 4) and pitch (per axle)
dFz_heave   = -p.Kheave*z/4;
dFz_pitch_f = -p.Ktheta*theta/(2*p.L);
dFz_pitch_r =  p.Ktheta*theta/(2*p.L);

base_f = p.Fzf_static - dFz_long/2 + DF_f/2 + dFz_heave + dFz_pitch_f;
base_r = p.Fzr_static + dFz_long/2 + DF_r/2 + dFz_heave + dFz_pitch_r;

FL = max(0, base_f - dFz_lat_f);   % front-left  (inner if ay>0)
FR = max(0, base_f + dFz_lat_f);   % front-right (outer if ay>0)
RL = max(0, base_r - dFz_lat_r);
RR = max(0, base_r + dFz_lat_r);
end
