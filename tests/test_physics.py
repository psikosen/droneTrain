import unittest

import numpy as np

from drone_train.sim.physics import DronePhysicalConfig, QuadState, hover_action, step_dynamics


class PhysicsTests(unittest.TestCase):
    def test_hover_action_nearly_holds_altitude_for_one_step(self):
        cfg = DronePhysicalConfig()
        state = QuadState.zero(height_m=1.2)
        next_state = step_dynamics(state, hover_action(cfg), 0.02, cfg)
        self.assertLess(abs(float(next_state.velocity_mps[2])), 0.01)
        self.assertLess(abs(float(next_state.position_m[2] - 1.2)), 0.001)

    def test_unbalanced_motor_action_creates_angular_motion(self):
        cfg = DronePhysicalConfig()
        state = QuadState.zero(height_m=1.2)
        action = np.array([0.8, 0.4, 0.4, 0.4], dtype=np.float32)
        next_state = step_dynamics(state, action, 0.02, cfg)
        self.assertGreater(float(np.linalg.norm(next_state.angular_rate_rps)), 0.0)


if __name__ == "__main__":
    unittest.main()
