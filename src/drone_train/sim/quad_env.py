from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from drone_train.config import deep_get
from drone_train.sim.physics import (
    DronePhysicalConfig,
    QuadState,
    hover_action,
    range_box_distances,
    step_dynamics,
)

try:
    import gymnasium as gym
    from gymnasium import spaces
except ImportError as exc:  # pragma: no cover - exercised when training deps are absent.
    gym = None
    spaces = None
    _GYM_IMPORT_ERROR = exc
else:
    _GYM_IMPORT_ERROR = None


@dataclass(frozen=True)
class SimConfig:
    dt: float = 0.02
    episode_seconds: float = 8.0
    world_half_extent_m: float = 2.5
    target_height_m: float = 1.2
    target_motion_radius_m: float = 0.6
    target_motion_period_s: float = 12.0
    randomize_start: bool = True


def sim_config_from_dict(config: dict[str, Any]) -> SimConfig:
    return SimConfig(
        dt=float(deep_get(config, "sim.dt", 0.02)),
        episode_seconds=float(deep_get(config, "sim.episode_seconds", 8.0)),
        world_half_extent_m=float(deep_get(config, "sim.world_half_extent_m", 2.5)),
        target_height_m=float(deep_get(config, "sim.target_height_m", 1.2)),
        target_motion_radius_m=float(deep_get(config, "sim.target_motion_radius_m", 0.6)),
        target_motion_period_s=float(deep_get(config, "sim.target_motion_period_s", 12.0)),
        randomize_start=bool(deep_get(config, "sim.randomize_start", True)),
    )


def drone_config_from_dict(config: dict[str, Any]) -> DronePhysicalConfig:
    return DronePhysicalConfig(
        mass_kg=float(deep_get(config, "drone.mass_kg", 0.85)),
        arm_length_m=float(deep_get(config, "drone.arm_length_m", 0.18)),
        max_motor_thrust_n=float(deep_get(config, "drone.max_motor_thrust_n", 4.5)),
        yaw_torque_coeff=float(deep_get(config, "drone.yaw_torque_coeff", 0.018)),
        angular_damping=float(deep_get(config, "drone.angular_damping", 0.08)),
        linear_damping=float(deep_get(config, "drone.linear_damping", 0.05)),
        max_tilt_rad=float(deep_get(config, "drone.max_tilt_rad", 0.75)),
    )


class QuadHoverEnv(gym.Env if gym is not None else object):
    metadata = {"render_modes": []}

    def __init__(self, config: dict[str, Any] | None = None):
        if gym is None or spaces is None:
            raise ImportError("gymnasium is required for QuadHoverEnv") from _GYM_IMPORT_ERROR
        self.raw_config = config or {}
        self.sim_cfg = sim_config_from_dict(self.raw_config)
        self.drone_cfg = drone_config_from_dict(self.raw_config)
        self.max_steps = int(self.sim_cfg.episode_seconds / self.sim_cfg.dt)
        self.state = QuadState.zero(self.sim_cfg.target_height_m)
        self.previous_action = hover_action(self.drone_cfg)
        self.step_count = 0
        self.target_position_m = np.array([0.0, 0.0, self.sim_cfg.target_height_m], dtype=np.float32)

        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(24,), dtype=np.float32)
        self.action_space = spaces.Box(low=0.0, high=1.0, shape=(4,), dtype=np.float32)

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        self.step_count = 0
        self.previous_action = hover_action(self.drone_cfg)
        self.target_position_m = np.array([0.0, 0.0, self.sim_cfg.target_height_m], dtype=np.float32)

        if self.sim_cfg.randomize_start:
            position = np.array(
                [
                    self.np_random.uniform(-0.2, 0.2),
                    self.np_random.uniform(-0.2, 0.2),
                    self.np_random.uniform(self.sim_cfg.target_height_m - 0.15, self.sim_cfg.target_height_m + 0.15),
                ],
                dtype=np.float32,
            )
            euler = np.array(
                [
                    self.np_random.uniform(-0.06, 0.06),
                    self.np_random.uniform(-0.06, 0.06),
                    self.np_random.uniform(-0.2, 0.2),
                ],
                dtype=np.float32,
            )
        else:
            position = np.array([0.0, 0.0, self.sim_cfg.target_height_m], dtype=np.float32)
            euler = np.zeros(3, dtype=np.float32)

        self.state = QuadState(
            position_m=position,
            velocity_mps=np.zeros(3, dtype=np.float32),
            euler_rad=euler,
            angular_rate_rps=np.zeros(3, dtype=np.float32),
        )
        return self._observation(), {}

    def step(self, action: np.ndarray):
        self.step_count += 1
        self._update_target()
        self.state = step_dynamics(self.state, action, self.sim_cfg.dt, self.drone_cfg)

        obs = self._observation()
        reward = self._reward(action)
        terminated = self._terminated()
        truncated = self.step_count >= self.max_steps
        info = {
            "target_position_m": self.target_position_m.copy(),
            "position_m": self.state.position_m.copy(),
        }
        self.previous_action = np.asarray(action, dtype=np.float32).copy()
        return obs, reward, terminated, truncated, info

    def _update_target(self) -> None:
        radius = self.sim_cfg.target_motion_radius_m
        if radius <= 0:
            self.target_position_m[:] = [0.0, 0.0, self.sim_cfg.target_height_m]
            return
        t = self.step_count * self.sim_cfg.dt
        omega = 2.0 * np.pi / max(self.sim_cfg.target_motion_period_s, self.sim_cfg.dt)
        self.target_position_m[:] = [
            radius * np.sin(omega * t),
            0.5 * radius * np.sin(0.5 * omega * t),
            self.sim_cfg.target_height_m,
        ]

    def _observation(self) -> np.ndarray:
        ranges = range_box_distances(self.state.position_m, self.sim_cfg.world_half_extent_m)
        target_error = self.target_position_m - self.state.position_m
        obs = np.concatenate(
            [
                self.state.position_m,
                self.state.velocity_mps,
                np.sin(self.state.euler_rad),
                np.cos(self.state.euler_rad),
                self.state.angular_rate_rps,
                target_error,
                np.clip(ranges / self.sim_cfg.world_half_extent_m, 0.0, 1.0),
            ]
        )
        return obs.astype(np.float32)

    def _reward(self, action: np.ndarray) -> float:
        position_error = float(np.linalg.norm(self.target_position_m - self.state.position_m))
        velocity = float(np.linalg.norm(self.state.velocity_mps))
        tilt = float(np.linalg.norm(self.state.euler_rad[:2]))
        rates = float(np.linalg.norm(self.state.angular_rate_rps))
        action_change = float(np.linalg.norm(np.asarray(action, dtype=np.float32) - self.previous_action))
        min_range = float(np.min(range_box_distances(self.state.position_m, self.sim_cfg.world_half_extent_m)))
        wall_penalty = max(0.0, 0.45 - min_range) * 3.0

        reward = 2.0
        reward -= 1.8 * position_error
        reward -= 0.25 * velocity
        reward -= 0.35 * tilt
        reward -= 0.04 * rates
        reward -= 0.02 * action_change
        reward -= wall_penalty
        return float(reward)

    def _terminated(self) -> bool:
        x, y, z = self.state.position_m
        half = self.sim_cfg.world_half_extent_m
        hit_box = abs(x) > half or abs(y) > half or z < 0.02 or z > half
        over_tilt = np.any(np.abs(self.state.euler_rad[:2]) > self.drone_cfg.max_tilt_rad)
        return bool(hit_box or over_tilt)
