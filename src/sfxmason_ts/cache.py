"""Repository-owned bounded temporary cache for generated/acquired audio assets."""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re

from .asset_lifecycle import (
    AcquiredAsset,
    AssetCachePolicy,
    validate_cached_asset,
)
from .contracts import AssetProvenance


class LocalAssetCache:
    """Register, verify and expire assets inside one repository-owned cache."""

    def __init__(self, policy: AssetCachePolicy) -> None:
        self.policy = policy
        self.root = policy.root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.metadata_root = self.root / ".asset-cache"
        self.metadata_root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    def _registered_bytes(self) -> int:
        total = 0
        seen_paths: set[Path] = set()
        for metadata in sorted(self.metadata_root.glob("*.json")):
            try:
                payload = json.loads(metadata.read_text(encoding="utf-8"))
                relative = Path(payload["relative_path"])
                target = (self.root / relative).resolve()
                target.relative_to(self.root)
                expected_size = int(payload["size_bytes"])
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
                raise ValueError("cache metadata is invalid; refusing new registration") from exc
            if target in seen_paths:
                raise ValueError("one audio file cannot be registered more than once")
            seen_paths.add(target)
            if target.is_file():
                actual_size = target.stat().st_size
                if actual_size != expected_size:
                    raise ValueError("cached asset size changed after registration")
                total += actual_size
        return total

    def register(
        self,
        asset_id: str,
        path: Path,
        provenance: AssetProvenance,
        now_epoch: int,
    ) -> AcquiredAsset:
        if not asset_id or not isinstance(now_epoch, int) or now_epoch <= 0:
            raise ValueError("asset_id and positive now_epoch are required")
        target = Path(path).resolve()
        try:
            relative = target.relative_to(self.root)
        except ValueError as exc:
            raise ValueError("asset path must remain inside this repository's cache root") from exc
        if not target.is_file():
            raise FileNotFoundError(target)
        # Expire stale entries before enforcing the aggregate repository-cache cap.
        self.cleanup_expired(now_epoch)
        size = target.stat().st_size
        if size <= 0 or size > self.policy.max_bytes:
            raise ValueError("asset is empty or exceeds the configured cache size limit")
        if target in {
            (self.root / Path(json.loads(item.read_text(encoding="utf-8"))["relative_path"])).resolve()
            for item in self.metadata_root.glob("*.json")
        }:
            raise FileExistsError("audio file is already registered in this cache")
        if self._registered_bytes() + size > self.policy.max_bytes:
            raise ValueError("total registered assets would exceed the configured cache size limit")
        digest = self._sha256(target)
        if provenance.content_sha256 and provenance.content_sha256.lower() != digest:
            raise ValueError("asset bytes do not match supplied provenance SHA-256")
        recorded = replace(provenance, content_sha256=digest)
        expires = now_epoch + self.policy.ttl_seconds
        asset = AcquiredAsset(
            asset_id=asset_id,
            path=target,
            provenance=recorded,
            size_bytes=size,
            sha256=digest,
            expires_at_epoch=expires,
            temporary=True,
        )
        validate_cached_asset(asset, self.policy, now_epoch)
        safe_id = re.sub(r"[^A-Za-z0-9._-]+", "_", asset_id).strip("._-") or "asset"
        metadata = self.metadata_root / f"{safe_id}-{digest[:12]}.json"
        if metadata.exists():
            raise FileExistsError(f"cache metadata already exists for {asset_id}")
        payload = {
            "asset_id": asset.asset_id,
            "relative_path": relative.as_posix(),
            "size_bytes": size,
            "sha256": digest,
            "expires_at_epoch": expires,
            "source": recorded.source,
            "acquisition_route": recorded.acquisition_route,
            "license_or_permission": recorded.license_or_permission,
            "attribution": recorded.attribution,
        }
        temporary = metadata.with_suffix(".tmp")
        temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        temporary.replace(metadata)
        return asset

    def verify(self, asset: AcquiredAsset, now_epoch: int) -> None:
        validate_cached_asset(asset, self.policy, now_epoch)
        if not asset.path.is_file():
            raise FileNotFoundError(asset.path)
        if asset.path.stat().st_size != asset.size_bytes:
            raise ValueError("cached asset size changed after registration")
        if self._sha256(asset.path) != asset.sha256:
            raise ValueError("cached asset SHA-256 changed after registration")

    def cleanup_expired(self, now_epoch: int) -> tuple[Path, ...]:
        if not isinstance(now_epoch, int) or now_epoch <= 0:
            raise ValueError("now_epoch must be a positive integer")
        removed: list[Path] = []
        for metadata in sorted(self.metadata_root.glob("*.json")):
            try:
                payload = json.loads(metadata.read_text(encoding="utf-8"))
                expires = int(payload["expires_at_epoch"])
                relative = Path(payload["relative_path"])
                target = (self.root / relative).resolve()
                target.relative_to(self.root)
            except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
                # Invalid metadata is discarded; no untrusted path is deleted.
                metadata.unlink(missing_ok=True)
                continue
            if expires <= now_epoch:
                if target.is_file():
                    target.unlink()
                    removed.append(target)
                metadata.unlink(missing_ok=True)
        return tuple(removed)

    def cleanup(self, asset: AcquiredAsset) -> bool:
        target = asset.path.resolve()
        try:
            relative = target.relative_to(self.root)
        except ValueError as exc:
            raise ValueError("refusing to delete an asset outside this cache root") from exc

        matched_metadata: list[Path] = []
        for metadata in self.metadata_root.glob("*.json"):
            try:
                payload = json.loads(metadata.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if (
                payload.get("asset_id") == asset.asset_id
                and payload.get("sha256") == asset.sha256
                and payload.get("relative_path") == relative.as_posix()
            ):
                matched_metadata.append(metadata)
        if not matched_metadata:
            return False

        existed = target.is_file()
        if existed:
            if target.stat().st_size != asset.size_bytes or self._sha256(target) != asset.sha256:
                raise ValueError("refusing to delete a modified cached asset")
            target.unlink()
        for metadata in matched_metadata:
            metadata.unlink(missing_ok=True)
        return existed
