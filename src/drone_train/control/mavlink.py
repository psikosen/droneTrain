from __future__ import annotations

import time

from drone_train.control.safety import Setpoint


class MavlinkSetpointClient:
    """Sends body-frame velocity setpoints. It does not arm, take off, or change modes."""

    def __init__(
        self,
        connection: str,
        *,
        source_system: int = 250,
        source_component: int = 191,
    ):
        try:
            from pymavlink import mavutil
        except ImportError as exc:  # pragma: no cover - optional runtime dependency.
            raise SystemExit("Missing pymavlink. Install with: pip install -e '.[pi]'") from exc

        self.mavutil = mavutil
        self.master = mavutil.mavlink_connection(
            connection,
            source_system=source_system,
            source_component=source_component,
        )
        self.master.wait_heartbeat(timeout=10)
        self.target_system = self.master.target_system
        self.target_component = self.master.target_component

    def send_velocity(self, setpoint: Setpoint) -> None:
        mav = self.mavutil.mavlink
        type_mask = (
            mav.POSITION_TARGET_TYPEMASK_X_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_Y_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_Z_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_AX_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_AY_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_AZ_IGNORE
            | mav.POSITION_TARGET_TYPEMASK_YAW_IGNORE
        )
        now_ms = int(time.time() * 1000) & 0xFFFFFFFF
        self.master.mav.set_position_target_local_ned_send(
            now_ms,
            self.target_system,
            self.target_component,
            mav.MAV_FRAME_BODY_NED,
            type_mask,
            0.0,
            0.0,
            0.0,
            setpoint.vx_mps,
            setpoint.vy_mps,
            -setpoint.vz_mps,
            0.0,
            0.0,
            0.0,
            0.0,
            setpoint.yaw_rate_rps,
        )
