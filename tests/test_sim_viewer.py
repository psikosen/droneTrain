import unittest

from drone_train.viewer.sim_server import telemetry_sample


class SimViewerTests(unittest.TestCase):
    def test_telemetry_sample_has_camera_and_ranges(self):
        sample = telemetry_sample(1.0)
        self.assertIn("drone", sample)
        self.assertIn("camera", sample)
        self.assertIn("cameras", sample)
        self.assertIn("obstacles_m", sample)
        self.assertIn("imu", sample)
        self.assertIn("motors", sample)
        self.assertIn("stabilizer", sample)
        self.assertGreater(sample["camera"]["confidence"], 0)
        self.assertGreater(sample["obstacles_m"]["front"], 0)
        self.assertEqual(
            set(sample["cameras"].keys()),
            {"front", "left", "right", "rear", "down"},
        )
        self.assertIn("roll_deg", sample["imu"])
        self.assertIn("pitch_deg", sample["imu"])
        self.assertIn("yaw_deg", sample["imu"])
        self.assertIn("front_left", sample["motors"])
        self.assertIn("self_balance_score", sample["stabilizer"])


if __name__ == "__main__":
    unittest.main()
