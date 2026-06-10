# Hardware Plan

The photos look like 30A 2-4S ESCs and 50 mm 12-blade EDF/motor hardware. Treat that as high-energy equipment. The software in this repo assumes a real flight controller does the low-level flight stabilization.

## Recommended Stack

- Flight controller: Pixhawk 6C Mini class or Matek H743-SLIM/MINI class board running ArduPilot or PX4.
- Companion computer: Raspberry Pi 5, preferably 16 GB if you want local LLM/VLM experiments. A Pi 4 can work for setpoint logic, but camera ML is tight.
- Camera: ESP32-CAM for the first target-tracking prototype. Use an ArUco marker or high-contrast color target before trying person detection.
- Obstacle sensing: downward optical flow plus downward rangefinder for indoor hold, and either 360-degree lidar or 6-8 horizontal ToF/range sectors for wall avoidance. A single ESP32-CAM is not enough for reliable wall avoidance.
- Motors/ESCs: four matched motors or ducted fans, four ESCs, power distribution, current monitoring, and a LiPo sized for the load.
- Safety equipment: ducts/guards, soft bumper/contact ring, tether, kill switch, smoke-safe LiPo bag, and a bench power/current limit for early tests.

ArduPilot Copter is the likely first stack because its optical-flow, rangefinder, proximity, and MAVLink companion-computer support are practical for GPS-denied indoor work. PX4 is also viable, especially if the project later moves toward ROS 2.

## Control Split

The flight controller owns:

- IMU fusion
- arming and failsafe
- motor mixing
- attitude/rate loops
- battery failsafe
- RC/manual takeover
- optical-flow/rangefinder fusion
- proximity/collision limits
- companion-link timeout behavior
- flight logs

The Raspberry Pi owns:

- ESP32-CAM stream processing
- target-follow intent
- obstacle-aware speed limits
- high-level body-frame velocity setpoints
- logging and dry-run verification
- local speech/personality/VLM loops
- telemetry UI and model research tools

The ESP32 owns only noncritical IO:

- ESP32-CAM stream
- LEDs, buttons, and simple display bridges
- optional sensor publishing, with stale-data timeout on the FC/Pi side

## Why Not Drive ESCs From The Pi

Quad hover needs stable low-latency rate control. Raspberry Pi Linux scheduling, camera workloads, Python pauses, and WiFi jitter are not appropriate for raw ESC PWM control. Use the Pi as a companion computer and let the flight controller handle the hard real-time flight loop.

## EDF Indoor Risk

Four 50 mm EDFs are not automatically safe just because they are ducted. They are high-RPM, high-current devices with rotor-fragment, ingestion, ESC/LiPo, noise, and jet-wash risks. Indoors, wall/ceiling proximity and recirculated air can destabilize hover. If the product goal becomes a friendly in-home companion rather than a research aircraft, a helium/blimp architecture or much larger low-RPM guarded prop platform is safer.

## First Test Sequence

1. Thrust-stand each EDF for thrust, current, ESC temperature, vibration, and shutdown behavior.
2. Bring up the flight controller without EDF thrust: frame type, motor order, ESC protocol, RC link, kill switch, battery failsafe, and Pi-loss failsafe.
3. Validate sensors in ground-control software: IMU orientation, range data, proximity sectors, optical-flow quality, and stale-data behavior.
4. Run restrained EDF tests in a shielded stand or netted test box.
5. Run tethered low-thrust hover without AI.
6. Progress from manual/stabilized mode to altitude hold, then optical-flow position hold, then low-speed obstacle avoidance.
7. Only after stable logs, enable Pi high-level commands with strict geofence, speed caps, altitude caps, and FC-side timeout.
