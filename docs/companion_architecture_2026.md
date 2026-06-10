# AI Balloon Companion Architecture - 2026 Update

This updates the original design while keeping the same product goal: a soft indoor companion that feels closer to a floating assistant than a conventional drone.

## Product Target

- 25-30 cm soft/inflatable outer body.
- Four guarded EDFs or ducted thrust modules.
- Expressive OLED/TFT face.
- Local speech, wake word, simple memory, and emotion state.
- Owner follow at walking-room speed.
- Wall avoidance and hard geofence.
- Simulation-first training before physical tests.

## Main Architecture Change

The old design put the ESP32-S3 in charge of EDF/ESC control and PID stabilization. The safer 2026 version splits control:

- Flight controller: motor mixing, ESC output, IMU fusion, arming, failsafe, attitude/rate loops, battery failsafe.
- Raspberry Pi 5: vision, speech, personality, model inference, logging, and high-level velocity setpoints.
- ESP32/ESP32-CAM: camera stream, face/display microcontroller, simple sensor bridge, or lights.

The Pi should never directly drive raw motor PWM for flight.

## Runtime Loops

| Loop | Rate | Runtime | Job |
| --- | ---: | --- | --- |
| Stabilization | 200-1000 Hz | Flight controller | Keep craft stable and mix motor outputs. |
| Companion setpoint | 10-20 Hz | Raspberry Pi | Send slow body-frame velocity targets. |
| Person detector/tracker | 5-15 Hz | Pi or accelerator | Find owner and estimate relative motion. |
| Obstacle gate | 10-30 Hz | Pi plus FC/range sensors | Stop motion toward close walls. |
| VLM scene summary | 0.1-1 Hz | Pi or 5090 dev box | Explain what the camera sees, debug, caption. |
| LLM/personality | 0.2-2 Hz | Pi or local server | Conversation, emotion, tool routing. |

LLMs and VLMs are not part of the hard flight loop. They can influence goals, speech, and emotion, but the safety gate must be deterministic.

## Model Stack

Recommended first pass:

- Person/owner follow: YOLO/YOLO-World plus a tracker, then face/marker confirmation.
- Scene summaries: `google/gemma-4-E2B-it-qat-mobile-transformers` first, then test E4B if the Pi/accelerator budget allows.
- Personality/tool routing: Gemma 4 E2B for the current Google path, with `google/functiongemma-270m-it` or `LiquidAI/LFM2.5-350M` as smaller alternatives.
- Speech recognition: Whisper.cpp, faster-whisper, or a smaller ASR model depending on Pi load.
- TTS: Piper or Kokoro-style local TTS.

The RTX 5090 machine is for training, evaluation, distillation, and synthetic data generation. The Pi runs only the smallest runtime pieces needed onboard.

Gemma 3 is now a legacy fallback in this plan. It should not be the lead recommendation while Gemma 4 QAT/mobile checkpoints are available for edge and workstation testing.

## Live Video Path

The dry-run UI shows simulated `front`, `left`, `right`, `rear`, and `down` cameras. Real hardware should use the same names over LiveKit/WebRTC:

- Raspberry Pi publishes named camera tracks to room `droneTrain`.
- Browser subscribes to those tracks and overlays detections, angles, motor outputs, and balance telemetry.
- Telemetry uses the same schema as the simulator and later moves from SSE to LiveKit data messages.
- ESP32-CAM feeds can be bridged through the Pi if they are MJPEG/HTTP rather than native WebRTC.

See `configs/livekit.yaml` and `docs/live_streaming.md`.

## Practice Environment

Use three layers:

1. Toy sim: current `QuadHoverEnv` and `drone-sim-viewer` for quick policy/control iteration.
2. SITL: ArduPilot/PX4 plus MAVLink to test setpoints and failsafe behavior.
3. Higher-fidelity sim: Gazebo/Webots/Isaac only after the high-level setpoint design is stable.

## MVP Phases

1. Software-only: live viewer, dry-run Pi agent, model research scans.
2. Live feed dry run: LiveKit/WebRTC camera publishing from the Pi into the same dashboard layout.
3. SITL: MAVLink setpoints into ArduPilot/PX4 with companion timeout failsafe.
4. Bench: flight controller, ESCs, sensors, no props/fans attached.
5. Tether: low thrust hover with kill switch and hard speed caps.
6. Companion: face screen, speech, owner follow, and memory.

## Non-Negotiable Safety Rules

- No direct Pi-to-ESC flight control.
- No autonomous indoor tests without prop/duct guards, tether progression, and manual kill.
- No VLM/LLM output goes straight to motors.
- Obstacle sensors must be real range measurements, not only monocular guesses.
