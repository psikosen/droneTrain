from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(prog="drone-train")
    subcommands = parser.add_subparsers(dest="command", required=True)

    train = subcommands.add_parser("train", help="Train a hover/follow policy")
    train.add_argument("--config", default="configs/hover.yaml")
    train.add_argument("--steps", type=int, default=1_000_000)
    train.add_argument("--out", default="runs/hover_ppo")

    export = subcommands.add_parser("export", help="Export a Stable-Baselines3 model")
    export.add_argument("--model", required=True)
    export.add_argument("--out", required=True)

    agent = subcommands.add_parser("pi-agent", help="Run the Raspberry Pi companion agent")
    agent.add_argument("--config", default="configs/hover.yaml")
    agent.add_argument("--camera-url")
    agent.add_argument("--mavlink")
    agent.add_argument("--dry-run", action="store_true", default=False)
    agent.add_argument("--allow-motion", action="store_true", default=False)
    agent.add_argument("--duration-seconds", type=float, default=0.0)

    research = subcommands.add_parser("research", help="Scan candidate model metadata")
    research.add_argument("--config", default="configs/research_agents.yaml")
    research.add_argument("--out", default="research/model_scan.md")

    viewer = subcommands.add_parser("viewer", help="Run the simulated room/camera viewer")
    viewer.add_argument("--host", default="127.0.0.1")
    viewer.add_argument("--port", type=int, default=8765)

    args = parser.parse_args()
    if args.command == "train":
        from drone_train.train import train_policy

        train_policy(args.config, args.steps, args.out)
    elif args.command == "export":
        from drone_train.export import export_policy

        export_policy(args.model, args.out)
    elif args.command == "pi-agent":
        from drone_train.pi.agent import run_agent

        run_agent(
            config_path=args.config,
            camera_url=args.camera_url,
            mavlink_connection=args.mavlink,
            dry_run=args.dry_run,
            allow_motion=args.allow_motion,
            duration_seconds=args.duration_seconds,
        )
    elif args.command == "research":
        from drone_train.research.agents import write_model_report

        write_model_report(args.config, args.out)
    elif args.command == "viewer":
        from drone_train.viewer.sim_server import run_server

        run_server(args.host, args.port)


if __name__ == "__main__":
    main()
