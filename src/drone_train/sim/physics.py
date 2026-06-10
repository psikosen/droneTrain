from __future__ import annotations

from dataclasses import dataclass

import numpy as np


GRAVITY_MPS2 = 9.80665


@dataclass(frozen=True)
class DronePhysicalConfig:
    mass_kg: float = 0.85
    arm_length_m: float = 0.18
    max_motor_thrust_n: float = 4.5
    yaw_torque_coeff: float = 0.018
    angular_damping: float = 0.08
    linear_damping: float = 0.05
    max_tilt_rad: float = 0.75


@dataclass
class QuadState:
    position_m: np.ndarray
    velocity_mps: np.ndarray
    euler_rad: np.ndarray
    angular_rate_rps: np.ndarray

    @classmethod
    def zero(cls, height_m: float = 1.0) -> "QuadState":
        return cls(
            position_m=np.array([0.0, 0.0, height_m], dtype=np.float32),
            velocity_mps=np.zeros(3, dtype=np.float32),
            euler_rad=np.zeros(3, dtype=np.float32),
            angular_rate_rps=np.zeros(3, dtype=np.float32),
        )

    def copy(self) -> "QuadState":
        return QuadState(
            self.position_m.copy(),
            self.velocity_mps.copy(),
            self.euler_rad.copy(),
            self.angular_rate_rps.copy(),
        )


def rotation_matrix_zyx(euler_rad: np.ndarray) -> np.ndarray:
    roll, pitch, yaw = euler_rad
    cr, sr = np.cos(roll), np.sin(roll)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    return np.array(
        [
            [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr],
        ],
        dtype=np.float32,
    )


def motor_thrusts(action: np.ndarray, cfg: DronePhysicalConfig) -> np.ndarray:
    clipped = np.clip(np.asarray(action, dtype=np.float32), 0.0, 1.0)
    return clipped * cfg.max_motor_thrust_n


def step_dynamics(
    state: QuadState,
    action: np.ndarray,
    dt: float,
    cfg: DronePhysicalConfig,
) -> QuadState:
    thrusts = motor_thrusts(action, cfg)
    total_thrust_n = float(np.sum(thrusts))
    rotation = rotation_matrix_zyx(state.euler_rad)

    body_force = np.array([0.0, 0.0, total_thrust_n], dtype=np.float32)
    world_force = rotation @ body_force
    gravity = np.array([0.0, 0.0, -GRAVITY_MPS2], dtype=np.float32)
    acceleration = world_force / cfg.mass_kg + gravity
    acceleration -= cfg.linear_damping * state.velocity_mps

    # Motor order: front-left, front-right, rear-right, rear-left.
    arm = cfg.arm_length_m
    motor_xy = np.array(
        [[arm, -arm], [arm, arm], [-arm, arm], [-arm, -arm]],
        dtype=np.float32,
    )
    roll_torque = float(np.sum(motor_xy[:, 1] * thrusts))
    pitch_torque = float(np.sum(-motor_xy[:, 0] * thrusts))
    yaw_torque = float(cfg.yaw_torque_coeff * (thrusts[0] - thrusts[1] + thrusts[2] - thrusts[3]))
    torque = np.array([roll_torque, pitch_torque, yaw_torque], dtype=np.float32)

    inertia = np.array([0.012, 0.012, 0.024], dtype=np.float32)
    angular_acceleration = torque / inertia - cfg.angular_damping * state.angular_rate_rps

    next_velocity = state.velocity_mps + acceleration * dt
    next_position = state.position_m + next_velocity * dt
    next_rates = state.angular_rate_rps + angular_acceleration * dt
    next_euler = state.euler_rad + next_rates * dt
    next_euler = wrap_angles(next_euler)

    return QuadState(
        position_m=next_position.astype(np.float32),
        velocity_mps=next_velocity.astype(np.float32),
        euler_rad=next_euler.astype(np.float32),
        angular_rate_rps=next_rates.astype(np.float32),
    )


def hover_action(cfg: DronePhysicalConfig) -> np.ndarray:
    per_motor = (cfg.mass_kg * GRAVITY_MPS2) / (4.0 * cfg.max_motor_thrust_n)
    return np.full(4, np.clip(per_motor, 0.0, 1.0), dtype=np.float32)


def wrap_angles(euler_rad: np.ndarray) -> np.ndarray:
    return ((euler_rad + np.pi) % (2.0 * np.pi) - np.pi).astype(np.float32)


def range_box_distances(position_m: np.ndarray, half_extent_m: float) -> np.ndarray:
    x, y, z = position_m
    return np.array(
        [
            half_extent_m - x,
            half_extent_m + x,
            half_extent_m - y,
            half_extent_m + y,
            half_extent_m - z,
            z,
        ],
        dtype=np.float32,
    )
