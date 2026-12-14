function m = run_step_steer(name)
%RUN_STEP_STEER  ISO 7401 step-steer transient-response test for a car preset.
%   m = run_step_steer('f1')   % or 'fs', 'gt3'
%
%   Holds speed with a throttle speed-hold, applies a steering step, and
%   reports the yaw and roll response. Writes a plot and a metrics JSON to
%   stages/02_physics/output/.

if nargin < 1, name = 'f1'; end
p = car_params(name);

% ── Maneuver (from the preset) ───────────────────────────────────
v0    = p.maneuver.v0;      % entry speed [m/s]
dstep = p.maneuver.steer;   % steering step [rad]
tstep = 0.5;                % step time [s]
tend  = 4.0;

% Speed-hold: feed-forward cancels drag at v0, P-term corrects the rest.
thr_ff = drag_feedforward(p, v0);
driver.steer    = @(t,x) dstep*(t >= tstep);
driver.throttle = @(t,x) min(1, max(0, thr_ff + 5*(v0 - x(1))/v0));
driver.brake    = @(t,x) 0.0;

x0 = zeros(12,1);  x0(1) = v0;

% ── Integrate ────────────────────────────────────────────────────
opts  = odeset('RelTol',1e-6, 'AbsTol',1e-8, 'MaxStep',0.01);
[T,X] = ode45(@(t,x) vehicle_7dof(t,x,p,driver), [0 tend], x0, opts);

% ── Metrics ──────────────────────────────────────────────────────
m = step_metrics(T, X, p, tstep);
m.car = name;

fprintf('\n=== STEP-STEER — %s ===\n', p.name);
fprintf('Entry speed:        %.0f km/h   steer step %.3f rad\n', v0*3.6, dstep);
fprintf('Lateral accel:      %.3f g\n', m.ay_ss_g);
fprintf('Yaw rate:           %.2f deg/s\n', m.r_ss_degs);
fprintf('Body slip beta:     %.2f deg\n', m.beta_ss_deg);
fprintf('Roll angle:         %.3f deg\n', m.roll_ss_deg);
fprintf('Roll gradient:      %.3f deg/g\n', m.roll_grad_degpg);
fprintf('Yaw response (90%%): %.3f s\n', m.t_yaw90);
fprintf('Final speed:        %.1f km/h\n', m.v_end_kmh);

% ── Outputs (Layer 4) ────────────────────────────────────────────
here = fileparts(mfilename('fullpath'));
out  = fullfile(fileparts(here), 'output');
fid  = fopen(fullfile(out, ['step_steer_' name '_matlab.json']), 'w');
fprintf(fid, '%s', jsonencode(m, 'PrettyPrint', true));
fclose(fid);

vx = X(:,1); r = X(:,3); phi = X(:,7);
ayg = (gradient(X(:,2), T) + vx.*r)/p.g;
fig = figure('Visible','off','Position',[0 0 1150 760]);
subplot(2,3,1); plot(T, rad2deg(r), 'LineWidth',1.6); grid on; xline(tstep,'k--');
  xlabel('Time [s]'); ylabel('Yaw rate [deg/s]'); title('Yaw rate');
subplot(2,3,2); plot(T, ayg, 'r', 'LineWidth',1.6); grid on; xline(tstep,'k--');
  xlabel('Time [s]'); ylabel('a_y [g]'); title('Lateral acceleration');
subplot(2,3,3); plot(T, rad2deg(phi), 'Color',[0 .5 0], 'LineWidth',1.6); grid on;
  xlabel('Time [s]'); ylabel('\phi [deg]'); title('Roll angle');
subplot(2,3,4); plot(T, rad2deg(atan2(X(:,2), vx)), 'm', 'LineWidth',1.6); grid on;
  xlabel('Time [s]'); ylabel('\beta [deg]'); title('Body slip angle');
subplot(2,3,5); plot(T, vx*3.6, 'LineWidth',1.6); grid on;
  xlabel('Time [s]'); ylabel('Speed [km/h]'); title('Speed (held)');
subplot(2,3,6); plot(X(:,10), X(:,11), 'LineWidth',1.6); grid on; axis equal;
  xlabel('X [m]'); ylabel('Y [m]'); title('Trajectory');
sgtitle(sprintf('%s — Step-steer (7DOF)', p.name), 'FontWeight','bold');
exportgraphics(fig, fullfile(out, ['step_steer_' name '.png']), 'Resolution',110);
end


function thr = drag_feedforward(p, v)
%DRAG_FEEDFORWARD  Throttle fraction that cancels aero drag at speed v.
q      = 0.5*p.rho*v^2;
Fx_cap = min(p.Pmax/v, p.mu_long*(2*p.Fzr_static + (1 - p.aerobal)*q*p.ClA));
thr    = (q*p.CdA)/Fx_cap;
end


function m = step_metrics(T, X, p, tstep)
%STEP_METRICS  Steady-state (last 0.5 s) and transient step-steer metrics.
vx = X(:,1); vy = X(:,2); r = X(:,3); phi = X(:,7);
ay = gradient(vy, T) + vx.*r;
ss = T > (T(end) - 0.5);

m.ay_ss_g         = mean(ay(ss))/p.g;
m.r_ss_degs       = rad2deg(mean(r(ss)));
m.beta_ss_deg     = rad2deg(mean(atan2(vy(ss), vx(ss))));
m.roll_ss_deg     = rad2deg(mean(phi(ss)));
m.roll_grad_degpg = m.roll_ss_deg/m.ay_ss_g;
m.v_end_kmh       = vx(end)*3.6;

post   = find(T >= tstep);
rbase  = r(post(1));
target = rbase + 0.9*(mean(r(ss)) - rbase);
hit    = post(find(r(post) >= target, 1));
m.t_yaw90 = T(hit) - tstep;
end
