"""Non-destructive bounded-memory PCM16 WAV trim/fade/gain/loop processing."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import os
from pathlib import Path
import struct
import tempfile
import wave


@dataclass(frozen=True)
class DerivedAudioInfo:
    source_path: str
    output_path: str
    source_sha256: str
    output_sha256: str
    duration_ms: int
    sample_rate_hz: int
    channels: int
    frames: int
    gain_db: float
    trim_start_ms: int
    fade_in_ms: int
    fade_out_ms: int
    looped: bool


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def process_pcm16_wav(
    source: Path,
    destination: Path,
    *,
    trim_start_ms: int = 0,
    trim_end_ms: int | None = None,
    fade_in_ms: int = 0,
    fade_out_ms: int = 0,
    gain_db: float = 0.0,
    loop_duration_ms: int | None = None,
    block_frames: int = 4096,
    max_output_bytes: int = 512 * 1024 * 1024,
) -> DerivedAudioInfo:
    """Create a new WAV derivative. Source is never edited; clipping is rejected."""
    original = Path(source).resolve(strict=True)
    target = Path(destination).resolve()
    if not original.is_file() or original == target:
        raise ValueError("source must be a file distinct from destination")
    if target.exists():
        raise FileExistsError(target)
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0
           for v in (trim_start_ms, fade_in_ms, fade_out_ms)):
        raise ValueError("trim and fade values must be non-negative integer milliseconds")
    if trim_end_ms is not None and (
        isinstance(trim_end_ms, bool) or not isinstance(trim_end_ms, int) or trim_end_ms <= trim_start_ms
    ):
        raise ValueError("trim_end_ms must be greater than trim_start_ms")
    if loop_duration_ms is not None and (
        isinstance(loop_duration_ms, bool) or not isinstance(loop_duration_ms, int) or loop_duration_ms <= 0
    ):
        raise ValueError("loop_duration_ms must be a positive integer")
    if (isinstance(gain_db, bool) or not isinstance(gain_db, (int, float))
            or not math.isfinite(gain_db) or not -60.0 <= gain_db <= 12.0):
        raise ValueError("gain_db must be a finite numeric value between -60 and +12 dB")
    if block_frames <= 0 or max_output_bytes <= 44:
        raise ValueError("processing limits must be positive")
    with wave.open(str(original), "rb") as reader:
        if reader.getcomptype() != "NONE" or reader.getsampwidth() != 2:
            raise ValueError("processing requires uncompressed PCM16 WAV")
        channels, rate, source_frames = reader.getnchannels(), reader.getframerate(), reader.getnframes()
        if channels not in (1, 2) or rate <= 0 or source_frames <= 0:
            raise ValueError("source must contain non-empty mono/stereo PCM16 audio")
        start = round(trim_start_ms * rate / 1000)
        end = source_frames if trim_end_ms is None else round(trim_end_ms * rate / 1000)
        if start >= source_frames or end > source_frames or end <= start:
            raise ValueError("trim range falls outside source audio")
        trimmed_frames = end - start
        output_frames = round(loop_duration_ms * rate / 1000) if loop_duration_ms is not None else trimmed_frames
        if output_frames <= 0:
            raise ValueError("output duration is shorter than one audio frame")
        if fade_in_ms * rate // 1000 > output_frames or fade_out_ms * rate // 1000 > output_frames:
            raise ValueError("fade duration cannot exceed output duration")
        if 44 + output_frames * channels * 2 > max_output_bytes:
            raise ValueError("derived WAV exceeds configured output-size limit")
        source_hash = _hash(original)
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=".audio-process-", suffix=".wav", dir=target.parent)
        os.close(fd)
        temp = Path(temp_name)
        gain = 10.0 ** (gain_db / 20.0)
        fade_in_frames = round(fade_in_ms * rate / 1000)
        fade_out_frames = round(fade_out_ms * rate / 1000)
        try:
            with wave.open(str(temp), "wb") as writer:
                writer.setnchannels(channels)
                writer.setsampwidth(2)
                writer.setframerate(rate)
                for out_start in range(0, output_frames, block_frames):
                    count = min(block_frames, output_frames - out_start)
                    source_start = start + (out_start % trimmed_frames if loop_duration_ms is not None else out_start)
                    values = []
                    remaining = count
                    cursor = source_start
                    while remaining:
                        segment = min(remaining, end - cursor)
                        reader.setpos(cursor)
                        raw = reader.readframes(segment)
                        decoded = struct.unpack("<" + "h" * (len(raw) // 2), raw)
                        values.extend(decoded)
                        consumed = len(decoded) // channels
                        if consumed <= 0:
                            raise ValueError("source WAV ended unexpectedly during processing")
                        remaining -= consumed
                        cursor = start
                    expected_samples = count * channels
                    if len(values) != expected_samples:
                        raise ValueError("source WAV ended unexpectedly during processing")
                    rendered = bytearray()
                    for frame_offset in range(count):
                        absolute = out_start + frame_offset
                        factor = gain
                        if fade_in_frames and absolute < fade_in_frames:
                            factor *= (absolute + 1) / fade_in_frames
                        if fade_out_frames and absolute >= output_frames - fade_out_frames:
                            factor *= (output_frames - absolute) / fade_out_frames
                        for channel in range(channels):
                            sample = round(values[frame_offset * channels + channel] * factor)
                            if sample < -32768 or sample > 32767:
                                raise ValueError("processing would clip PCM16 output; reduce gain")
                            rendered.extend(struct.pack("<h", sample))
                    writer.writeframesraw(rendered)
            os.link(temp, target)
            temp.unlink()
            return DerivedAudioInfo(
                str(original), str(target), source_hash, _hash(target),
                round(output_frames * 1000 / rate), rate, channels, output_frames,
                gain_db, trim_start_ms, fade_in_ms, fade_out_ms,
                loop_duration_ms is not None,
            )
        finally:
            if temp.exists():
                temp.unlink()
