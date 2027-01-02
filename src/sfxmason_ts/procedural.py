"""Original deterministic CPU-only procedural SFX renderer.

This renderer creates clearly-labelled draft WAVs from simple acoustic primitives.
It is not naturalistic Foley and does not claim perceptual/production approval.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import random
import struct
import wave

from .contracts import SoundEvent
from .wav_qc import WavQC, inspect_wav


@dataclass(frozen=True)
class SfxDraft:
    path: Path
    event_id: str
    duration_ms: int
    sample_rate_hz: int
    sha256: str
    qc: WavQC
    engine_id: str = "sfx-procedural-cpu-v1"
    status: str = "draft_requires_listening_review"


class ProceduralSfxRenderer:
    """Render bounded-memory mono PCM16 WAV drafts using only the Python stdlib."""

    engine_id = "sfx-procedural-cpu-v1"
    sample_rate_hz = 24000
    supported_categories = frozenset({"foley", "ambience"})

    def render_draft(self, event: SoundEvent, output_path: Path) -> SfxDraft:
        if not event.approved:
            raise ValueError("only Director-approved events may be rendered")
        if event.category not in self.supported_categories:
            raise ValueError(f"unsupported procedural SFX category: {event.category}")
        if output_path.suffix.lower() != ".wav":
            raise ValueError("procedural SFX renderer currently exports WAV only")
        duration_ms = event.duration_ms or (900 if event.category == "foley" else 4000)
        if duration_ms > 30000:
            raise ValueError("procedural draft duration is limited to 30000 ms")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        count = max(1, self.sample_rate_hz * duration_ms // 1000)
        rng = random.Random(event.variation_seed if event.variation_seed is not None
                            else int(hashlib.sha256(event.event_id.encode()).hexdigest()[:8], 16))
        description = event.description.lower()
        intensity = max(0.0, min(1.0, float(event.intensity)))
        with wave.open(str(output_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.sample_rate_hz)
            chunk = bytearray()
            for i in range(count):
                t = i / self.sample_rate_hz
                envelope = min(1.0, t * 30.0, max(0.0, (duration_ms / 1000 - t) * 18.0))
                noise = rng.uniform(-1.0, 1.0)
                if event.category == "ambience":
                    # Soft, filtered-noise-like bed with a low, non-musical tonal component.
                    cutoff_motion = 0.65 + 0.35 * math.sin(2 * math.pi * 0.17 * t)
                    value = (noise * 0.24 * cutoff_motion
                             + math.sin(2 * math.pi * 73.0 * t) * 0.08)
                    if "rain" in description or "water" in description:
                        value += noise * 0.16
                    if "wind" in description:
                        value += math.sin(2 * math.pi * (0.3 + 0.08 * math.sin(t)) * t) * 0.13
                else:
                    # Foley-like transient/noise recipe. Keyword cues only choose broad envelopes.
                    if any(word in description for word in ("step", "foot", "knock", "impact", "hit")):
                        pulse = max(0.0, 1.0 - ((t * 2.8) % 1.0) * 8.0)
                    elif any(word in description for word in ("rustle", "cloth", "leaves", "paper")):
                        pulse = 0.35 + 0.65 * abs(math.sin(2 * math.pi * 5.1 * t))
                    else:
                        pulse = max(0.0, 1.0 - t * 1.8)
                    value = noise * (0.20 + 0.55 * pulse) + math.sin(2 * math.pi * 110 * t) * 0.12 * pulse
                value *= envelope * (0.25 + 0.65 * intensity)
                sample = int(max(-0.95, min(0.95, value)) * 32767)
                chunk.extend(struct.pack("<h", sample))
                if len(chunk) >= 8192:
                    wav.writeframesraw(chunk)
                    chunk.clear()
            if chunk:
                wav.writeframesraw(chunk)
        qc = inspect_wav(output_path)
        if not qc.passed:
            raise RuntimeError("generated SFX draft failed technical WAV QC")
        return SfxDraft(output_path.resolve(), event.event_id, duration_ms,
                        self.sample_rate_hz, qc.sha256, qc)
