# Stage 06 — Telemetry HUD

One job: show the model's state live, the way an engineer reads telemetry.

## Inputs
- Layer 4: `../05_unreal/` — the movement component's public state
- Layer 3: `references/channels.md` — channel list, units, update rates
- Layer 3: `../../_config/conventions.md`

## Process
1. Read state from the movement component each frame; never recompute physics.
2. Channels (M1): speed [km/h], ax and ay [g], yaw rate [deg/s], body slip β [deg],
   roll [deg], steer / throttle / brake.
3. A rolling g-g diagram (last 10 s) with the current point highlighted.
4. Optional CSV logging of the same channels for offline analysis.

## Outputs
- HUD widget (UMG) in the UE project
- `output/hud_<date>.png` — screenshot for review

## Done when
- All M1 channels update every frame; values match the model state exactly.
- g-g diagram reads correctly during a step-steer (point moves out along +ay).

Agent: unreal-dev
