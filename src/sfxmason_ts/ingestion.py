"""Safe local WAV ingestion for user-provided or rights-cleared SFX assets."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import wave

from .contracts import AssetProvenance
from .library import SfxAsset, SfxLibrary, file_sha256


@dataclass(frozen=True)
class AudioSourceInfo:
    path: str
    sha256: str
    size_bytes: int
    sample_rate_hz: int
    channels: int
    sample_width_bytes: int
    frames: int
    duration_ms: int


def inspect_source(path: Path) -> AudioSourceInfo:
    """Inspect an uncompressed PCM WAV without modifying or copying its source."""
    target = Path(path).resolve(strict=True)
    if not target.is_file():
        raise ValueError("audio source must be a regular file")
    digest = file_sha256(target)
    try:
        with wave.open(str(target), "rb") as audio:
            channels = audio.getnchannels()
            width = audio.getsampwidth()
            rate = audio.getframerate()
            frames = audio.getnframes()
            compression = audio.getcomptype()
    except (wave.Error, EOFError) as exc:
        raise ValueError("Phase 1 ingestion currently requires a valid WAV source") from exc
    if compression != "NONE" or width not in (1, 2, 3, 4):
        raise ValueError("only uncompressed PCM WAV sources are supported")
    if channels not in (1, 2) or rate <= 0 or frames <= 0:
        raise ValueError("source must contain non-empty mono or stereo audio")
    return AudioSourceInfo(str(target), digest, target.stat().st_size, rate, channels,
                           width, frames, round(frames * 1000 / rate))


def register_asset(library: SfxLibrary, path: Path, *, asset_id: str, name: str,
                   category: str, tags: tuple[str, ...], provenance: AssetProvenance,
                   rights_verified: bool, material: str | None = None,
                   environment: str | None = None) -> SfxAsset:
    info = inspect_source(path)
    if provenance.content_sha256 and provenance.content_sha256.lower() != info.sha256:
        raise ValueError("source hash does not match supplied provenance")
    if not rights_verified:
        raise ValueError("rights must be verified before catalogue admission")
    asset = SfxAsset(asset_id, info.path, name, category, tags, info.duration_ms,
                     provenance, True, False, material, environment, info.sha256)
    library.add(asset)
    return asset
