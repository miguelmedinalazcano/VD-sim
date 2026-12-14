# Stage 04 — Real-time model

One job: a fixed-step C++ implementation of the 7DOF model that runs inside the
game loop and matches the validated Python model.

## Inputs
- Layer 3: `../../shared/equations.md` — the equations to port
- Layer 3: `../../_config/conventions.md`, `../../_config/cars/*.json`
- Layer 4: `../02_physics/python/vd7dof.py` — the reference implementation
- Layer 4: `../03_validation/output/` — the latest validation report

## Process
1. Port `eom` to plain C++17 (no Unreal types) in `output/vd7dof/` so it builds
   and tests on any machine, including CI.
2. Integrate with a **fixed step** (RK4, 1 kHz physics sub-steps inside the
   frame) — the game loop needs determinism, not adaptive steps.
3. Load presets from the same JSON files.
4. Check against Python: same maneuver, same preset → metrics within 1 %.

## Outputs
- `output/vd7dof/` — header + source + a small test executable
- `output/parity_<date>.md` — C++ vs Python metrics

## Done when
- C++ step-steer metrics match Python within 1 % for every preset.
- One physics step costs < 50 µs on the runtime machine (budget for 1 kHz).

Agent: unreal-dev
