from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class SafetyLimits:
    max_xy_speed_mps: float = 0.35
    max_z_speed_mps: float = 0.25
    max_yaw_rate_rps: float = 0.5
    geofence_half_extent_m: float = 2.0
    min_altitude_m: float = 0.4
    max_altitude_m: float = 1.8
    min_obstacle_m: float = 0.6
    heartbeat_timeout_s: float = 0.5


@dataclass(frozen=True)
class Setpoint:
    vx_mps: float = 0.0
    vy_mps: float = 0.0
    vz_mps: float = 0.0
    yaw_rate_rps: float = 0.0

    def as_tuple(self) -> tuple[float, float, float, float]:
        return (self.vx_mps, self.vy_mps, self.vz_mps, self.yaw_rate_rps)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def obstacle_range(obstacles_m: Mapping[str, float], *names: str) -> float:
    return min((obstacles_m.get(name, float("inf")) for name in names), default=float("inf"))


class SafetyGate:
    """Clamps and blocks companion-computer setpoints before they reach the FC."""

    def __init__(self, limits: SafetyLimits):
        self.limits = limits

    def sanitize(
        self,
        requested: Setpoint,
        *,
        armed: bool,
        position_m: tuple[float, float, float] | None = None,
        obstacles_m: Mapping[str, float] | None = None,
    ) -> Setpoint:
        if not armed:
            return Setpoint()

        vx = clamp(requested.vx_mps, -self.limits.max_xy_speed_mps, self.limits.max_xy_speed_mps)
        vy = clamp(requested.vy_mps, -self.limits.max_xy_speed_mps, self.limits.max_xy_speed_mps)
        vz = clamp(requested.vz_mps, -self.limits.max_z_speed_mps, self.limits.max_z_speed_mps)
        yaw_rate = clamp(requested.yaw_rate_rps, -self.limits.max_yaw_rate_rps, self.limits.max_yaw_rate_rps)

        if position_m is not None:
            x, y, z = position_m
            half = self.limits.geofence_half_extent_m
            if x >= half and vx > 0:
                vx = 0.0
            if x <= -half and vx < 0:
                vx = 0.0
            if y >= half and vy > 0:
                vy = 0.0
            if y <= -half and vy < 0:
                vy = 0.0
            if z >= self.limits.max_altitude_m and vz > 0:
                vz = 0.0
            if z <= self.limits.min_altitude_m and vz < 0:
                vz = 0.0

        if obstacles_m:
            too_close = self.limits.min_obstacle_m
            if obstacle_range(obstacles_m, "front") < too_close and vx > 0:
                vx = 0.0
            if obstacle_range(obstacles_m, "rear", "back") < too_close and vx < 0:
                vx = 0.0
            if obstacle_range(obstacles_m, "right") < too_close and vy > 0:
                vy = 0.0
            if obstacle_range(obstacles_m, "left") < too_close and vy < 0:
                vy = 0.0
            if obstacle_range(obstacles_m, "up") < too_close and vz > 0:
                vz = 0.0
            if obstacle_range(obstacles_m, "down") < too_close and vz < 0:
                vz = 0.0

        return Setpoint(vx, vy, vz, yaw_rate)
