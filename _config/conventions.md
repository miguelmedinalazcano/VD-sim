# Physics conventions (binding)

Applies identically to MATLAB, Python and C++. A change here is a breaking change.

## Axes and signs — ISO 8855
- x forward, y left, z up (vehicle and world frames).
- `phi > 0`: roll to the driver's right. `theta > 0`: nose up. `psi > 0`, `r > 0`: yaw left (CCW from above).
- Lateral acceleration `ay > 0` points left → the **right** wheels are the outer, loaded side.

## Units
SI throughout: kg, m, s, N, rad. Speeds in m/s inside the model; km/h only for display.
Angles are **radians** everywhere inside the model; degrees only for display.

## Tyre
`pacejka_lateral(alpha, Fz)`: alpha in radians, **SAE sign** — alpha > 0 gives Fy < 0.
Peak μ = D. Lateral only so far (no longitudinal slip, no friction ellipse — see roadmap M2).

## State vector (12)
| # (MATLAB / Python) | Symbol | Meaning | Unit |
|---|---|---|---|
| 1 / 0 | vx | longitudinal velocity, body | m/s |
| 2 / 1 | vy | lateral velocity, body | m/s |
| 3 / 2 | r | yaw rate | rad/s |
| 4 / 3 | phi_dot | roll rate | rad/s |
| 5 / 4 | theta_dot | pitch rate | rad/s |
| 6 / 5 | z_dot | heave velocity | m/s |
| 7 / 6 | phi | roll | rad |
| 8 / 7 | theta | pitch | rad |
| 9 / 8 | z | heave (+ up) | m |
| 10 / 9 | X | global x | m |
| 11 / 10 | Y | global y | m |
| 12 / 11 | psi | global yaw | rad |

## Car preset keys (`_config/cars/*.json`)
| Key | Meaning | Unit |
|---|---|---|
| m, wf | total mass, front weight fraction | kg, – |
| L, tf, tr | wheelbase, front/rear track | m |
| h_cg, h_sprung, Rw | CoG height, sprung CoG height, loaded wheel radius | m |
| Ix, Iy, Iz | roll, pitch, yaw inertia | kg·m² |
| hRC_f, hRC_r | roll-centre heights | m |
| Kphi_f, Kphi_r, Ktheta | roll (per axle), pitch stiffness | N·m/rad |
| Kheave | heave stiffness | N/m |
| Cphi, Ctheta, Cheave | roll, pitch, heave damping | N·m·s/rad, N·s/m |
| B, C, D, E | Pacejka lateral coefficients | – |
| rho, CdA, ClA, aerobal | air density, drag area, downforce area, front share of downforce | kg/m³, m², m², – |
| Pmax, mu_long | peak power, longitudinal grip coefficient | W, – |
| maneuver.v0, maneuver.steer | step-steer entry speed and steering step | m/s, rad |

Derived (computed in code, never stored): `a = L(1−wf)`, `b = L·wf`, `msp = 0.9·m`,
static Fz per wheel, roll-axis height, roll moment arm.

## Unreal mapping (stage 05 only)
Unreal is x fwd, **y right**, z up, **cm**: `X_ue = 100·X`, `Y_ue = −100·Y`, `yaw_ue = −psi`.
Convert in one place, never inside the model.
