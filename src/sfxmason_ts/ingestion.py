"""Safe local audio ingestion for user-provided or rights-cleared SFX assets."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import wave

from .contracts import AssetProvenance, SfxListeningReview
from .library import SfxAsset, SfxLibrary, file_sha256
from .media_probe import SUPPORTED_COMPRESSED, probe_compressed_audio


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
    codec_name: str = "pcm"
    container_format: str = "wav"


def inspect_source(path: Path) -> AudioSourceInfo:
    """Inspect local PCM WAV or compressed audio without modifying the source."""
    target = Path(path).resolve(strict=True)
    if not target.is_file() or target.stat().st_size == 0:
        raise ValueError("audio source must be a non-empty regular file")
    digest = file_sha256(target)
    if target.suffix.casefold() in SUPPORTED_COMPRESSED:
        meta = probe_compressed_audio(target)
        return AudioSourceInfo(str(target), digest, int(meta["size_bytes"]),
                               int(meta["sample_rate_hz"]), int(meta["channels"]),
                               0, 0, int(meta["duration_ms"]), str(meta["codec_name"]),
                               str(meta["container_format"]))
    try:
        with wave.open(str(target), "rb") as audio:
            channels, width, rate = audio.getnchannels(), audio.getsampwidth(), audio.getframerate()
            frames, compression = audio.getnframes(), audio.getcomptype()
    except (wave.Error, EOFError) as exc:
        raise ValueError("source must be a valid PCM WAV or supported compressed audio file") from exc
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
                     provenance, True, False, material, environment, info.sha256, SfxListeningReview("pending"),
                     info.codec_name, info.container_format, info.sample_rate_hz,
                     info.channels, info.size_bytes)
    library.add(asset)
    return asset
