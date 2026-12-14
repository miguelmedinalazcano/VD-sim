# VD-sim — Design

## Vision

A real-time simulator where a **physically validated** vehicle model — not game
physics — drives a car in Unreal Engine, with engineering-grade telemetry. The
same transient 7DOF model used for offline handling analysis runs the car you
drive. Car-agnostic through presets in `_config/cars/`.

## System architecture

```
     macOS — "the brain"                         Windows+NVIDIA — "the runtime"
 ┌───────────────────────────────────┐       ┌───────────────────────────────────┐
 │ 01 vehicle  presets (JSON)         │       │ 05 unreal  UE5 project            │
 │ 02 physics  MATLAB ↔ Python        │  git  │   pawn + VD7DOF movement component│
 │ 03 validation  tests, CI           │ ────▶ │   track, camera, wheel input      │
 │ 04 realtime  C++ (plain, testable) │       │ 06 hud     live telemetry (UMG)   │
 │ agents, docs, board                │       │                                   │
 └───────────────────────────────────┘       └───────────────────────────────────┘
```

- **One model, three languages.** MATLAB is the reference, Python the tested port,
  C++ the real-time port. All read the same JSON presets and must agree within 1 %.
- **Unreal provides** rendering, the game loop, input, track and camera, and
  **delegates the car's motion** to the 7DOF integrator (fixed-step RK4, 1 kHz).
- **HUD** reads the model state each frame and never recomputes physics.

## Why the folder structure looks like this

ICM (Van Clief & McDermott, 2026) replaces orchestration code with folders:
numbered stages, a `CONTEXT.md` contract per stage, reference material (stable)
separated from working artifacts (per run). An agent loads only one stage's
context — a few thousand tokens instead of the whole repo.

ICM is sequential by design. VD-sim adds **Orca waves** for parallelism: many issues
at once, each worker scoped to one stage's context. See
`docs/decisions/0001-icm-plus-orca.md`.

## Physics model

See `shared/equations.md` (equations) and `_config/conventions.md` (binding axes,
units, signs, state vector, preset keys).

## Milestones

See `docs/ROADMAP.md`.
