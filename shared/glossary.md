# Glossary

| Term | Meaning |
|---|---|
| 7DOF | Body longitudinal, lateral, yaw, roll, pitch, heave + global pose; 12 states |
| Body slip β | atan2(vy, vx): angle between heading and velocity |
| Slip angle α | angle between a tyre's heading and its velocity |
| Load transfer | change of vertical tyre load caused by acceleration (long/lat), roll, pitch, heave |
| Roll gradient | steady roll angle per g of lateral acceleration [deg/g] |
| Yaw response time | time after a steer step to reach 90 % of the steady yaw rate |
| Understeer gradient | extra steering needed per g of lateral accel (constant-radius test) |
| ClA / CdA | downforce / drag coefficient × reference area [m²] |
| Aero balance | share of downforce on the front axle |
| Parity | MATLAB, Python and C++ give the same metrics within tolerance |
| Preset | a car's parameter set in `_config/cars/<name>.json` |
| Stage | a numbered folder with one job and a `CONTEXT.md` contract |
| Wave | a batch of issues run in parallel by supervised Orca workers |
| Brain / runtime | macOS authoring machine / Windows+GPU machine that runs Unreal |
