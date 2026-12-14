# Wave routing

## Tiers (dependency order)
Give every issue a tier and say it in the plan line. Tier 0 has no dependency and runs in
parallel; tier 1 needs a tier-0 PR merged first; and so on. The stage pipeline sets the order:
`01_vehicle → 02_physics → 03_validation → 04_realtime → 05_unreal → 06_hud`. An issue that
changes the model (02) goes before issues that port or display it (04–06).

Issues that would edit the same files run one after another; the rest run in parallel.

## Agent and model
- `@claude` / `@codex` in the input wins.
- Physics (stages 01–03): Claude, Sonnet (Opus if the issue rewrites the EOM or crosses stages).
- Real-time / Unreal / HUD (04–06): alternate Claude and Codex, Claude first.
- At most one Opus builder per wave. Never Haiku for code.
- If `codex` isn't on PATH, or the human says "claude only", use Claude for all.
- On a usage limit: drop Opus to Sonnet, then move remaining issues to the other agent.

Say the assignment (issue → tier, agent, model, review tier) in one line before dispatching.

## Review tier
- **Standard**: everything not High. Cross-review by the other agent.
- **High**: `.github/`, `scripts/`, `.agents/`, `_config/team-rules.md`, dependency files,
  settings, secrets. Cross-review **plus** an Opus `security-reviewer`, and the human merges.
When unsure, take High.
