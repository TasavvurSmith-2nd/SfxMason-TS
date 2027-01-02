"""Expire the temporary preview cache after the review artifact is uploaded."""
from pathlib import Path
import time

from src.sfxmason_ts.asset_lifecycle import AssetCachePolicy
from src.sfxmason_ts.cache import LocalAssetCache


def main() -> None:
    root = Path("preview-output").resolve()
    cache = LocalAssetCache(AssetCachePolicy(root, max_bytes=32 * 1024 * 1024, ttl_seconds=86400))
    removed = cache.cleanup_expired(now_epoch=int(time.time()) + 86400)
    print(f"removed_temporary_audio_assets={len(removed)}")


if __name__ == "__main__":
    main()
