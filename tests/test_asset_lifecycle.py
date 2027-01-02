import unittest
from pathlib import Path

from src.sfxmason_ts.asset_lifecycle import (
    AssetCachePolicy, AcquiredAsset, validate_cached_asset,
)
from src.sfxmason_ts.contracts import AssetProvenance


class AssetLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.policy = AssetCachePolicy(Path("/tmp/owned-audio-cache"), 10_000_000, 3600)
        self.provenance = AssetProvenance(
            "asset-1", "original_generation", "repo-owned generator",
            "original generation", content_sha256="a" * 64,
        )

    def test_asset_must_be_inside_owned_cache(self):
        asset = AcquiredAsset("asset-1", Path("/tmp/outside.wav"), self.provenance,
                              1000, "a" * 64, 2000)
        with self.assertRaisesRegex(ValueError, "inside"):
            validate_cached_asset(asset, self.policy, 1000)

    def test_asset_must_respect_cache_size(self):
        asset = AcquiredAsset("asset-1", Path("/tmp/owned-audio-cache/out.wav"),
                              self.provenance, 20_000_000, "a" * 64, 2000)
        with self.assertRaisesRegex(ValueError, "size limit"):
            validate_cached_asset(asset, self.policy, 1000)

    def test_expired_asset_is_rejected(self):
        asset = AcquiredAsset("asset-1", Path("/tmp/owned-audio-cache/out.wav"),
                              self.provenance, 1000, "a" * 64, 900)
        with self.assertRaisesRegex(ValueError, "expired"):
            validate_cached_asset(asset, self.policy, 1000)

    def test_valid_temporary_asset_passes(self):
        asset = AcquiredAsset("asset-1", Path("/tmp/owned-audio-cache/out.wav"),
                              self.provenance, 1000, "a" * 64, 2000)
        validate_cached_asset(asset, self.policy, 1000)

    def test_persistent_cache_policy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cleanup"):
            AssetCachePolicy(Path("/tmp/owned-audio-cache"), 1000, 60, False)


if __name__ == "__main__":
    unittest.main()
