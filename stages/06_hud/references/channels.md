# HUD channels (M1)

| Channel | Unit | Source (model state) | Rate |
|---|---|---|---|
| Speed | km/h | `hypot(vx, vy) * 3.6` | every frame |
| Longitudinal accel | g | `(vx_dot - vy*r) / g` | every frame |
| Lateral accel | g | `(vy_dot + vx*r) / g` | every frame |
| Yaw rate | deg/s | `r` | every frame |
| Body slip β | deg | `atan2(vy, vx)` | every frame |
| Roll | deg | `phi` | every frame |
| Steer / throttle / brake | rad / % / % | driver inputs | every frame |
| g-g diagram | g | (ay, ax) history, 10 s | every frame |

Signs follow ISO 8855 (left turn → +ay, +r). Display convention may flip for the
driver's view, but logs keep ISO signs.
