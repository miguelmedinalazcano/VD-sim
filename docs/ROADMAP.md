# Roadmap

## M0 — Foundations ✅
- 7DOF model, MATLAB reference + Python port, in parity
- Car presets F1 / FS / GT3 as JSON (single source of truth)
- Step-steer validation, class bands, ordering; CI
- ICM workspace + Orca agents and skills

## M1 — 7DOF car + HUD (current)
- **04** Plain C++17 port of the model, fixed-step RK4, parity with Python within 1 %
- **05** UE5 project on the runtime machine; `UVD7DOFMovementComponent` drives the pawn;
  keyboard + wheel input; flat test track
- **06** HUD: speed, ax/ay, yaw rate, β, roll, inputs, rolling g-g diagram
- **03** Scripted step-steer in Unreal reproduces Python within 2 %

## M2 — Combined-slip tyre
- Longitudinal Pacejka + friction ellipse; wheel spin dynamics
- Validation: straight-line accel/brake, constant radius (understeer gradient)

## M3 — Real track and lap timing
- Track import (centreline + width), sector and lap timing, g-g replay

## M4 — Setup and telemetry tooling
- Change setup live (springs, ARBs, aero balance); log runs to CSV; compare runs
