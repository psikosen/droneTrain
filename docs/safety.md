# Safety Checklist

Do not attach props or run ducted fans during software bring-up.

## Before Powering Motors

- Confirm ESC calibration with the flight controller documentation.
- Confirm motor order and spin direction in the flight controller configurator.
- Confirm a physical kill switch or RC takeover path.
- Confirm battery voltage and current limits.
- Confirm the Pi agent is in dry-run mode by default.
- Confirm the flight controller failsafe stops motion when companion setpoints stop.

## Test Progression

1. Run unit tests.
2. Run the Pi agent with no camera and no MAVLink.
3. Run the Pi agent with ESP32-CAM in dry-run mode.
4. Run SITL with MAVLink setpoints and inspect logs.
5. Bench test with motors disconnected or props/fans removed.
6. Tethered hover in a clear space.
7. Slow follow at low altitude with prop guards and a spotter.

## Runtime Limits In This Repo

- Disarmed agent sends zero motion.
- Default max horizontal speed is 0.35 m/s.
- Default max vertical speed is 0.25 m/s.
- Default geofence is 2 m from origin.
- Default obstacle stop distance is 0.6 m.

Wire real altitude, position, and obstacle sensors into `SafetyGate.sanitize` before trusting indoor wall avoidance.
