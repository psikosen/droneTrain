from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from drone_train.config import load_config


HF_API_ROOT = "https://huggingface.co/api/models"


@dataclass(frozen=True)
class ResearchAgentSpec:
    name: str
    cadence_days: int
    mission: str
    outputs: tuple[str, ...]


@dataclass(frozen=True)
class ModelSnapshot:
    model_id: str
    pipeline_tag: str | None
    tags: tuple[str, ...]
    downloads: int | None
    likes: int | None
    gated: bool | str | None
    last_modified: str | None
    error: str | None = None


def parse_agent_specs(config: dict[str, Any]) -> list[ResearchAgentSpec]:
    specs = []
    for item in config.get("research_agents", []):
        specs.append(
            ResearchAgentSpec(
                name=str(item["name"]),
                cadence_days=int(item.get("cadence_days", 30)),
                mission=str(item.get("mission", "")),
                outputs=tuple(str(output) for output in item.get("outputs", [])),
            )
        )
    return specs


def flatten_model_watchlist(config: dict[str, Any]) -> list[str]:
    watchlist = config.get("model_watchlist", {})
    model_ids: list[str] = []
    for entries in watchlist.values():
        for model_id in entries:
            if "/" in str(model_id):
                model_ids.append(str(model_id))
    return sorted(dict.fromkeys(model_ids))


def model_snapshot_from_payload(model_id: str, payload: dict[str, Any]) -> ModelSnapshot:
    return ModelSnapshot(
        model_id=model_id,
        pipeline_tag=payload.get("pipeline_tag"),
        tags=tuple(str(tag) for tag in payload.get("tags", [])[:20]),
        downloads=payload.get("downloads"),
        likes=payload.get("likes"),
        gated=payload.get("gated"),
        last_modified=payload.get("lastModified"),
    )


def fetch_hf_model_snapshot(model_id: str, timeout_seconds: float = 15.0) -> ModelSnapshot:
    encoded_id = urllib.parse.quote(model_id, safe="/")
    url = f"{HF_API_ROOT}/{encoded_id}"
    request = urllib.request.Request(url, headers={"User-Agent": "droneTrain-research-agent/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return ModelSnapshot(
            model_id=model_id,
            pipeline_tag=None,
            tags=(),
            downloads=None,
            likes=None,
            gated=None,
            last_modified=None,
            error=str(exc),
        )
    return model_snapshot_from_payload(model_id, payload)


def build_report(config: dict[str, Any], snapshots: list[ModelSnapshot]) -> str:
    project = config.get("project", {})
    agents = parse_agent_specs(config)
    generated = time.strftime("%Y-%m-%d %H:%M:%S %Z")

    lines = [
        "# Model Research Scan",
        "",
        f"Generated: {generated}",
        "",
        f"Project: {project.get('name', 'droneTrain')}",
        "",
        str(project.get("goal", "")),
        "",
        "## Research Agents",
        "",
    ]
    for agent in agents:
        outputs = ", ".join(agent.outputs) if agent.outputs else "none"
        lines.append(f"- `{agent.name}` every {agent.cadence_days} days: {agent.mission} Outputs: {outputs}.")

    lines.extend(
        [
            "",
            "## Candidate Model Metadata",
            "",
            "| Model | Task | Downloads | Likes | Gated | Last Modified | Notes |",
            "| --- | --- | ---: | ---: | --- | --- | --- |",
        ]
    )
    for snapshot in snapshots:
        task = snapshot.pipeline_tag or "-"
        downloads = "-" if snapshot.downloads is None else str(snapshot.downloads)
        likes = "-" if snapshot.likes is None else str(snapshot.likes)
        gated = "-" if snapshot.gated is None else str(snapshot.gated)
        modified = snapshot.last_modified or "-"
        notes = f"error: {snapshot.error}" if snapshot.error else ", ".join(snapshot.tags[:5])
        url = f"https://huggingface.co/{snapshot.model_id}"
        lines.append(
            f"| [{snapshot.model_id}]({url}) | {task} | {downloads} | {likes} | {gated} | {modified} | {notes} |"
        )

    lines.extend(
        [
            "",
            "## Control-Loop Rule",
            "",
            "Flight control should use deterministic estimators, trackers, and safety gates. LLMs and VLMs belong in slower async loops for narration, scene summaries, debugging, tool routing, and emotion selection.",
            "",
        ]
    )
    return "\n".join(lines)


def write_model_report(config_path: str, out_path: str) -> Path:
    config = load_config(config_path)
    model_ids = flatten_model_watchlist(config)
    snapshots = [fetch_hf_model_snapshot(model_id) for model_id in model_ids]
    report = build_report(config, snapshots)
    output = Path(out_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(f"Wrote {output}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/research_agents.yaml")
    parser.add_argument("--out", default="research/model_scan.md")
    args = parser.parse_args()
    write_model_report(args.config, args.out)


if __name__ == "__main__":
    main()
