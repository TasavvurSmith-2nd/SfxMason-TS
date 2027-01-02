"""Local, bounded asset-cache lifecycle contracts; no remote storage integration."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from .contracts import AssetProvenance


@dataclass(frozen=True)
class AssetCachePolicy:
    root: Path
    max_bytes: int
    ttl_seconds: int
    cleanup_after_use: bool = True

    def __post_init__(self) -> None:
        if not self.root.is_absolute():
            raise ValueError("cache root must be an absolute local path")
        if self.max_bytes <= 0 or self.ttl_seconds <= 0:
            raise ValueError("cache byte limit and TTL must be positive")
        if not self.cleanup_after_use:
            raise ValueError("generated/acquired assets must be eligible for cleanup")


@dataclass(frozen=True)
class AcquiredAsset:
    asset_id: str
    path: Path
    provenance: AssetProvenance
    size_bytes: int
    sha256: str
    expires_at_epoch: int
    temporary: bool = True

    def __post_init__(self) -> None:
        if not self.asset_id or not self.path.is_absolute():
            raise ValueError("asset_id and absolute local asset path are required")
        if self.size_bytes <= 0 or self.expires_at_epoch <= 0:
            raise ValueError("asset size and expiry must be positive")
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256.lower()):
            raise ValueError("asset sha256 must be a 64-character hexadecimal digest")
        if self.provenance.content_sha256 and self.provenance.content_sha256.lower() != self.sha256.lower():
            raise ValueError("asset digest does not match provenance digest")
        if not self.temporary:
            raise ValueError("assets in this phase must use temporary local caching")


@runtime_checkable
class AssetAcquirer(Protocol):
    def acquire(self, asset_id: str, policy: AssetCachePolicy) -> AcquiredAsset: ...


def validate_cached_asset(asset: AcquiredAsset, policy: AssetCachePolicy,
                          now_epoch: int) -> None:
    """Ensure an acquired asset stays inside the repo-owned temporary cache."""
    root = policy.root.resolve()
    path = asset.path.resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ValueError("asset path must remain inside the repository-owned cache root") from exc
    if asset.size_bytes > policy.max_bytes:
        raise ValueError("asset exceeds configured cache size limit")
    if asset.expires_at_epoch <= now_epoch:
        raise ValueError("asset cache entry has expired")
    if asset.expires_at_epoch - now_epoch > policy.ttl_seconds:
        raise ValueError("asset expiry exceeds configured cache TTL")
    if not asset.temporary:
        raise ValueError("persistent asset storage is not allowed by this cache policy")
