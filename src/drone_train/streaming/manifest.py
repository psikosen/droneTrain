from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from drone_train.config import load_config


@dataclass(frozen=True)
class LiveKitSettings:
    enabled: bool
    url: str
    api_key_env: str
    api_secret_env: str
    room: str
    participant_identity: str
    telemetry_topic: str


@dataclass(frozen=True)
class VideoTrackSpec:
    name: str
    role: str
    source: str
    resolution: str
    fps: int


@dataclass(frozen=True)
class StreamManifest:
    livekit: LiveKitSettings
    video_tracks: tuple[VideoTrackSpec, ...]
    telemetry_fields: tuple[str, ...]


def _require_mapping(data: Any, label: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping for {label}, got {type(data).__name__}")
    return data


def parse_stream_manifest(config: dict[str, Any]) -> StreamManifest:
    livekit = _require_mapping(config.get("livekit", {}), "livekit")
    tracks_raw = config.get("video_tracks", [])
    if not isinstance(tracks_raw, list):
        raise ValueError("Expected list for video_tracks")

    tracks = []
    seen_names: set[str] = set()
    for item in tracks_raw:
        track = _require_mapping(item, "video_tracks[]")
        name = str(track["name"])
        if name in seen_names:
            raise ValueError(f"Duplicate video track name: {name}")
        seen_names.add(name)
        fps = int(track.get("fps", 10))
        if fps <= 0:
            raise ValueError(f"Track {name} must have positive fps")
        tracks.append(
            VideoTrackSpec(
                name=name,
                role=str(track.get("role", "")),
                source=str(track.get("source", "")),
                resolution=str(track.get("resolution", "")),
                fps=fps,
            )
        )

    return StreamManifest(
        livekit=LiveKitSettings(
            enabled=bool(livekit.get("enabled", False)),
            url=str(livekit.get("url", "ws://127.0.0.1:7880")),
            api_key_env=str(livekit.get("api_key_env", "LIVEKIT_API_KEY")),
            api_secret_env=str(livekit.get("api_secret_env", "LIVEKIT_API_SECRET")),
            room=str(livekit.get("room", "droneTrain")),
            participant_identity=str(livekit.get("participant_identity", "pi-companion")),
            telemetry_topic=str(livekit.get("telemetry_topic", "drone.telemetry")),
        ),
        video_tracks=tuple(tracks),
        telemetry_fields=tuple(str(field) for field in config.get("telemetry_fields", [])),
    )


def load_stream_manifest(path: str | Path) -> StreamManifest:
    return parse_stream_manifest(load_config(path))


def manifest_to_dict(manifest: StreamManifest) -> dict[str, Any]:
    data = asdict(manifest)
    data["video_tracks"] = [asdict(track) for track in manifest.video_tracks]
    data["telemetry_fields"] = list(manifest.telemetry_fields)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the configured live-streaming manifest.")
    parser.add_argument("--config", default="configs/livekit.yaml")
    args = parser.parse_args()
    manifest = load_stream_manifest(args.config)
    print(json.dumps(manifest_to_dict(manifest), indent=2))


if __name__ == "__main__":
    main()
