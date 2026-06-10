from __future__ import annotations

import argparse
import json
import math
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
WEB_ROOT = REPO_ROOT / "web"


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def camera_observation(
    name: str,
    *,
    bearing_rad: float,
    rel_x: float,
    rel_y: float,
    range_m: float,
    t: float,
    target_area: float,
) -> dict[str, object]:
    target_angle = math.atan2(rel_y, rel_x)
    angle_error = math.atan2(math.sin(target_angle - bearing_rad), math.cos(target_angle - bearing_rad))
    visible = abs(angle_error) < 0.82 and name != "down"
    side_bias = {
        "front": 0.0,
        "left": 0.6,
        "right": -0.5,
        "rear": 0.2,
        "down": 0.0,
    }[name]
    obstacle = range_m + 0.08 * math.sin(t * 1.4 + side_bias)
    confidence = 0.88 if visible else 0.15
    return {
        "label": name,
        "target_visible": visible,
        "center_x": round(clamp(angle_error / 0.82, -0.95, 0.95), 3) if visible else 0.0,
        "center_y": round(0.12 * math.sin(t * 0.7 + side_bias), 3) if visible else 0.0,
        "area_fraction": round(target_area if visible else 0.0, 3),
        "confidence": round(confidence, 2),
        "range_m": round(clamp(obstacle, 0.28, 3.0), 2),
        "bearing_deg": round(math.degrees(bearing_rad), 1),
    }


