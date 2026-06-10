# Training Workflow

The simulator is intentionally simple. It is useful for developing the training loop, reward shaping, policy export, and deployment plumbing. It is not a substitute for flight-controller SITL or cautious physical testing.

## Train On The 5090

```bash
python -m drone_train.train --config configs/hover.yaml --steps 1000000 --out runs/hover_ppo
```

The trainer uses Stable-Baselines3 PPO. If PyTorch sees CUDA, it will train the network on the GPU. The environment itself is CPU-side Python, so very large speedups will come later from vectorizing the environment or switching to Isaac Sim/Gymnasium vector environments.

## Export

```bash
python -m drone_train.export --model runs/hover_ppo/final_model.zip --out runs/hover_ppo/policy.pt
```

The current Pi agent uses a classical follow controller for real hardware setpoints. Keep the RL policy on the simulator path until it has been validated in SITL.

## Next Training Upgrades

- Add ArduPilot/PX4 SITL integration.
- Add domain randomization for mass, thrust, latency, wind, and sensor noise.
- Add camera-derived target observations directly to the training environment.
- Add obstacle ray sensors to the policy observation.
- Export a conservative high-level policy that emits velocity setpoints rather than motor commands.
