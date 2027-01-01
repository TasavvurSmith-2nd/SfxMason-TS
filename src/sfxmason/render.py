"""Deterministic prototype SFX synthesizer (24 kHz, 16-bit PCM WAV, stdlib only).

This is a testable fallback renderer, not a claim of naturalistic Foley quality.
Replace/augment it with a validated provider or recorded-library adapter later.
"""
from __future__ import annotations

import math
import random
import wave
from pathlib import Path
import tempfile

from .contracts import SoundCategory, SoundEvent, SoundPackage

HANDOFF_SAMPLE_RATE = 24000


def _validate_sample_rate(sample_rate: int) -> None:
    if type(sample_rate) is not int or sample_rate != HANDOFF_SAMPLE_RATE:
        raise ValueError("Phase 1 SFX output must use 24000 Hz")


def render_event(event: SoundEvent, output_path: str | Path, *, sample_rate: int = HANDOFF_SAMPLE_RATE) -> Path:
    _validate_sample_rate(sample_rate)
    event.require_approval()
    duration_ms = event.duration_ms or 700
    count = max(1, int(sample_rate * duration_ms / 1000))
    rng = random.Random(event.event_id)
    category = event.category
    samples: list[int] = []
    for i in range(count):
        t = i / sample_rate
        progress = i / count
        decay = math.exp(-progress * (5.0 if category in {SoundCategory.IMPACT, SoundCategory.FOLEY} else 2.4))
        noise = rng.uniform(-1.0, 1.0)
        if category == SoundCategory.ENVIRONMENT:
            value = (0.65 * noise + 0.35 * math.sin(2 * math.pi * 180 * t)) * 0.22
        elif category == SoundCategory.IMPACT:
            value = (0.72 * noise + 0.28 * math.sin(2 * math.pi * (95 - 55 * progress) * t)) * decay
        elif category == SoundCategory.CINEMATIC:
            value = (0.42 * noise + 0.58 * math.sin(2 * math.pi * (48 + 28 * progress) * t)) * decay
        else:
            value = (0.48 * noise + 0.52 * math.sin(2 * math.pi * (260 - 170 * progress) * t)) * decay
        fade_in = min(1.0, i / max(1, int(sample_rate * 0.008)))
        envelope = fade_in * min(1.0, (count - i) / max(1, int(sample_rate * 0.025)))
        value *= envelope * event.intensity * 0.72
        samples.append(max(-32768, min(32767, int(value * 32767))))
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(int(v).to_bytes(2, "little", signed=True) for v in samples))
    return path


def render_package(package: SoundPackage, output_path: str | Path, *, sample_rate: int = HANDOFF_SAMPLE_RATE) -> Path:
    """Render approved package events onto one shared scene timeline."""
    _validate_sample_rate(sample_rate)
    if not package.approved_events():
        raise ValueError("SFX package must contain at least one approved event to render")
    rendered: list[tuple[int, list[int]]] = []
    end = 0
    with tempfile.TemporaryDirectory() as tmp:
        for index, event in enumerate(package.events):
            if not event.approved:
                continue
            path = render_event(event, Path(tmp) / (str(index) + ".wav"), sample_rate=sample_rate)
            with wave.open(str(path), "rb") as wav:
                data = wav.readframes(wav.getnframes())
                samples = [int.from_bytes(data[i:i+2], "little", signed=True) for i in range(0, len(data), 2)]
            start = event.start_ms * sample_rate // 1000
            rendered.append((start, samples))
            end = max(end, start + len(samples))
    mix = [0.0] * end
    for start, samples in rendered:
        for i, sample in enumerate(samples):
            mix[start + i] += sample
    peak = max((abs(x) for x in mix), default=0.0)
    scale = min(1.0, 0.95 * 32767 / peak) if peak else 1.0
    pcm = [max(-32768, min(32767, int(x * scale))) for x in mix]
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(x.to_bytes(2, "little", signed=True) for x in pcm))
    return path
