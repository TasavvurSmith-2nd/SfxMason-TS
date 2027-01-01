"""Deterministic prototype SFX synthesizer (16-bit PCM WAV, stdlib only).

This is a testable fallback renderer, not a claim of naturalistic Foley quality.
Replace/augment it with a validated provider or recorded-library adapter later.
"""
from __future__ import annotations

import math
import random
import wave
from pathlib import Path

from .contracts import SoundCategory, SoundEvent


def render_event(event: SoundEvent, output_path: str | Path, *, sample_rate: int = 24000) -> Path:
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
