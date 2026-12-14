---
name: groom
description: Groom the VD-sim backlog with one supervised Orca planning worker — refine the next stories with acceptance criteria and a stage tag, add what the current milestone is missing, propose the next sprint. Proposes first; changes the board only after the human approves. Use for "/groom", "refine the backlog", "plan the next sprint".
---

# /groom — supervised backlog grooming

You are the coordinator: dispatch one planning worker, show its proposal, relay the decision.
You don't edit the board yourself. Load the Orca `orchestration` skill first.

## 1. Dispatch
```text
orca orchestration run-create --objective "Backlog grooming <YYYY-MM-DD>" --json
orca orchestration worker-start --spec "<spec>" --task-title "groom backlog" \
  --worktree new-top-level --name groom-<YYYY-MM-DD> --agent claude --model sonnet --json
```
Spec: "Follow `.agents/skills/groom/worker.md`. Phase: **propose**. Today: <date>."
Raw issue text never goes in a spec unquoted (`scripts/untrusted.py`).

## 2. Show the proposal
Show the worker's tables and open questions as they came. Ask per section: apply all, apply some
(by number), or drop.

## 3. Apply (only after an explicit OK)
Send to the same worker: "Phase: **apply**. Approved: <items>. Everything else is dropped."
It writes the approved board changes and opens one docs PR for `docs/ROADMAP.md` edits.

## 4. Close
Show the final `board.py show` and the PR link (merge on the human's OK). Release the worker and
remove its worktree.
