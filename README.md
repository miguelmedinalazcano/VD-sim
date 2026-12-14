# VD-sim — Real-time Vehicle Dynamics Simulator

An open-source **real-time vehicle dynamics simulator**. A validated transient
7DOF vehicle model drives a car in **Unreal Engine**, with a live **telemetry
HUD** — for any car class: Formula 1, Formula Student, GT3, road.

Most driving software runs arcade or black-box physics. VD-sim puts a
literature-grounded model — Pacejka tyres, five load-transfer contributions,
aerodynamics, roll/pitch/heave — behind a real-time front-end, so you see and feel
genuine vehicle behaviour the way an engineer analyses it.

## Status

| Piece | State |
|---|---|
| 7DOF model — MATLAB reference + Python port | ✅ in parity (≤ 0.2 % on steady-state metrics) |
| Car presets — F1, FS, GT3 (generic public values) | ✅ |
| Validation — step-steer (ISO 7401), class bands, ordering | ✅ 8 tests in CI |
| Real-time C++ port | ⏳ M1 |
| Unreal Engine scene + HUD | ⏳ M1 |

## Quick start

```bash
pip install -r requirements.txt
python stages/02_physics/python/vd7dof.py f1     # step-steer metrics for a preset (f1 | fs | gt3)
pytest stages/02_physics/python                   # parity, bands, ordering
```

MATLAB: `addpath('stages/02_physics/matlab'); run_step_steer('f1')`

Step-steer at each preset's reference speed:

| | F1 (180 km/h) | FS (60 km/h) | GT3 (150 km/h) |
|---|---|---|---|
| Lateral accel | 2.54 g | 1.05 g | 1.25 g |
| Roll gradient | 0.39 deg/g | 1.00 deg/g | 1.29 deg/g |
| Yaw response (90 %) | 0.078 s | 0.092 s | 0.182 s |

## How the repo is organised

The folder structure **is** the agent architecture, following
[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) (ICM): numbered
stages, each with a `CONTEXT.md` contract, so a human or an AI agent loads only the
context one step needs.

```
CLAUDE.md        Layer 0 — where am I (AGENTS.md links here)
CONTEXT.md       Layer 1 — which stage handles my task
_config/         Layer 3 — conventions, team rules, model routing, car presets
shared/          Layer 3 — equations, glossary
stages/
  01_vehicle/    define a car             ┐  each: CONTEXT.md (Layer 2)
  02_physics/    the 7DOF model           │        references/ (Layer 3)
  03_validation/ prove it                 │        output/     (Layer 4)
  04_realtime/   fixed-step C++ port      │
  05_unreal/     drive it (UE5)           │
  06_hud/        see it                   ┘
.agents/         agent roles and skills (/wave, /stage, /board, /groom); .claude/ links here
scripts/         deterministic helpers
setup/           onboarding questionnaire for a new car
docs/            design, roadmap, decisions
```

Development runs as supervised multi-agent waves in Orca:
one issue → one worker in its own worktree → a different agent reviews → merge after CI.
See `.agents/skills/wave/`.

## Contributing

Read `CLAUDE.md`, then `_config/team-rules.md`. Start from an issue with a "Done when" list.
Public or measured data only — never proprietary car data.

## License

MIT — see [LICENSE](LICENSE).
