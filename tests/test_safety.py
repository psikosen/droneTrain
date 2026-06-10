import unittest

from drone_train.control.safety import SafetyGate, SafetyLimits, Setpoint


class SafetyGateTests(unittest.TestCase):
    def test_disarmed_blocks_motion(self):
        gate = SafetyGate(SafetyLimits())
        sent = gate.sanitize(Setpoint(0.3, 0.2, 0.1, 0.2), armed=False)
        self.assertEqual(sent.as_tuple(), (0.0, 0.0, 0.0, 0.0))

    def test_limits_speed(self):
        gate = SafetyGate(SafetyLimits(max_xy_speed_mps=0.35, max_z_speed_mps=0.25))
        sent = gate.sanitize(Setpoint(3.0, -3.0, 2.0, 5.0), armed=True)
        self.assertEqual(sent.vx_mps, 0.35)
        self.assertEqual(sent.vy_mps, -0.35)
        self.assertEqual(sent.vz_mps, 0.25)

    def test_front_obstacle_blocks_forward_motion(self):
        gate = SafetyGate(SafetyLimits(min_obstacle_m=0.6))
        sent = gate.sanitize(
            Setpoint(vx_mps=0.3),
            armed=True,
            obstacles_m={"front": 0.4},
        )
        self.assertEqual(sent.vx_mps, 0.0)

    def test_rear_obstacle_blocks_backward_motion(self):
        gate = SafetyGate(SafetyLimits(min_obstacle_m=0.6))
        sent = gate.sanitize(
            Setpoint(vx_mps=-0.3),
            armed=True,
            obstacles_m={"rear": 0.4},
        )
        self.assertEqual(sent.vx_mps, 0.0)

    def test_geofence_blocks_further_escape(self):
        gate = SafetyGate(SafetyLimits(geofence_half_extent_m=2.0))
        sent = gate.sanitize(Setpoint(vx_mps=0.3), armed=True, position_m=(2.1, 0.0, 1.0))
        self.assertEqual(sent.vx_mps, 0.0)


if __name__ == "__main__":
    unittest.main()
