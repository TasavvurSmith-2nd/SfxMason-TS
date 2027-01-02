"""Curated SFX catalogue and deterministic Director-event matching."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import re
from typing import Iterable

from .contracts import AssetProvenance, SfxListeningReview, SoundEvent


@dataclass(frozen=True)
class SfxAsset:
    asset_id: str
    path: str
    name: str
    category: str
    tags: tuple[str, ...]
    duration_ms: int
    provenance: AssetProvenance
    rights_verified: bool
    listening_approved: bool = False
    material: str | None = None
    environment: str | None = None
    sha256: str | None = None
    listening_review: SfxListeningReview | None = None
    source_codec_name: str | None = None
    source_container_format: str | None = None
    source_sample_rate_hz: int | None = None
    source_channels: int | None = None
    source_size_bytes: int | None = None

    def __post_init__(self) -> None:
        for field in ("asset_id", "path", "name", "category"):
            if not isinstance(getattr(self, field), str) or not getattr(self, field).strip():
                raise ValueError(f"{field} is required")
        if self.duration_ms <= 0:
            raise ValueError("duration_ms must be positive")
        if not isinstance(self.tags, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.tags):
            raise ValueError("tags must be a tuple of non-empty strings")
        if self.provenance.asset_id != self.asset_id:
            raise ValueError("asset and provenance IDs must match")
        if self.rights_verified is not True:
            raise ValueError("unverified rights cannot enter the selectable catalogue")
        if self.sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("sha256 must be a lowercase hexadecimal digest")
        for name in ("source_codec_name", "source_container_format"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be omitted or contain non-empty text")
        for name in ("source_sample_rate_hz", "source_channels", "source_size_bytes"):
            value = getattr(self, name)
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value <= 0):
                raise ValueError(f"{name} must be a positive integer")
        if self.source_channels is not None and self.source_channels not in (1, 2):
            raise ValueError("source_channels must be mono or stereo")
        if self.listening_review is not None:
            if not isinstance(self.listening_review, SfxListeningReview):
                raise ValueError("listening_review must be an SfxListeningReview")
            if (self.listening_review.status == "approved") != self.listening_approved:
                raise ValueError("listening_approved must match the detailed review status")


@dataclass(frozen=True)
class SfxPlacement:
    event_id: str
    scene_id: str
    asset_id: str
    start_ms: int
    duration_ms: int
    source_sha256: str | None
    review_required: bool


class SfxLibrary:
    """In-memory catalogue; persistence/export is handled by the manifest layer."""

    def __init__(self, assets: Iterable[SfxAsset] = ()) -> None:
        self._assets: dict[str, SfxAsset] = {}
        for asset in assets:
            self.add(asset)

    @property
    def assets(self) -> tuple[SfxAsset, ...]:
        return tuple(self._assets[key] for key in sorted(self._assets))

    def add(self, asset: SfxAsset) -> None:
        if asset.asset_id in self._assets:
            raise ValueError(f"duplicate asset_id: {asset.asset_id}")
        self._assets[asset.asset_id] = asset

    def record_review(self, asset_id: str, review: SfxListeningReview) -> SfxAsset:
        """Persist a human review and synchronize the selection/readiness flag."""
        if asset_id not in self._assets:
            raise KeyError(f"unknown SFX asset: {asset_id}")
        if not isinstance(review, SfxListeningReview):
            raise TypeError("review must be an SfxListeningReview")
        updated = replace(
            self._assets[asset_id],
            listening_approved=(review.status == "approved"),
            listening_review=review,
        )
        self._assets[asset_id] = updated
        return updated

    def find_matches(self, event: SoundEvent) -> tuple[SfxAsset, ...]:
        """Return eligible assets ranked by explicit semantic overlap, stably."""
        event_terms = _terms(event.description, event.category, event.material, event.environment)
        ranked: list[tuple[int, str, SfxAsset]] = []
        for asset in self._assets.values():
            if (not asset.rights_verified
                    or (asset.listening_review is not None and asset.listening_review.status == "rejected")):
                continue
            score = _sfx_match_score(event, asset)
            if score:
                ranked.append((-score, asset.asset_id, asset))
        return tuple(item[2] for item in sorted(ranked))

    def place(self, event: SoundEvent, timeline_duration_ms: int, *, asset_id: str | None = None,
              previous_asset_ids: Sequence[str] = ()) -> SfxPlacement:
        if timeline_duration_ms <= 0 or event.start_ms >= timeline_duration_ms:
            raise ValueError("event must start inside a positive timeline")
        matches = self.find_matches(event)
        if asset_id is not None:
            matches = tuple(item for item in matches if item.asset_id == asset_id)
        if not matches:
            raise LookupError(f"no eligible library asset matches event {event.event_id}")
        if asset_id is not None:
            asset = matches[0]
        else:
            previous = set(previous_asset_ids)
            fresh = tuple(item for item in matches if item.asset_id not in previous)
            if fresh:
                matches = fresh
            best_score = _sfx_match_score(event, matches[0])
            top = tuple(item for item in matches if _sfx_match_score(event, item) == best_score)
            seed = f"{event.scene_id}:{event.event_id}:{event.start_ms}".encode("utf-8")
            index = int.from_bytes(hashlib.sha256(seed).digest()[:8], "big") % len(top)
            asset = top[index]
        duration = event.duration_ms or asset.duration_ms
        if duration > asset.duration_ms:
            duration = asset.duration_ms
        if event.start_ms + duration > timeline_duration_ms:
            duration = timeline_duration_ms - event.start_ms
        if duration <= 0:
            raise ValueError("resolved placement has no timeline duration")
        return SfxPlacement(event.event_id, event.scene_id, asset.asset_id,
                            event.start_ms, duration, asset.sha256,
                            not asset.listening_approved)


def _sfx_match_score(event: SoundEvent, asset: SfxAsset) -> int:
    event_terms = _terms(event.description, event.category, event.material, event.environment)
    asset_terms = _terms(asset.name, asset.category, *asset.tags, asset.material, asset.environment)
    overlap = len(event_terms & asset_terms)
    category_match = int(_norm(event.category) == _norm(asset.category))
    material_match = int(bool(event.material and asset.material and _norm(event.material) == _norm(asset.material)))
    environment_match = int(bool(event.environment and asset.environment and _norm(event.environment) == _norm(asset.environment)))
    return category_match * 5 + material_match * 3 + environment_match * 2 + overlap


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()



def duplicate_asset_hashes(library) -> dict[str, tuple[str, ...]]:
    """Report byte-identical registered assets without deleting or merging them."""
    grouped: dict[str, list[str]] = {}
    for asset in library.assets:
        if asset.sha256:
            grouped.setdefault(asset.sha256, []).append(asset.asset_id)
    return {
        digest: tuple(sorted(asset_ids))
        for digest, asset_ids in sorted(grouped.items())
        if len(asset_ids) > 1
    }

def write_catalogue(path: Path, library: SfxLibrary) -> None:
    """Write a deterministic JSON index; source audio is never copied or modified."""
    rows = []
    for asset in library.assets:
        row = asdict(asset)
        rows.append(row)
    Path(path).write_text(json.dumps({"schema_version": "1.0", "assets": rows},
                                     ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")


def _norm(value: str) -> str:
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def _terms(*values: str | None) -> set[str]:
    result: set[str] = set()
    for value in values:
        if value:
            result.update(re.findall(r"[a-z0-9]+", value.casefold()))
    return result


def verify_asset_file(asset, library_root: Path) -> str:
    """Verify a catalogue path stays in the library root and matches its recorded hash."""
    root = Path(library_root).resolve()
    target = (root / asset.path).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise ValueError("asset path escapes the configured library root") from exc
    if not target.is_file():
        raise FileNotFoundError(target)
    digest = file_sha256(target)
    if asset.sha256 is not None and digest != asset.sha256:
        raise ValueError("source asset hash changed after catalogue registration")
    return digest


def load_catalogue(path: Path) -> SfxLibrary:
    """Load a validated version-1 JSON catalogue without touching source audio."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != "1.0":
        raise ValueError("unsupported or malformed SFX catalogue schema")
    rows = payload.get("assets")
    if not isinstance(rows, list):
        raise ValueError("catalogue assets must be a list")
    library = SfxLibrary()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("provenance"), dict):
            raise ValueError("malformed SFX catalogue asset")
        data = dict(row)
        data["tags"] = tuple(data.get("tags", ()))
        data["provenance"] = AssetProvenance(**data["provenance"])
        if isinstance(data.get("listening_review"), dict):
            data["listening_review"] = SfxListeningReview(**data["listening_review"])
        library.add(SfxAsset(**data))
    return library
