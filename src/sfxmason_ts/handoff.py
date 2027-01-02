"""Versioned SFX selection manifest and verified PCM16 SpeechMason handoff."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import re
import wave
from typing import Iterable, Mapping

from .contracts import AssetProvenance, SfxListeningReview
from .decode import decode_to_pcm16_wav
from .library import SfxLibrary, SfxPlacement, file_sha256
from .processing import process_pcm16_wav


SCHEMA_VERSION = "1.0"
ISSUER = "SfxMason-TS"


@dataclass(frozen=True)
class SfxHandoffArtifact:
    path: Path
    event_id: str
    scene_id: str
    start_ms: int
    duration_ms: int
    engine_id: str
    provenance: AssetProvenance
    review: SfxListeningReview
    source_asset_sha256: str
    source_codec_name: str | None
    source_container_format: str | None
    source_sample_rate_hz: int | None
    source_channels: int | None
    source_size_bytes: int | None
    trim_start_ms: int
    trim_end_ms: int | None
    fade_in_ms: int
    fade_out_ms: int
    gain_db: float
    looped: bool


def _pcm16_source(source: Path, output_dir: Path, stem: str) -> Path:
    try:
        with wave.open(str(source), "rb") as audio:
            if (audio.getcomptype() == "NONE" and audio.getsampwidth() == 2
                    and audio.getnchannels() in (1, 2) and audio.getframerate() == 24000
                    and audio.getnframes() > 0):
                return source
    except (wave.Error, EOFError):
        pass
    decoded = output_dir / f".{stem}.decoded.wav"
    decode_to_pcm16_wav(source, decoded, sample_rate_hz=24000)
    return decoded


def build_handoff_artifacts(
    library: SfxLibrary,
    placements: Iterable[SfxPlacement],
    reviews: Mapping[str, SfxListeningReview] | None,
    output_dir: Path,
    *,
    processing_by_event: Mapping[str, Mapping[str, int | float]] | None = None,
) -> tuple[SfxHandoffArtifact, ...]:
    """Create event-length PCM16 derivatives; only explicitly reviewed assets hand off."""
    destination = Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    by_id = {asset.asset_id: asset for asset in library.assets}
    artifacts = []
    for placement in placements:
        settings = dict((processing_by_event or {}).get(placement.event_id, {}))
        allowed = {"trim_start_ms", "fade_in_ms", "fade_out_ms", "gain_db"}
        if set(settings) - allowed:
            raise ValueError("unsupported per-placement processing setting")
        trim_start_ms = settings.get("trim_start_ms", 0)
        fade_in_ms = settings.get("fade_in_ms", 0)
        fade_out_ms = settings.get("fade_out_ms", 0)
        gain_db = settings.get("gain_db", 0.0)
        asset = by_id.get(placement.asset_id)
        if asset is None:
            raise ValueError(f"placement references unknown asset: {placement.asset_id}")
        review = (reviews or {}).get(asset.asset_id) or asset.listening_review
        if not asset.rights_verified or not asset.listening_approved:
            raise ValueError("SFX asset must have verified rights and approved listening review")
        if not isinstance(review, SfxListeningReview) or review.status != "approved":
            raise ValueError("SFX handoff requires a complete approved human listening review")
        if (review.event_matches is not True or review.naturalness_acceptable is not True
                or review.unwanted_artifacts is not False or not review.reviewer_note.strip()):
            raise ValueError("SFX review checks are incomplete or negative")
        source = Path(asset.path).resolve(strict=True)
        source_hash = file_sha256(source)
        if asset.sha256 is not None and source_hash != asset.sha256:
            raise ValueError("SFX source hash changed after catalogue registration")
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", placement.event_id).strip("._-") or "event"
        decoded = _pcm16_source(source, destination, f"{safe}-{source_hash[:10]}")
        try:
            with wave.open(str(decoded), "rb") as audio:
                source_duration = round(audio.getnframes() * 1000 / audio.getframerate())
            if trim_start_ms + placement.duration_ms > source_duration:
                raise ValueError("SFX placement exceeds source duration; automatic looping is not permitted")
            derived_path = destination / f"{safe}-{source_hash[:10]}-handoff.wav"
            derived = process_pcm16_wav(
                decoded, derived_path, trim_start_ms=trim_start_ms,
                trim_end_ms=trim_start_ms + placement.duration_ms,
                fade_in_ms=fade_in_ms, fade_out_ms=fade_out_ms, gain_db=gain_db,
            )
            from .wav_qc import inspect_wav
            qc = inspect_wav(derived_path)
            if not qc.passed:
                derived_path.unlink(missing_ok=True)
                raise ValueError("derived handoff audio failed technical WAV QC")
        finally:
            if decoded != source:
                decoded.unlink(missing_ok=True)
        provenance = replace(asset.provenance, content_sha256=derived.output_sha256)
        artifacts.append(SfxHandoffArtifact(
            derived_path, placement.event_id, placement.scene_id, placement.start_ms,
            placement.duration_ms, "SfxMason-TS-library-v1", provenance, review, source_hash,
            asset.source_codec_name, asset.source_container_format,
            asset.source_sample_rate_hz, asset.source_channels, asset.source_size_bytes,
            trim_start_ms, trim_start_ms + placement.duration_ms,
            fade_in_ms, fade_out_ms, float(gain_db), False,
        ))
    return tuple(artifacts)


def build_manifest(library: SfxLibrary, placements: Iterable[SfxPlacement],
                   request_id: str, timeline_duration_ms: int,
                   reviews: Mapping[str, SfxListeningReview] | None = None) -> dict:
    if not request_id.strip() or timeline_duration_ms <= 0:
        raise ValueError("request_id and positive timeline duration are required")
    rows = []
    by_id = {asset.asset_id: asset for asset in library.assets}
    for placement in placements:
        if placement.asset_id not in by_id:
            raise ValueError(f"placement references unknown asset: {placement.asset_id}")
        asset = by_id[placement.asset_id]
        if placement.start_ms < 0 or placement.duration_ms <= 0 or placement.start_ms + placement.duration_ms > timeline_duration_ms:
            raise ValueError("placement falls outside the authoritative timeline")
        review = (reviews or {}).get(asset.asset_id) or asset.listening_review
        if review is not None and not isinstance(review, SfxListeningReview):
            raise ValueError("SFX review records must use SfxListeningReview")
        rows.append({
            "placement": asdict(placement),
            "asset": {
                "asset_id": asset.asset_id, "path": asset.path, "name": asset.name,
                "category": asset.category, "tags": list(asset.tags),
                "sha256": asset.sha256,
                "source_media": {
                    "codec_name": asset.source_codec_name,
                    "container_format": asset.source_container_format,
                    "sample_rate_hz": asset.source_sample_rate_hz,
                    "channels": asset.source_channels,
                    "size_bytes": asset.source_size_bytes,
                },
                "provenance": asdict(asset.provenance),
                "rights_verified": asset.rights_verified,
                "listening_approved": asset.listening_approved,
                "listening_review": asdict(review) if review is not None else {"status": "pending"},
            },
        })
    ready = all(
        row["placement"]["review_required"] is False
        and row["asset"]["rights_verified"] is True
        and row["asset"]["listening_review"]["status"] == "approved"
        for row in rows
    )
    return {"schema_version": SCHEMA_VERSION, "issued_by": ISSUER,
            "request_id": request_id, "timeline_duration_ms": timeline_duration_ms,
            "production_ready": ready,
            "review_required_asset_ids": sorted({
                row["asset"]["asset_id"] for row in rows
                if row["placement"]["review_required"]
                or row["asset"]["listening_review"]["status"] != "approved"
            }),
            "placements": rows}


def write_manifest(path: Path, manifest: dict) -> None:
    Path(path).write_text(json.dumps(manifest, ensure_ascii=False, indent=2,
                                     sort_keys=True) + "\n", encoding="utf-8")
