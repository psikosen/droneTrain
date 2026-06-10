import unittest

from drone_train.vision.target_tracker import FollowConfig, FollowController, TargetObservation


class FollowControllerTests(unittest.TestCase):
    def test_no_target_hovers(self):
        controller = FollowController(FollowConfig())
        setpoint, reason = controller.plan(None)
        self.assertEqual(reason, "no-target")
        self.assertEqual(setpoint.as_tuple(), (0.0, 0.0, 0.0, 0.0))

    def test_small_target_moves_forward_slowly(self):
        controller = FollowController(FollowConfig(desired_area_fraction=0.10))
        setpoint, reason = controller.plan(
            TargetObservation(center_x=0.0, center_y=0.0, area_fraction=0.03, confidence=0.9)
        )
        self.assertEqual(reason, "tracking")
        self.assertGreater(setpoint.vx_mps, 0.0)

    def test_target_to_right_yaws_and_strafes_right(self):
        controller = FollowController(FollowConfig())
        setpoint, _ = controller.plan(
            TargetObservation(center_x=0.5, center_y=0.0, area_fraction=0.10, confidence=0.9)
        )
        self.assertGreater(setpoint.vy_mps, 0.0)
        self.assertGreater(setpoint.yaw_rate_rps, 0.0)


if __name__ == "__main__":
    unittest.main()
