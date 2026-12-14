# Validation maneuvers

| Maneuver | Standard | Reveals | Status |
|---|---|---|---|
| Step-steer | ISO 7401 | yaw response time, overshoot, steady lateral g, roll gradient, body slip | implemented |
| Constant radius | ISO 4138 | understeer gradient (balance) | planned |
| Sine sweep | ISO 7401 (freq.) | yaw-rate gain and phase vs frequency | planned |
| Straight-line accel / brake | — | traction and power limits, pitch | planned |

## Step-steer — why the bands are what they are

- **Roll gradient.** Road cars ~3–5 deg/g; GT3 ~1–2; Formula Student ~1; F1 ~0.3–0.5
  (very stiff to keep the aero platform flat).
- **Yaw response (90 %).** Road cars 0.2–0.4 s; race cars faster; F1 ~0.05–0.15 s
  (high cornering stiffness, slicks plus downforce).
- **Lateral g at the preset speed.** Chosen sub-limit (~70 % of class capability) so
  the steady state is well defined.
- **Ordering.** Stiffer/lighter → less roll and faster yaw. A result that breaks the
  ordering is a model or preset error even if each band passes.
