# Live Video and Telemetry Streaming

The current dashboard uses live simulated telemetry over Server-Sent Events. The real drone path should move camera feeds to WebRTC and keep telemetry structured, named, and synchronized.

## Target Transport

Use LiveKit for the first real multi-camera implementation:

- Run a local LiveKit server on the 5090 machine during development.
- Publish one drone participant from the Raspberry Pi.
- Subscribe from the browser dashboard.
- Keep the current SSE simulator for dry runs and tests until real hardware is ready.

LiveKit local server docs: https://docs.livekit.io/transport/self-hosting/local/
LiveKit publish/subscribe docs: https://docs.livekit.io/transport/media/publish/ and https://docs.livekit.io/transport/media/subscribe/

Development server:

```bash
livekit-server --dev --bind 0.0.0.0
```

Environment for the Pi publisher or token service:

```bash
export LIVEKIT_URL=ws://YOUR_5090_LAN_IP:7880
export LIVEKIT_API_KEY=devkey
export LIVEKIT_API_SECRET=secret
```

Generate a browser token:

```bash
pip install -e ".[streaming]"
python -m drone_train.streaming.tokens --config configs/livekit.yaml --identity browser-dashboard --role viewer
```

Generate a Pi publisher token:

```bash
python -m drone_train.streaming.tokens --config configs/livekit.yaml --identity pi-companion --role publisher
```

## Track Contract

The canonical track plan lives in `configs/livekit.yaml`.

| Track | Purpose |
| --- | --- |
| `front` | Owner-follow camera and forward obstacle awareness. |
| `left` | Side clearance and wall avoidance. |
| `right` | Side clearance and wall avoidance. |
| `rear` | Backward clearance while repositioning. |
| `down` | Height drift, landing zone, and floor motion cues. |

The browser UI should render these by track name, not by whatever order devices enumerate in. The same names are used by the simulated viewer so the dry run matches the real layout.

## ESP32-CAM Reality

An ESP32-CAM is usually best treated as an MJPEG/HTTP camera source, not a native WebRTC publisher. The practical path is:

1. ESP32-CAM serves MJPEG.
2. Raspberry Pi reads the MJPEG stream.
3. Pi republishes selected frames as a LiveKit/WebRTC video track.
4. Pi runs detection/tracking locally or forwards low-rate frames to the 5090 teacher process.

For USB/CSI cameras attached directly to the Pi, publish them directly from the Pi without the MJPEG bridge.

## Telemetry

Short term:

- Keep `drone-sim-viewer` using SSE for simulated state.
- Publish the same telemetry schema into LiveKit data messages when the real publisher is added.

Telemetry topic:

```text
drone.telemetry
```

Fields to preserve:

- `time_s`
- `mode`
- `drone`
- `target`
- `cameras`
- `obstacles_m`
- `imu`
- `motors`
- `stabilizer`

## Safety Boundary

WebRTC video is for operator view, model input, and logs. It is not the hard safety stop by itself. Collision prevention should still rely on deterministic range/flow/IMU/flight-controller state with measured latency and timeout handling.

## Repo Commands

Check the configured stream contract:

```bash
python -m drone_train.streaming.manifest --config configs/livekit.yaml
```

Run the dry-run dashboard:

```bash
python -m drone_train.viewer.sim_server --port 8765
```

Then open `http://127.0.0.1:8765`.
