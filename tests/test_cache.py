import hashlib
import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.cache import LocalAssetCache
from src.sfxmason_ts.asset_lifecycle import AssetCachePolicy
from src.sfxmason_ts.contracts import AssetProvenance


class LocalAssetCacheTests(unittest.TestCase):
    def test_register_verify_and_expire_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            asset_path = root / "rain.wav"
            asset_path.write_bytes(b"temporary-audio-bytes")
            cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=1024, ttl_seconds=60))
            provenance = AssetProvenance(
                "rain-asset", "procedural", "local-sfx-renderer",
                "original procedural synthesis; no third-party samples",
            )
            asset = cache.register("rain-asset", asset_path, provenance, now_epoch=1000)
            self.assertEqual(asset.sha256, hashlib.sha256(asset_path.read_bytes()).hexdigest())
            cache.verify(asset, now_epoch=1020)
            self.assertEqual(cache.cleanup_expired(now_epoch=1059), ())
            removed = cache.cleanup_expired(now_epoch=1060)
            self.assertEqual(removed, (asset_path,))
            self.assertFalse(asset_path.exists())

    def test_explicit_cleanup_removes_audio_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            asset_path = root / "approved-after-review.wav"
            asset_path.write_bytes(b"short-lived-audio")
            cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=1024, ttl_seconds=3600))
            provenance = AssetProvenance(
                "reviewed-asset", "procedural", "local-renderer",
                "original generated audio; no third-party samples",
            )
            asset = cache.register("reviewed-asset", asset_path, provenance, now_epoch=2000)
            metadata = tuple(cache.metadata_root.glob("*.json"))
            self.assertEqual(len(metadata), 1)
            self.assertTrue(cache.cleanup(asset))
            self.assertFalse(asset_path.exists())
            self.assertFalse(metadata[0].exists())
            self.assertFalse(cache.cleanup(asset))

    def test_rejects_outside_path_and_changed_asset_bytes(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp).resolve()
            outside_path = Path(outside) / "external.wav"
            outside_path.write_bytes(b"outside")
            cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=1024, ttl_seconds=60))
            provenance = AssetProvenance("x", "procedural", "renderer", "original")
            with self.assertRaisesRegex(ValueError, "inside"):
                cache.register("x", outside_path, provenance, now_epoch=1000)
            inside = root / "inside.wav"
            inside.write_bytes(b"before")
            asset = cache.register("x", inside, provenance, now_epoch=1000)
            inside.write_bytes(b"after!")
            with self.assertRaisesRegex(ValueError, "SHA-256 changed"):
                cache.verify(asset, now_epoch=1010)

    def test_rejects_size_limit_and_bad_provenance_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            path = root / "asset.wav"
            path.write_bytes(b"0123456789")
            small_cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=5, ttl_seconds=60))
            provenance = AssetProvenance("x", "procedural", "renderer", "original")
            with self.assertRaisesRegex(ValueError, "size limit"):
                small_cache.register("x", path, provenance, now_epoch=1000)
            large_cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=100, ttl_seconds=60))
            bad_hash = AssetProvenance(
                "x", "procedural", "renderer", "original", content_sha256="0" * 64,
            )
            with self.assertRaisesRegex(ValueError, "provenance SHA-256"):
                large_cache.register("x", path, bad_hash, now_epoch=1000)


if __name__ == "__main__":
    unittest.main()
