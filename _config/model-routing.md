# Model routing

Use the cheapest model that does the job well. Sessions default to Sonnet.

| Work | Agent | Model |
|---|---|---|
| Search, read CI logs, list issues/PRs, summarize long files | scout | Haiku |
| Split an issue, design, architecture, final review | tech-lead | Opus |
| Model equations, presets, MATLAB↔Python parity | physics-dev | Sonnet (Opus if the change crosses stages or rewrites the EOM) |
| C++ real-time port, Unreal, HUD | unreal-dev | Sonnet |
| Tests, validation bands, maneuvers | test-writer | Sonnet |
| Review of CI, scripts, agents, deps, settings | security-reviewer | Opus |

## In a `/wave`
- Builders: Sonnet by default; at most one Opus builder per wave (design-heavy work).
- Reviewers: the *other* agent reviews (Claude builds → Codex reviews, and vice versa).
  If Codex is not available, a Claude Opus `tech-lead` reviews.
- Never use Haiku for code.
- On a usage limit: drop Opus builders to Sonnet, then move remaining issues to the other agent.
