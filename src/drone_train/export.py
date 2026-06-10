from __future__ import annotations

from pathlib import Path


def export_policy(model_path: str, out: str) -> None:
    try:
        import torch
        from stable_baselines3 import PPO
    except ImportError as exc:  # pragma: no cover - optional runtime dependency.
        raise SystemExit("Missing export deps. Install with: pip install -e '.[train]'") from exc

    model = PPO.load(model_path, device="cpu")
    policy = model.policy
    policy.eval()

    class DeterministicActor(torch.nn.Module):
        def __init__(self, wrapped_policy):
            super().__init__()
            self.wrapped_policy = wrapped_policy

        def forward(self, obs):
            return self.wrapped_policy._predict(obs, deterministic=True)

    actor = DeterministicActor(policy)
    example = torch.zeros((1, policy.observation_space.shape[0]), dtype=torch.float32)
    traced = torch.jit.trace(actor, example)

    output_path = Path(out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    traced.save(str(output_path))
    print(f"Saved TorchScript policy to {output_path}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    export_policy(args.model, args.out)


if __name__ == "__main__":
    main()
