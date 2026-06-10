import unittest

from drone_train.streaming.manifest import parse_stream_manifest


class StreamingManifestTests(unittest.TestCase):
    def test_parses_named_video_tracks(self):
        manifest = parse_stream_manifest(
            {
                "livekit": {"room": "droneTrain", "telemetry_topic": "drone.telemetry"},
                "video_tracks": [
                    {
                        "name": "front",
                        "role": "owner follow",
                        "source": "pi-camera-0",
                        "resolution": "640x480",
                        "fps": 15,
                    },
                    {
                        "name": "down",
                        "role": "floor cues",
                        "source": "downward-camera",
                        "resolution": "320x240",
                        "fps": 10,
                    },
                ],
                "telemetry_fields": ["drone", "motors"],
            }
        )

        self.assertEqual(manifest.livekit.room, "droneTrain")
        self.assertEqual([track.name for track in manifest.video_tracks], ["front", "down"])
        self.assertEqual(manifest.telemetry_fields, ("drone", "motors"))

    def test_rejects_duplicate_track_names(self):
        with self.assertRaisesRegex(ValueError, "Duplicate video track name"):
            parse_stream_manifest(
                {
                    "video_tracks": [
                        {"name": "front", "fps": 10},
                        {"name": "front", "fps": 10},
                    ]
                }
            )


if __name__ == "__main__":
    unittest.main()
