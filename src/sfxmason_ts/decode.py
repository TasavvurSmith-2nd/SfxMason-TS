"""Safe local CPU-only decoding of compressed audio into derived PCM16 WAV copies."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

from .media_probe import SUPPORTED_COMPRESSED

SUPPORTED_AUDIO = SUPPORTED_COMPRESSED | {'.wav'}


@dataclass(frozen=True)
class DecodedAudioInfo:
    source_path: str
    output_path: str
    source_sha256: str
    output_sha256: str
    sample_rate_hz: int
    channels: int
    frames: int
    duration_ms: int
    size_bytes: int


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def decode_to_pcm16_wav(source: Path, destination: Path, *,
                        sample_rate_hz: int = 24000,
                        max_output_bytes: int = 512 * 1024 * 1024,
                        timeout_seconds: int = 180) -> DecodedAudioInfo:
    """Decode one compressed source locally; preserve the original and never overwrite output."""
    original = Path(source).resolve(strict=True)
    target = Path(destination).resolve()
    if not original.is_file() or original.suffix.casefold() not in SUPPORTED_AUDIO:
        raise ValueError("source must be a supported audio file")
    if target.exists():
        raise FileExistsError(target)
    if max_output_bytes <= 44 or timeout_seconds <= 0:
        raise ValueError("decode limits must be positive and output limit must exceed WAV header size")
    if sample_rate_hz not in (22050, 24000, 44100, 48000):
        raise ValueError("unsupported normalized sample rate")
    executable = shutil.which("ffmpeg")
    if executable is None:
        raise RuntimeError("FFmpeg is required for compressed audio decoding; install local FFmpeg tools")
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(prefix=".decode-", suffix=".wav", dir=target.parent)
    os.close(handle)
    temporary = Path(temporary_name)
    temporary.unlink()
    try:
        subprocess.run(
            [executable, "-nostdin", "-v", "error", "-i", str(original),
             "-map", "0:a:0", "-vn", "-c:a", "pcm_s16le", "-ar", str(sample_rate_hz),
             "-threads", "1", "-fs", str(max_output_bytes), "-f", "wav", "-n", str(temporary)],
            check=True, capture_output=True, timeout=timeout_seconds,
        )
        if not temporary.is_file() or temporary.stat().st_size > max_output_bytes:
            raise ValueError("decoded WAV is missing or exceeds the configured output limit")
        with wave.open(str(temporary), "rb") as audio:
            channels, width = audio.getnchannels(), audio.getsampwidth()
            rate, frames, compression = audio.getframerate(), audio.getnframes(), audio.getcomptype()
        if compression != "NONE" or width != 2 or channels not in (1, 2) or rate != sample_rate_hz or frames <= 0:
            raise ValueError("decoder output is not valid mono/stereo PCM16 WAV")
        duration_ms = round(frames * 1000 / rate)
        if duration_ms <= 0:
            raise ValueError("decoded audio has no usable duration")
        # Hard-link publication is atomic and refuses to replace an existing destination.
        os.link(temporary, target)
        temporary.unlink()
        return DecodedAudioInfo(str(original), str(target), _sha256(original), _sha256(target),
                                rate, channels, frames, duration_ms, target.stat().st_size)
    finally:
        if temporary.exists():
            temporary.unlink()
