# droneTrain

Simulation-first training and Raspberry Pi companion-control scaffold for a small follow/hover drone.

The design target is a soft indoor AI companion: a 25-30 cm floating robot with an expressive face, local speech, owner follow, wall avoidance, and a safety-first flight stack.

This repo is set up for the workflow you described:

1. Train hover/follow behavior on the 5090 machine in simulation.
2. Export the trained policy for edge deployment.
3. Run a Raspberry Pi companion agent that watches an ESP32-CAM stream, decides slow follow setpoints, applies safety limits, and sends high-level velocity setpoints to a real flight controller.

The Raspberry Pi should not directly drive the four ESCs. Use a proper flight controller running ArduPilot/PX4/Betaflight for stabilization, arming, failsafe, IMU fusion, and motor mixing. This project sits above that layer.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[train,vision,pi,dev]"
```

Run the lightweight tests:

```bash
python -m unittest discover -s tests
```

Train a PPO hover policy:

```bash
python -m drone_train.train --config configs/hover.yaml --steps 1000000 --out runs/hover_ppo
```

Export the trained policy:

```bash
python -m drone_train.export --model runs/hover_ppo/final_model.zip --out runs/hover_ppo/policy.pt
```

Run the Pi agent in dry-run mode:

```bash
python -m drone_train.pi.agent --config configs/hover.yaml --dry-run --camera-url http://192.168.4.1:81/stream
```

Open a live simulated room and camera-view dashboard:

```bash
python -m drone_train.viewer.sim_server --port 8765
```

Then open `http://127.0.0.1:8765`.

Run the model research/watchlist agent locally:

```bash
python -m drone_train.research.agents --config configs/research_agents.yaml --out research/model_scan.md
```

Inspect the planned LiveKit/WebRTC camera and telemetry contract:

```bash
python -m drone_train.streaming.manifest --config configs/livekit.yaml
```

Generate a LiveKit room token after installing the optional streaming dependency:

```bash
pip install -e ".[streaming]"
LIVEKIT_API_KEY=devkey LIVEKIT_API_SECRET=secret \
  python -m drone_train.streaming.tokens --config configs/livekit.yaml --identity browser-dashboard --role viewer
```

Run against a simulator or real flight controller only after bench testing with props removed:

```bash
python -m drone_train.pi.agent --config configs/hover.yaml --mavlink udp:127.0.0.1:14550 --allow-motion
```

## Repo Layout

- `src/drone_train/sim`: simplified quad physics and Gymnasium hover/follow environment.
- `src/drone_train/train.py`: Stable-Baselines3 PPO training entrypoint.
- `src/drone_train/export.py`: TorchScript export helper.
- `src/drone_train/pi/agent.py`: Raspberry Pi companion-control loop.
- `src/drone_train/vision`: ESP32-CAM target tracking helpers.
- `src/drone_train/control`: safety gate and MAVLink setpoint client.
- `src/drone_train/research`: lightweight research/watchlist agents for candidate models.
- `src/drone_train/viewer`: local live viewer for simulated state and camera debug.
- `configs/hover.yaml`: default training and Pi-agent configuration.
- `docs`: hardware, safety, and training notes.

## Hardware Direction

Your photos appear to show 30A 2-4S ESCs and a 50 mm 12-blade motor/ducted-fan style setup. That is enough power to hurt people and destroy parts quickly. Build the software path first:

1. Sim training.
2. Software-in-the-loop with ArduPilot/PX4.
3. Bench test with props/fans removed.
4. Tethered low-throttle hover testing.
5. Slow follow indoors with prop guards, kill switch, and hard geofence.

See `docs/hardware.md` and `docs/safety.md` before wiring anything.

Start with `docs/companion_architecture_2026.md` for the updated design based on the original plan.
See `docs/model_research_2026.md` for the current Gemma 4-led model plan, `docs/live_streaming.md` for the live video path, and `docs/perception_control.md` for human-follow, wall detection, and stabilization handling.
