import unittest

from drone_train.research.agents import flatten_model_watchlist, model_snapshot_from_payload


class ResearchAgentTests(unittest.TestCase):
    def test_flatten_watchlist_ignores_non_hf_shortnames(self):
        config = {
            "model_watchlist": {
                "text": ["LiquidAI/LFM2.5-350M", "yolo-world"],
                "vision": ["LiquidAI/LFM2.5-VL-450M"],
            }
        }
        self.assertEqual(
            flatten_model_watchlist(config),
            ["LiquidAI/LFM2.5-350M", "LiquidAI/LFM2.5-VL-450M"],
        )

    def test_model_snapshot_parses_payload(self):
        snapshot = model_snapshot_from_payload(
            "org/model",
            {
                "pipeline_tag": "text-generation",
                "tags": ["a", "b"],
                "downloads": 123,
                "likes": 4,
                "gated": False,
                "lastModified": "2026-01-01T00:00:00.000Z",
            },
        )
        self.assertEqual(snapshot.model_id, "org/model")
        self.assertEqual(snapshot.pipeline_tag, "text-generation")
        self.assertEqual(snapshot.tags, ("a", "b"))
        self.assertEqual(snapshot.downloads, 123)


if __name__ == "__main__":
    unittest.main()
