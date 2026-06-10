# Human Follow, Walls, and Stabilization

This project treats human following, collision prevention, and stabilization as separate layers. That separation matters because only one of them should be trusted to directly affect flight safety.

## Human Following

Current dry-run path:

1. A tracker produces a `TargetObservation` with normalized target center, area, and confidence.
2. `FollowController` converts that observation into a slow body-frame setpoint:
   - target too small means move forward,
   - target off-center means yaw and sidestep,
   - target high/low means adjust altitude slowly.
3. `SafetyGate` clamps the setpoint before anything can reach the flight controller.

Current tracker options:

- color target tracking,
- ArUco marker tracking.

Next tracker options:

- YOLO person detector,
- ByteTrack or OC-SORT identity tracking,
- face/person re-identification for owner confirmation,
- low-rate VLM summaries for debugging only.

The detector/tracker can help decide where the owner is. It does not directly command motors.

## Wall and Obstacle Detection

The UI and streaming plan use five named views:

- `front`
- `left`
- `right`
- `rear`
- `down`

The simulator already emits matching `obstacles_m` ranges. The real vehicle should fill those values from deterministic sensors:

- front/left/right/rear: short-range ToF, lidar, ultrasonic, depth, or stereo where available,
- down: rangefinder plus optical flow for height and floor motion,
- camera-derived obstacle guesses: useful as advisory data, not the only hard stop.

Safety mapping:

| Range | Blocks |
| --- | --- |
| `front` too close | positive forward velocity |
| `rear`/`back` too close | negative forward velocity |
| `right` too close | positive lateral velocity |
| `left` too close | negative lateral velocity |
| `up` too close | climb |
| `down` too close | descent |

## Stabilization

Real stabilization belongs on the flight controller:

- IMU fusion,
- rate loop,
- attitude loop,
- motor mixing,
- ESC output,
- arming and failsafe,
- battery failsafe.

The Raspberry Pi sends only high-level velocity/yaw-rate setpoints over MAVLink. It should not directly drive raw ESC PWM for flight.

## Runtime Split

| Loop | Typical Rate | Owner |
| --- | ---: | --- |
| Motor/rate stabilization | 200-1000 Hz | Flight controller |
| Attitude/altitude hold | 50-400 Hz | Flight controller |
| Range-sensor safety gate | 10-30 Hz | Pi plus flight controller data |
| Human detector/tracker | 5-15 Hz | Pi or accelerator |
| Follow setpoint planner | 10-20 Hz | Pi |
| VLM/LLM summaries | 0.1-1 Hz | Pi or 5090 |

## Current Repo Status

- Implemented: target observations, follow setpoint planner, setpoint clamping, geofence checks, altitude limits, obstacle-direction blocking, MAVLink setpoint client, simulated multi-camera telemetry, and UI balance/motor display.
- Partially wired: Pi agent currently reads the target camera and applies arming/speed limits. Real `position_m` and `obstacles_m` still need to be connected from the flight controller and range sensors.
- Not implemented yet: real LiveKit video publisher, real range-sensor drivers, YOLO/ByteTrack owner detector, and flight-controller telemetry ingestion.
