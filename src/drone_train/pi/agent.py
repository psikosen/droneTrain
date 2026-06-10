from __future__ import annotations

import argparse
import time
from typing import Any

from drone_train.config import load_config
from drone_train.control.mavlink import MavlinkSetpointClient
from drone_train.control.safety import SafetyGate, SafetyLimits, Setpoint
from drone_train.vision.target_tracker import (
    ArucoTargetTracker,
    ColorTargetTracker,
    FollowController,
    follow_config_from_dict,
)


def safety_limits_from_dict(data: dict[str, Any]) -> SafetyLimits:
    safety = data.get("safety", {})
    return SafetyLimits(
        max_xy_speed_mps=float(safety.get("max_xy_speed_mps", 0.35)),
        max_z_speed_mps=float(safety.get("max_z_speed_mps", 0.25)),
        max_yaw_rate_rps=float(safety.get("max_yaw_rate_rps", 0.5)),
        geofence_half_extent_m=float(safety.get("geofence_half_extent_m", 2.0)),
        min_altitude_m=float(safety.get("min_altitude_m", 0.4)),
        max_altitude_m=float(safety.get("max_altitude_m", 1.8)),
        min_obstacle_m=float(safety.get("min_obstacle_m", 0.6)),
        heartbeat_timeout_s=float(safety.get("heartbeat_timeout_s", 0.5)),
    )


def make_tracker(config: dict[str, Any]):
    camera = config.get("camera", {})
    tracker_type = camera.get("tracker", "color")
    if tracker_type == "aruco":
        return ArucoTargetTracker(camera.get("aruco_dictionary", "DICT_4X4_50"))
    if tracker_type == "color":
        return ColorTargetTracker(
            camera.get("color_hsv_lower", [35, 40, 40]),
            camera.get("color_hsv_upper", [90, 255, 255]),
        )
    raise ValueError(f"Unknown camera.tracker value: {tracker_type}")


def run_agent(
    *,
    config_path: str,
    camera_url: str | None = None,
    mavlink_connection: str | None = None,
    dry_run: bool = True,
    allow_motion: bool = False,
    duration_seconds: float = 0.0,
) -> None:
    try:
        import cv2
    except ImportError as exc:  # pragma: no cover - optional runtime dependency.
        raise SystemExit("Missing OpenCV. Install with: pip install -e '.[vision]'") from exc

    config = load_config(config_path)
    camera_url = camera_url or config.get("camera", {}).get("url")
    mavlink_connection = mavlink_connection or config.get("mavlink", {}).get("connection")
    dry_run = dry_run or not allow_motion

    tracker = make_tracker(config)
    follow = FollowController(follow_config_from_dict(config))
    safety = SafetyGate(safety_limits_from_dict(config))

    mavlink = None
    if allow_motion and not dry_run:
        if not mavlink_connection:
            raise SystemExit("--mavlink is required when --allow-motion is set")
        mav_cfg = config.get("mavlink", {})
        mavlink = MavlinkSetpointClient(
            mavlink_connection,
            source_system=int(mav_cfg.get("source_system", 250)),
            source_component=int(mav_cfg.get("source_component", 191)),
        )

    capture = cv2.VideoCapture(camera_url) if camera_url else None
    if capture is not None and not capture.isOpened():
        capture.release()
        capture = None
        if dry_run:
            print(f"warning: could not open camera stream in dry-run mode: {camera_url}")
        else:
            raise SystemExit(f"Could not open camera stream: {camera_url}")

    print(
        "pi-agent started "
        f"dry_run={dry_run} allow_motion={allow_motion} camera={camera_url or 'none'}"
    )
    start = time.monotonic()
    last_print = 0.0

    try:
        while True:
            if duration_seconds > 0 and time.monotonic() - start >= duration_seconds:
                break

            target = None
            if capture is not None:
                ok, frame = capture.read()
                if ok:
                    target = tracker.detect(frame)

            requested, reason = follow.plan(target)

            # Position and obstacle distances should come from the flight controller and range sensors.
            # Until those are wired, the gate only applies arming and max-speed limits.
            sanitized = safety.sanitize(
                requested,
                armed=allow_motion and not dry_run,
                position_m=None,
                obstacles_m=None,
            )

            if mavlink is not None:
                mavlink.send_velocity(sanitized)

            now = time.monotonic()
            if now - last_print >= 1.0:
                print(
                    f"reason={reason} requested={requested.as_tuple()} "
                    f"sent={sanitized.as_tuple()}"
                )
                last_print = now

            time.sleep(0.05)
    except KeyboardInterrupt:
        print("pi-agent stopping")
    finally:
        if mavlink is not None:
            mavlink.send_velocity(Setpoint())
        if capture is not None:
            capture.release()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/hover.yaml")
    parser.add_argument("--camera-url")
    parser.add_argument("--mavlink")
    parser.add_argument("--dry-run", action="store_true", default=False)
    parser.add_argument("--allow-motion", action="store_true", default=False)
    parser.add_argument("--duration-seconds", type=float, default=0.0)
    args = parser.parse_args()
    run_agent(
        config_path=args.config,
        camera_url=args.camera_url,
        mavlink_connection=args.mavlink,
        dry_run=args.dry_run,
        allow_motion=args.allow_motion,
        duration_seconds=args.duration_seconds,
    )


if __name__ == "__main__":
    main()
