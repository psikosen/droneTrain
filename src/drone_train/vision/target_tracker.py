from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from drone_train.control.safety import Setpoint, clamp


@dataclass(frozen=True)
class TargetObservation:
    center_x: float
    center_y: float
    area_fraction: float
    confidence: float


@dataclass(frozen=True)
class FollowConfig:
    desired_area_fraction: float = 0.10
    forward_gain: float = 0.8
    lateral_gain: float = 0.4
    vertical_gain: float = 0.3
    yaw_gain: float = 0.7
    confidence_min: float = 0.5


class FollowController:
    def __init__(self, config: FollowConfig):
        self.config = config

    def plan(self, target: TargetObservation | None) -> tuple[Setpoint, str]:
        if target is None:
            return Setpoint(), "no-target"
        if target.confidence < self.config.confidence_min:
            return Setpoint(), "low-confidence"

        distance_error = self.config.desired_area_fraction - target.area_fraction
        vx = self.config.forward_gain * distance_error
        vy = self.config.lateral_gain * target.center_x
        vz = -self.config.vertical_gain * target.center_y
        yaw_rate = self.config.yaw_gain * target.center_x

        return (
            Setpoint(
                vx_mps=clamp(vx, -0.5, 0.5),
                vy_mps=clamp(vy, -0.5, 0.5),
                vz_mps=clamp(vz, -0.4, 0.4),
                yaw_rate_rps=clamp(yaw_rate, -1.0, 1.0),
            ),
            "tracking",
        )


class ColorTargetTracker:
    def __init__(self, hsv_lower: list[int], hsv_upper: list[int]):
        try:
            import cv2
        except ImportError as exc:  # pragma: no cover - optional runtime dependency.
            raise SystemExit("Missing OpenCV. Install with: pip install -e '.[vision]'") from exc
        self.cv2 = cv2
        self.lower = np.array(hsv_lower, dtype=np.uint8)
        self.upper = np.array(hsv_upper, dtype=np.uint8)

    def detect(self, frame: np.ndarray) -> TargetObservation | None:
        height, width = frame.shape[:2]
        hsv = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2HSV)
        mask = self.cv2.inRange(hsv, self.lower, self.upper)
        mask = self.cv2.morphologyEx(mask, self.cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        contours, _ = self.cv2.findContours(mask, self.cv2.RETR_EXTERNAL, self.cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None

        contour = max(contours, key=self.cv2.contourArea)
        area = float(self.cv2.contourArea(contour))
        if area < 20.0:
            return None
        x, y, w, h = self.cv2.boundingRect(contour)
        center_x = ((x + 0.5 * w) / width - 0.5) * 2.0
        center_y = ((y + 0.5 * h) / height - 0.5) * 2.0
        area_fraction = area / float(width * height)
        confidence = clamp(area_fraction * 20.0, 0.0, 1.0)
        return TargetObservation(center_x, center_y, area_fraction, confidence)


class ArucoTargetTracker:
    def __init__(self, dictionary_name: str = "DICT_4X4_50"):
        try:
            import cv2
        except ImportError as exc:  # pragma: no cover - optional runtime dependency.
            raise SystemExit("Missing OpenCV. Install with: pip install -e '.[vision]'") from exc
        if not hasattr(cv2, "aruco"):
            raise SystemExit("Your OpenCV build lacks cv2.aruco. Install opencv-contrib-python.")
        self.cv2 = cv2
        dictionary_id = getattr(cv2.aruco, dictionary_name)
        self.dictionary = cv2.aruco.getPredefinedDictionary(dictionary_id)
        self.parameters = cv2.aruco.DetectorParameters()

    def detect(self, frame: np.ndarray) -> TargetObservation | None:
        gray = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2GRAY)
        corners, ids, _ = self.cv2.aruco.detectMarkers(gray, self.dictionary, parameters=self.parameters)
        if ids is None or len(corners) == 0:
            return None
        height, width = frame.shape[:2]
        points = corners[0][0]
        center = points.mean(axis=0)
        area = float(self.cv2.contourArea(points.astype(np.float32)))
        return TargetObservation(
            center_x=(float(center[0]) / width - 0.5) * 2.0,
            center_y=(float(center[1]) / height - 0.5) * 2.0,
            area_fraction=area / float(width * height),
            confidence=0.95,
        )


def follow_config_from_dict(data: dict[str, Any]) -> FollowConfig:
    follow = data.get("follow", {})
    return FollowConfig(
        desired_area_fraction=float(follow.get("desired_area_fraction", 0.10)),
        forward_gain=float(follow.get("forward_gain", 0.8)),
        lateral_gain=float(follow.get("lateral_gain", 0.4)),
        vertical_gain=float(follow.get("vertical_gain", 0.3)),
        yaw_gain=float(follow.get("yaw_gain", 0.7)),
        confidence_min=float(follow.get("confidence_min", 0.5)),
    )