def telemetry_sample(t: float) -> dict[str, object]:
    target_x = 0.85 * math.sin(t * 0.42)
    target_y = 0.55 * math.sin(t * 0.31)
    drone_x = 0.35 * math.sin(t * 0.36 + 0.6)
    drone_y = 0.22 * math.sin(t * 0.29)
    drone_z = 1.18 + 0.04 * math.sin(t * 0.8)
    roll = 0.07 * math.sin(t * 1.35)
    pitch = 0.055 * math.cos(t * 1.1)
    yaw = 0.35 * math.sin(t * 0.2)
    roll_rate = 0.07 * 1.35 * math.cos(t * 1.35)
    pitch_rate = -0.055 * 1.1 * math.sin(t * 1.1)
    yaw_rate = 0.35 * 0.2 * math.cos(t * 0.2)

    rel_x = target_x - drone_x
    rel_y = target_y - drone_y
    distance = max(0.25, math.hypot(rel_x, rel_y))
    camera_x = max(-0.95, min(0.95, rel_y / 1.4))
    camera_y = max(-0.75, min(0.75, (1.2 - drone_z) / 0.8))
    area = max(0.02, min(0.22, 0.11 / (distance * distance + 0.35)))
    altitude_error = 1.2 - drone_z
    roll_correction = -roll * 0.75 - roll_rate * 0.08
    pitch_correction = -pitch * 0.75 - pitch_rate * 0.08
    altitude_correction = clamp(altitude_error * 0.18, -0.05, 0.05)
    base_throttle = 0.52 + altitude_correction
    motors = {
        "front_left": clamp(base_throttle - roll_correction + pitch_correction, 0.0, 1.0),
        "front_right": clamp(base_throttle + roll_correction + pitch_correction, 0.0, 1.0),
        "rear_right": clamp(base_throttle + roll_correction - pitch_correction, 0.0, 1.0),
        "rear_left": clamp(base_throttle - roll_correction - pitch_correction, 0.0, 1.0),
    }
    motor_values = list(motors.values())
    front_range = 1.4 + 0.35 * math.sin(t * 0.7)
    left_range = 1.1 + 0.25 * math.cos(t * 0.5)
    right_range = 1.35 + 0.2 * math.sin(t * 0.4)
    rear_range = 1.75 + 0.18 * math.cos(t * 0.32)
    down_range = drone_z
    cameras = {
        "front": camera_observation(
            "front",
            bearing_rad=0.0,
            rel_x=rel_x,
            rel_y=rel_y,
            range_m=front_range,
            t=t,
            target_area=area,
        ),
        "left": camera_observation(
            "left",
            bearing_rad=math.pi / 2.0,
            rel_x=rel_x,
            rel_y=rel_y,
            range_m=left_range,
            t=t,
            target_area=area * 0.75,
        ),
        "right": camera_observation(
            "right",
            bearing_rad=-math.pi / 2.0,
            rel_x=rel_x,
            rel_y=rel_y,
            range_m=right_range,
            t=t,
            target_area=area * 0.75,
        ),
        "rear": camera_observation(
            "rear",
            bearing_rad=math.pi,
            rel_x=rel_x,
            rel_y=rel_y,
            range_m=rear_range,
            t=t,
            target_area=area * 0.6,
        ),
        "down": {
            "label": "down",
            "target_visible": False,
            "center_x": round(0.08 * math.sin(t * 0.9), 3),
            "center_y": round(0.08 * math.cos(t * 0.7), 3),
            "area_fraction": 0.0,
            "confidence": 0.84,
            "range_m": round(down_range, 2),
            "bearing_deg": -90.0,
            "optical_flow_quality": round(0.72 + 0.16 * math.sin(t * 0.44), 2),
            "floor_lock": True,
        },
    }

    return {
        "time_s": round(t, 3),
        "drone": {
            "x": round(drone_x, 3),
            "y": round(drone_y, 3),
            "z": round(drone_z, 3),
            "yaw": round(yaw, 3),
            "roll": round(roll, 4),
            "pitch": round(pitch, 4),
            "roll_deg": round(math.degrees(roll), 2),
            "pitch_deg": round(math.degrees(pitch), 2),
            "yaw_deg": round(math.degrees(yaw), 2),
        },
        "target": {
            "x": round(target_x, 3),
            "y": round(target_y, 3),
            "z": 1.2,
        },
        "camera": {
            "center_x": round(camera_x, 3),
            "center_y": round(camera_y, 3),
            "area_fraction": round(area, 3),
            "confidence": 0.92,
        },
        "cameras": cameras,
        "obstacles_m": {
            "front": round(front_range, 2),
            "left": round(left_range, 2),
            "right": round(right_range, 2),
            "rear": round(rear_range, 2),
            "down": round(down_range, 2),
        },
        "imu": {
            "roll_deg": round(math.degrees(roll), 2),
            "pitch_deg": round(math.degrees(pitch), 2),
            "yaw_deg": round(math.degrees(yaw), 2),
            "roll_rate_dps": round(math.degrees(roll_rate), 2),
            "pitch_rate_dps": round(math.degrees(pitch_rate), 2),
            "yaw_rate_dps": round(math.degrees(yaw_rate), 2),
            "balance_error_deg": round(math.degrees(math.hypot(roll, pitch)), 2),
        },
        "motors": {key: round(value, 3) for key, value in motors.items()},
        "stabilizer": {
            "target_altitude_m": 1.2,
            "altitude_error_m": round(altitude_error, 3),
            "roll_correction": round(roll_correction, 3),
            "pitch_correction": round(pitch_correction, 3),
            "motor_spread": round(max(motor_values) - min(motor_values), 3),
            "self_balance_score": round(clamp(1.0 - math.hypot(roll, pitch) / 0.18, 0.0, 1.0), 2),
        },
        "mode": "sim-follow-dry-run",
    }


class SimViewerHandler(BaseHTTPRequestHandler):
    server_version = "droneTrainSimViewer/0.1"

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._serve_index()
        elif self.path == "/events":
            self._serve_events()
        elif self.path == "/snapshot":
            self._serve_json(telemetry_sample(time.monotonic() % 3600.0))
        else:
            self.send_error(404, "not found")

    def log_message(self, format: str, *args: object) -> None:
        return

    def _serve_index(self) -> None:
        html_path = WEB_ROOT / "companion_viewer.html"
        body = html_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_json(self, payload: dict[str, object]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_events(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        start = time.monotonic()
        while True:
            payload = telemetry_sample(time.monotonic() - start)
            message = f"data: {json.dumps(payload)}\n\n".encode("utf-8")
            try:
                self.wfile.write(message)
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                break
            time.sleep(0.05)


def run_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), SimViewerHandler)
    print(f"sim viewer running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("sim viewer stopping")
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    run_server(args.host, args.port)


if __name__ == "__main__":
    main()
