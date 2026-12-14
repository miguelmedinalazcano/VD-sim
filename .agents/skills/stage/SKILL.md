---
name: stage
description: Run one VD-sim pipeline stage step by step, ICM style — load only that stage's contract and the files its Inputs table lists, do its one job, write to its output folder, and stop at the review gate. Use for "/stage 02", "run the validation stage", "work on the HUD stage".
---

# /stage NN — run one stage

1. Read `CLAUDE.md` (Layer 0) and `CONTEXT.md` (Layer 1).
2. Open `stages/NN_*/CONTEXT.md` (Layer 2). Load **only** the Layer 3 and Layer 4 files its
   Inputs table lists — not the rest of the repo.
3. Do the stage's Process. Layer 3 files are constraints to follow; Layer 4 files are input to transform.
4. Write results where its Outputs section says (usually `stages/NN_*/output/`).
5. Check its "Done when" list by running what it names (e.g. `pytest stages/02_physics/python`).
6. **Review gate:** stop and show the human what landed in `output/` with a short summary.
   The next stage reads whatever the human leaves there — every output is an edit surface.

If the task spans several stages, run them in order (01 → 06), one gate per stage. For many
independent issues at once, use `/wave` instead.
