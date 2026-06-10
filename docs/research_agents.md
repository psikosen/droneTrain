# Research Agents

The project should keep a small research loop because edge models and robotics tooling are changing quickly.

## Agent Roles

- `model_scout`: watches small LLMs, VLMs, object detectors, trackers, quantization formats, and runtime support.
- `sim_scout`: watches Gymnasium, PyBullet, Webots, Gazebo, ArduPilot/PX4 SITL, Isaac, and browser visualization options.
- `hardware_safety_scout`: watches flight controllers, sensors, battery safety, EDF risks, and failsafe patterns.

The local implementation is intentionally simple:

```bash
python -m drone_train.research.agents --config configs/research_agents.yaml --out research/model_scan.md
```

That command fetches public Hugging Face metadata for the model watchlist and writes a markdown scan. Use it as a starting point for deeper manual research, not as an automatic purchasing or flight decision.

## What Agents Should Never Do

- They should not change flight limits automatically.
- They should not promote a model directly into the control loop.
- They should not enable real motor motion.
- They should not treat model-card benchmarks as proof of physical safety.
