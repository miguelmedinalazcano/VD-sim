# Stage 01 — Vehicle definition

One job: produce a complete, physically plausible car preset.

## Inputs
- Layer 3: `../../_config/conventions.md` — units, axes, parameter meanings
- Layer 3: `../../_config/cars/*.json` — existing presets as templates
- Layer 3: `references/` — public sources for the car class (datasheets, papers)
- Layer 4: the request (issue text, or `../../setup/questionnaire.md` answers)

## Process
1. Start from the closest existing preset in `_config/cars/`.
2. Fill every key. Public or measured values only — **never** proprietary or
   team-confidential data (that goes in a gitignored `private/` overlay).
3. Record where each non-obvious number came from in `_meta.source`.
4. Pick `maneuver.v0` and `maneuver.steer` so the step-steer lands near ~70 % of
   the class's lateral-g capability (sub-limit, steady).

## Outputs
- `../../_config/cars/<name>.json` — the preset
- `output/<name>_notes.md` — sources and assumptions, one line each

## Done when
- `python stages/02_physics/python/vd7dof.py <name>` runs and the result is inside
  the class bands you add to `stages/03_validation/`.

Agent: physics-dev
