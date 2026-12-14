# 0001 — Folder structure: ICM stages + Orca waves

**Status:** accepted · 2026-12-14

## Context
VD-sim is built mostly by AI agents under human supervision. Agents perform worse
when their context is full of irrelevant material, and humans need to see and edit
what agents produce between steps.

## Decision
Organise the repo with **Interpretable Context Methodology** (Van Clief & McDermott,
arXiv:2603.16021): five context layers (`CLAUDE.md` → `CONTEXT.md` → stage
`CONTEXT.md` → `_config/`, `shared/`, `references/` → `output/`), numbered stages
`01`–`06`, one job per stage, and an Inputs table in every stage contract that names
exactly which files to load.

Add **Orca waves** on top for what ICM leaves out — concurrency: one worker per issue in
its own worktree, scoped to one stage, cross-reviewed by a different agent, merged after
an evidence gate.

Keep agents and skills in `.agents/` (read by Codex and Orca) with `.claude/` symlinks
(read by Claude Code), so every tool sees the same files.

## Consequences
- Changing the workflow means editing markdown, not code.
- A worker's context stays small (identity + routing + one stage + its listed inputs).
- Stages must stay genuinely separable; a change that spans stages is split by `tech-lead`.
- Car presets live in `_config/cars/` as JSON so MATLAB, Python and C++ share one source.
