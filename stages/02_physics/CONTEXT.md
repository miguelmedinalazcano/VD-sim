# Stage 02 — Physics model

One job: the transient 7DOF model, kept in **parity** between MATLAB (reference)
and Python (port).

## Inputs
- Layer 3: `../../_config/conventions.md` — binding axes, units, signs, state vector
- Layer 3: `../../shared/equations.md` — the equations as implemented
- Layer 3: `../../_config/cars/*.json` — car presets
- Layer 3: `references/` — literature (Milliken RCVD, Pacejka)
- Layer 4: the issue describing the model change

## Process
1. Change the MATLAB file and the Python mirror **together**, line for line:
   `matlab/vehicle_7dof.m` ↔ `python/vd7dof.py:eom`. They must stay identical in math.
2. Update `../../shared/equations.md` if an equation changes.
3. Run the tests. If a result moves, explain why physically in the PR.

## Outputs
- Code in `matlab/` and `python/`
- `output/step_steer_<car>_python.json` (and `_matlab.json` where MATLAB is available)

## Done when
- `pytest stages/02_physics/python` passes (parity + bands + ordering).
- The PR states the physical reason for any change in a metric.

## Files
| File | Role |
|---|---|
| `matlab/car_params.m` | loads a preset + derived quantities |
| `matlab/vehicle_7dof.m` | equations of motion (reference) |
| `matlab/pacejka_lateral.m` | Magic Formula lateral tyre |
| `matlab/run_step_steer.m` | ISO 7401 step-steer + plots |
| `python/vd7dof.py` | Python port (eom, step-steer, metrics) |
| `python/test_vd7dof.py` | parity, bands, ordering |

Agent: physics-dev
