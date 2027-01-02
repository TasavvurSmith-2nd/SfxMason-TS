"""Technical WAV integrity inspection for generated draft audio (stdlib only)."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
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
    sha256: str
    passed: bool


def inspect_wav(path: Path) -> WavQC:
    """Measure PCM16 WAV integrity in bounded blocks; never approve perceptual quality."""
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
    duration = round(frames * 1000 / rate) if rate else 0
    passed = bool(frames and rate in (16000, 22050, 24000, 44100, 48000)
                  and peak > 0 and clipped == 0 and total == frames * channels)
    return WavQC(rate, channels, width, frames, duration, peak, clipped,
                 zeros, total, digest.hexdigest(), passed)
