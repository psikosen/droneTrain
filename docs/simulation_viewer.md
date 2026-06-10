# Simulation And Live Viewer

The current repo includes a lightweight live viewer with a Three.js 3D practice room and a separate simulated drone camera panel:

```bash
python -m drone_train.viewer.sim_server --port 8765
```

Open:

```text
http://127.0.0.1:8765
```

It shows:

- simulated room position,
- target/follow geometry,
- front, left, right, rear, and down camera panels,
- target confidence and area in whichever camera can see the owner,
- range-style obstacle readings for collision avoidance,
- roll, pitch, yaw, angular rates, altitude error, balance score, and motor-output percentages.

This is not a physics-grade simulator. It is an operator/debug UI for the control architecture.

## Simulation Progression

1. Current toy sim and viewer: fast iteration on state, rewards, safety gates, and UI.
2. ArduPilot or PX4 SITL: validates MAVLink setpoints, mode handling, failsafe, and companion timeouts.
3. Gazebo/Webots: adds 3D environments, sensors, and repeatable indoor worlds.
4. Isaac Sim/Isaac Lab: useful later for high-fidelity synthetic perception and domain randomization on the 5090.

## What The Drone Sees

In software tests, the camera panel should eventually support:

- ESP32-CAM MJPEG stream,
- detection boxes,
- owner/stranger identity state,
- obstacle overlays,
- side/rear/down camera feeds,
- optical-flow floor lock,
- IMU attitude and motor balance overlays,
- sent setpoint,
- safety gate reason.

The current viewer starts with simulated camera boxes so the UI and control logs can be tested before real hardware is connected.
