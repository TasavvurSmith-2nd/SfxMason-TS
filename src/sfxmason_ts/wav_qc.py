"""Technical WAV integrity inspection for generated draft audio (stdlib only)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import struct
import wave


@dataclass(frozen=True)
class WavQC:
    sample_rate_hz: int
    channels: int
    sample_width_bytes: int
    frames: int
    duration_ms: int
    peak_abs: int
    clipped_samples: int
    zero_samples: int
    total_samples: int
    rms_abs: float
    rms_dbfs: float
    sha256: str
    passed: bool


def inspect_wav(path: Path) -> WavQC:
    """Measure PCM16 integrity and signal level; this is not perceptual approval."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    with wave.open(str(path), "rb") as audio:
        channels = audio.getnchannels()
        width = audio.getsampwidth()
        rate = audio.getframerate()
        frames = audio.getnframes()
        if width != 2 or channels not in (1, 2):
            raise ValueError("QC currently accepts mono/stereo PCM16 WAV only")
        peak = clipped = zeros = total = 0
        sum_squares = 0
        while True:
            raw = audio.readframes(4096)
            if not raw:
                break
            for (sample,) in struct.iter_unpack("<h", raw):
                magnitude = abs(sample)
                peak = max(peak, magnitude)
                clipped += int(sample in (-32768, 32767))
                zeros += int(sample == 0)
                total += 1
                sum_squares += sample * sample
    duration = round(frames * 1000 / rate) if rate else 0
    rms = math.sqrt(sum_squares / total) if total else 0.0
    rms_dbfs = 20.0 * math.log10(rms / 32768.0) if rms > 0 else float("-inf")
    passed = bool(
        frames and rate in (16000, 22050, 24000, 44100, 48000)
        and peak > 0 and clipped == 0 and total == frames * channels
        and rms_dbfs > -42.0
    )
    return WavQC(rate, channels, width, frames, duration, peak, clipped,
                 zeros, total, rms, rms_dbfs, digest.hexdigest(), passed)
