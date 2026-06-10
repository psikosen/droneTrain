from __future__ import annotations

import argparse
import importlib
import os
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from drone_train.streaming.manifest import StreamManifest, load_stream_manifest


@dataclass(frozen=True)
class LiveKitTokenRequest:
    identity: str
    name: str
    can_publish: bool
    can_subscribe: bool
    can_publish_data: bool
    ttl_minutes: int


def role_to_request(identity: str, role: str, ttl_minutes: int, name: str = "") -> LiveKitTokenRequest:
    if role == "publisher":
        return LiveKitTokenRequest(
            identity=identity,
            name=name,
            can_publish=True,
            can_subscribe=False,
            can_publish_data=True,
            ttl_minutes=ttl_minutes,
        )
    if role == "viewer":
        return LiveKitTokenRequest(
            identity=identity,
            name=name,
            can_publish=False,
            can_subscribe=True,
            can_publish_data=False,
            ttl_minutes=ttl_minutes,
        )
    if role == "operator":
        return LiveKitTokenRequest(
            identity=identity,
            name=name,
            can_publish=False,
            can_subscribe=True,
            can_publish_data=True,
            ttl_minutes=ttl_minutes,
        )
    raise ValueError(f"Unknown LiveKit role: {role}")


def build_livekit_token(
    manifest: StreamManifest,
    request: LiveKitTokenRequest,
    *,
    api_key: str | None = None,
    api_secret: str | None = None,
    livekit_api: Any | None = None,
) -> str:
    resolved_key = api_key or os.getenv(manifest.livekit.api_key_env)
    resolved_secret = api_secret or os.getenv(manifest.livekit.api_secret_env)
    if not resolved_key or not resolved_secret:
        raise ValueError(
            f"Set {manifest.livekit.api_key_env} and {manifest.livekit.api_secret_env}, "
            "or pass api_key/api_secret explicitly."
        )

    if livekit_api is None:
        try:
            livekit_api = importlib.import_module("livekit.api")
        except ImportError as exc:
            raise SystemExit(
                'Missing optional dependency "livekit-api". Install with: pip install -e ".[streaming]"'
            ) from exc

    grants = livekit_api.VideoGrants(
        room_join=True,
        room=manifest.livekit.room,
        can_publish=request.can_publish,
        can_subscribe=request.can_subscribe,
        can_publish_data=request.can_publish_data,
    )
    token = (
        livekit_api.AccessToken(resolved_key, resolved_secret)
        .with_identity(request.identity)
        .with_grants(grants)
        .with_ttl(timedelta(minutes=request.ttl_minutes))
    )
    if request.name:
        token = token.with_name(request.name)
    return token.to_jwt()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a LiveKit room token for the drone dashboard.")
    parser.add_argument("--config", default="configs/livekit.yaml")
    parser.add_argument("--identity", required=True)
    parser.add_argument("--name", default="")
    parser.add_argument("--role", choices=("publisher", "viewer", "operator"), default="viewer")
    parser.add_argument("--ttl-minutes", type=int, default=60)
    args = parser.parse_args()

    manifest = load_stream_manifest(args.config)
    request = role_to_request(args.identity, args.role, args.ttl_minutes, args.name)
    print(build_livekit_token(manifest, request))


if __name__ == "__main__":
    main()
