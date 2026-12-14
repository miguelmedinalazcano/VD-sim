---
name: wave
description: Run a wave of VD-sim issues with supervised Orca workers — one worktree, branch and PR per issue, a different agent cross-reviews each PR, security-reviewed when sensitive, merged only after an evidence gate. Use for "/wave 12 14 15", "start the next wave", "dispatch these issues".
---

# /wave — supervised issue wave

You are the **coordinator**: route, wait, review and report. Workers write code; you don't.
Load the Orca `orchestration` skill first (`orca skills get orchestration`) and follow its loop.

1. Read [reference/routing.md](reference/routing.md) (tiers, agent and model per issue).
2. Read [reference/operations.md](reference/operations.md) (prepare, dispatch, review, merge, cleanup).
3. Prepare: keep only issues with clear "Done when" criteria that aren't already shipped.
4. Dispatch one worker per issue in a fresh worktree. Each worker gets a self-contained spec
   that points at **one stage's `CONTEXT.md`** (ICM: the worker loads only that stage).
5. Review every PR with the *other* agent; security review when the PR touches CI, scripts,
   agents, dependencies or settings.
6. Merge only after the evidence gate. Report one line per issue, then clean up.

Input: issue numbers, optionally `@claude` / `@codex` per issue, and `manual` to ask before each merge.

## Stop conditions
Max 2 fix rounds per issue (3rd escalates to the human). Max one fresh restart per issue.
Stop dispatching after 3 failed workers in the wave and ask the human.
