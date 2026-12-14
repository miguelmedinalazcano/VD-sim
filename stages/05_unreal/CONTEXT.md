# Stage 05 — Unreal Engine

One job: a drivable UE5 scene whose car is moved by the real-time 7DOF model,
not by Chaos Vehicle.

**Runs on the runtime machine** (Windows + NVIDIA GPU). The macOS "brain"
machine authors code and docs; the Unreal editor, builds and play sessions
happen on the runtime machine. Git bridges them (Unreal assets via Git LFS).

## Inputs
- Layer 4: `../04_realtime/output/vd7dof/` — the C++ model
- Layer 3: `../../_config/conventions.md` — ISO 8855 ↔ Unreal axes (see below)
- Layer 3: `references/` — UE docs and decisions for this project

## Process
1. UE5 C++ project in `VDSim/` (created on the runtime machine).
2. `UVD7DOFMovementComponent` owns the model state, steps it at a fixed rate,
   and writes the pawn transform each frame. Input (keyboard, wheel) → steer,
   throttle, brake.
3. **Axes:** ISO 8855 is x fwd, y left, z up, metres. Unreal is x fwd, **y right**,
   z up, **centimetres**. Convert in one place only: `Y_ue = -Y_iso * 100`,
   `X_ue = X_iso * 100`, `yaw_ue = -psi_iso`.

## Outputs
- `VDSim/` project source (build artifacts gitignored)
- `output/playtest_<date>.md` — what was driven, frame time, issues seen

## Done when (M1)
- A car drives on a flat track at a steady 60 fps with the model at 1 kHz.
- A scripted step-steer in Unreal reproduces the Python metrics within 2 %.

Agent: unreal-dev
