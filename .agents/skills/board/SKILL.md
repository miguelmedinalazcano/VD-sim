---
name: board
description: Read or update the VD-sim backlog and sprint board (a GitHub Project) — add stories/tasks/bugs, set sprint, status, priority, size, assignee, show the current sprint or backlog. Use for "/board", "add to the backlog", "move #12 to sprint 2", "what's in this sprint".
---

# /board — backlog and sprint board

All reads and writes go through `board.py` in this folder, run from the repo root:
`python3 -I .agents/skills/board/board.py …`. The project is set in `_config/board.json`.
For pure reads, use the `scout` agent.

```text
board.py show                       # current sprint by status, points per person
board.py show sprint 2 | backlog    # another sprint, or the ranked backlog
board.py sprints                    # sprint names and dates
board.py add "<title>" --type Story|Task|Bug [--stage NN] [--body-file f] [--prio P0|P1|P2] [--size N] [--sprint N|current|backlog]
board.py set #<n> [--status Todo|"In Progress"|Done] [--prio …|none] [--size N|none] [--sprint …] [--assignee U]
```

## Rules
- Status moves itself: a linked PR → In Progress, merge → Done. Set it by hand only for work without a PR.
- New items need a body before they enter a sprint: Story = "As a <driver/engineer> I want … so that …"
  + "Done when"; Task = goal + "Done when"; Bug = steps, expected, actual. No body yet → backlog with
  label `needs-refinement`.
- Tag the stage (`--stage 02` adds label `stage:02`) so `/wave` can route it.
- Before a batch (planning a sprint, moving > 3 items) show the plan as a table and wait for OK.
- Never close, delete or transfer issues from here. Add sprints (iterations) in the Project settings.
- After writing, show the result with `board.py show`.
