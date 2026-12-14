# Stage 03 — Validation

One job: prove the model is right before anything is built on it.

## Inputs
- Layer 4: `../02_physics/output/*.json` — model results to check
- Layer 3: `references/maneuvers.md` — the maneuvers and what each reveals
- Layer 3: `references/matlab_*.json` — recorded MATLAB reference runs (with provenance)
- Layer 3: `../../_config/conventions.md`

## Process
1. Every maneuver has: a definition, a sanity band per car class, and (where a
   reference exists) a parity tolerance.
2. Bands come from physics and public data, never from "whatever the model
   currently outputs". Cite the reason in `references/maneuvers.md`.
3. Add or update tests in `../02_physics/python/test_vd7dof.py`.

## Outputs
- Tests, and `output/validation_<date>.md` — a short report: maneuver, car,
  metric, value, band, pass/fail.

## Checks in place
| Check | Tolerance |
|---|---|
| MATLAB ↔ Python parity (F1 step-steer) | 1 % (5 % on yaw-response time) |
| Class bands (F1 / FS / GT3) | see `test_vd7dof.py` `BANDS` |
| Speed-hold | exit speed within 3 % of entry |
| Physical ordering | roll gradient F1 < FS < GT3; yaw response F1 < GT3 |

## Done when
- New checks pass and the report lists each with its reason.

Agent: test-writer
