from __future__ import annotations

from pathlib import Path

from drone_train.config import load_config
from drone_train.sim.quad_env import QuadHoverEnv


def train_policy(config_path: str, steps: int, out: str) -> None:
    try:
        import torch
        from stable_baselines3 import PPO
        from stable_baselines3.common.monitor import Monitor
        from stable_baselines3.common.vec_env import DummyVecEnv
    except ImportError as exc:  # pragma: no cover - optional runtime dependency.
        raise SystemExit("Missing training deps. Install with: pip install -e '.[train]'") from exc

    config = load_config(config_path)
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    def make_env():
        return Monitor(QuadHoverEnv(config))

    env = DummyVecEnv([make_env])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = PPO(
        "MlpPolicy",
        env,
        verbose=1,
        tensorboard_log=str(out_dir / "tb"),
        device=device,
        learning_rate=3e-4,
        n_steps=2048,
        batch_size=256,
        gamma=0.995,
        gae_lambda=0.95,
        ent_coef=0.01,
        clip_range=0.2,
    )
    print(f"Training on device={device} for steps={steps}")
    model.learn(total_timesteps=steps, progress_bar=True)
    model.save(out_dir / "final_model")
    print(f"Saved {out_dir / 'final_model.zip'}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/hover.yaml")
    parser.add_argument("--steps", type=int, default=1_000_000)
    parser.add_argument("--out", default="runs/hover_ppo")
    args = parser.parse_args()
    train_policy(args.config, args.steps, args.out)


if __name__ == "__main__":
    main()
