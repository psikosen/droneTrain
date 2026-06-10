import json
import unittest

from drone_train.streaming.manifest import parse_stream_manifest
from drone_train.streaming.tokens import build_livekit_token, role_to_request


class FakeVideoGrants:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


class FakeAccessToken:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.identity = ""
        self.name = ""
        self.grants = None
        self.ttl = None

    def with_identity(self, identity):
        self.identity = identity
        return self

    def with_grants(self, grants):
        self.grants = grants
        return self

    def with_ttl(self, ttl):
        self.ttl = ttl
        return self

    def with_name(self, name):
        self.name = name
        return self

    def to_jwt(self):
        return json.dumps(
            {
                "api_key": self.api_key,
                "identity": self.identity,
                "name": self.name,
                "grants": self.grants.kwargs,
                "ttl_seconds": int(self.ttl.total_seconds()),
            },
            sort_keys=True,
        )


class FakeLiveKitAPI:
    AccessToken = FakeAccessToken
    VideoGrants = FakeVideoGrants


class StreamingTokenTests(unittest.TestCase):
    def test_builds_viewer_token_grants(self):
        manifest = parse_stream_manifest({"livekit": {"room": "droneTrain"}})
        request = role_to_request("browser-dashboard", "viewer", 30, "Dashboard")
        token = build_livekit_token(
            manifest,
            request,
            api_key="devkey",
            api_secret="secret",
            livekit_api=FakeLiveKitAPI,
        )
        decoded = json.loads(token)

        self.assertEqual(decoded["identity"], "browser-dashboard")
        self.assertEqual(decoded["name"], "Dashboard")
        self.assertEqual(decoded["ttl_seconds"], 1800)
        self.assertEqual(
            decoded["grants"],
            {
                "can_publish": False,
                "can_publish_data": False,
                "can_subscribe": True,
                "room": "droneTrain",
                "room_join": True,
            },
        )

    def test_builds_publisher_token_grants(self):
        manifest = parse_stream_manifest({"livekit": {"room": "droneTrain"}})
        request = role_to_request("pi-companion", "publisher", 60)
        token = build_livekit_token(
            manifest,
            request,
            api_key="devkey",
            api_secret="secret",
            livekit_api=FakeLiveKitAPI,
        )
        decoded = json.loads(token)

        self.assertEqual(decoded["identity"], "pi-companion")
        self.assertTrue(decoded["grants"]["can_publish"])
        self.assertTrue(decoded["grants"]["can_publish_data"])
        self.assertFalse(decoded["grants"]["can_subscribe"])


if __name__ == "__main__":
    unittest.main()
