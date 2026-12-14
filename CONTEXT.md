# Layer 1 — task routing

Find your task, go to its stage, read **only** that stage's `CONTEXT.md` and the
files its Inputs table names.

| If you want to… | Go to | Default agent |
|---|---|---|
| Add a new car or change a car's parameters | `stages/01_vehicle/` | physics-dev |
| Change the equations of motion, tyre, aero or load transfer | `stages/02_physics/` | physics-dev |
| Add a test maneuver, sanity band or parity check | `stages/03_validation/` | test-writer |
| Port or tune the real-time (C++, fixed-step) model | `stages/04_realtime/` | unreal-dev |
| Work on the UE5 project (pawn, track, input, camera) | `stages/05_unreal/` | unreal-dev |
| Work on the telemetry HUD | `stages/06_hud/` | unreal-dev |
| Plan, split an issue, decide an approach | `docs/` + the affected stage | tech-lead |
| Search the repo, read CI logs, summarize | anywhere, read-only | scout |
| Review a risky change (CI, secrets, deps, settings) | the PR | security-reviewer |

## Pipeline order

```
01_vehicle → 02_physics → 03_validation → 04_realtime → 05_unreal → 06_hud
   (car)       (model)       (prove it)     (make it fast)  (drive it)   (see it)
```

Each stage reads the previous stage's `output/`. A human can edit any `output/`
file before the next stage runs — every output is an edit surface.

## Shared reference (Layer 3)

- `_config/conventions.md` — axes, units, signs, state vector (binding)
- `_config/team-rules.md` — how work flows: issue → PR → review → merge
- `_config/model-routing.md` — which agent and model does what
- `_config/cars/*.json` — car presets (single source of truth for MATLAB, Python, C++)
- `shared/equations.md` — the model's equations
- `shared/glossary.md` — terms

## Parallel work

Many issues at once → `/wave` (Orca workers, one worktree per issue, cross-review).
One stage, step by step → `/stage NN`. Backlog → `/board`, `/groom`.
