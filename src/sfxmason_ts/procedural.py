"""Original deterministic CPU-only procedural SFX renderer.

The renderer creates draft acoustic textures from original DSP primitives. It does
not claim naturalistic production Foley or perceptual approval.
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
    """Render bounded-memory mono PCM16 SFX drafts using only the Python stdlib."""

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
        seed = event.variation_seed if event.variation_seed is not None else int(
            hashlib.sha256(event.event_id.encode()).hexdigest()[:8], 16
        )
        rng = random.Random(seed)
        # Include approved material and environment hints in acoustic path selection.
        description = " ".join(value.lower() for value in (event.description, event.material or "", event.environment or "") if value)
        perspective = (event.perspective or "").lower()
        intensity = max(0.0, min(1.0, float(event.intensity)))
        low_state = 0.0
        mid_state = 0.0
        drop_envelope = 0.0
        drop_frequency = 1100.0
        gust_phase = rng.random() * math.tau
        step_period = 0.43 + rng.random() * 0.12

        with wave.open(str(output_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(self.sample_rate_hz)
            chunk = bytearray()
            for i in range(count):
                t = i / self.sample_rate_hz
                noise = rng.uniform(-1.0, 1.0)
                low_state += 0.012 * (noise - low_state)
                mid_state += 0.22 * (noise - mid_state)
                high_noise = mid_state - low_state
                low_noise = low_state
                end_fade = min(1.0, max(0.0, (duration_ms / 1000 - t) * 16.0))
                start_fade = min(1.0, t * 24.0)
                edge = start_fade * end_fade

                if event.category == "ambience":
                    gust = 0.55 + 0.45 * math.sin(2 * math.pi * 0.13 * t + gust_phase)
                    value = high_noise * 0.12
                    if "rain" in description or "water" in description:
                        if rng.random() < 0.00075:
                            drop_envelope = rng.uniform(0.48, 0.95)
                            drop_frequency = rng.uniform(720.0, 3100.0)
                        # Short resonant droplets sit over a continuous rain bed;
                        # the faster decay makes individual drops perceptible.
                        drop_envelope *= 0.988
                        drop_phase = 2 * math.pi * drop_frequency * t
                        droplets = drop_envelope * (
                            math.sin(drop_phase)
                            + 0.32 * math.sin(2.0 * drop_phase)
                            + 0.12 * math.sin(3.0 * drop_phase)
                        )
                        value += high_noise * 0.88 + mid_state * 0.28 + droplets * 0.62
                        if rng.random() < 0.00007:
                            value += rng.uniform(-0.72, 0.72)
                    if "wind" in description:
                        value += low_noise * 1.9 * gust
                        value += math.sin(2 * math.pi * 43.0 * t) * 0.11 * gust
                        value += math.sin(2 * math.pi * 86.0 * t + 0.4) * 0.025 * gust
                    if not any(word in description for word in ("rain", "water", "wind")):
                        value += mid_state * 0.42 + high_noise * 0.28
                else:
                    if any(word in description for word in ("step", "foot", "walk", "run")):
                        step_index = int(t / step_period)
                        phase = (t % step_period) / step_period
                        pulse = math.exp(-phase * 22.0) if phase < 0.22 else 0.0
                        # Alternate left/right foot weight and add a short heel transient.
                        foot_weight = 1.0 if step_index % 2 == 0 else 0.84
                        heel = math.exp(-phase * 75.0) if phase < 0.12 else 0.0
                        thump = math.sin(2 * math.pi * (72.0 + 13.0 * math.sin(t * 1.7)) * t)
                        scrape_phase = max(0.0, phase - 0.12)
                        scrape = math.exp(-scrape_phase * 8.0) if 0.12 <= phase < 0.48 else 0.0
                        value = foot_weight * (
                            (thump * 0.38 + high_noise * 0.62 + noise * 0.08) * pulse
                            + low_noise * 0.12 * heel
                            + high_noise * 0.16 * scrape
                        )
                        # Surface-specific contact textures keep generic footstep
                        # prompts from collapsing into the same noise/thump pattern.
                        if "gravel" in description or "gravelly" in description:
                            crunch = math.exp(-phase * 15.0) if phase < 0.32 else 0.0
                            value += (high_noise * 0.72 + noise * 0.24) * crunch
                        elif "wood" in description or "wooden" in description or "floor" in description:
                            value += math.sin(2 * math.pi * 155.0 * t) * 0.20 * pulse
                            value += low_noise * 0.10 * heel
                        elif "grass" in description or "soil" in description or "dirt" in description:
                            value = value * 0.62 + low_noise * 0.12 * pulse
                        elif "snow" in description:
                            value += (high_noise * 0.50 + noise * 0.12) * scrape
                        elif "water" in description or "puddle" in description:
                            splash = math.exp(-phase * 13.0) if phase < 0.28 else 0.0
                            value += (high_noise * 0.85 + noise * 0.32) * splash
                    elif any(word in description for word in ("knock", "impact", "hit", "slam")):
                        decay = math.exp(-t * 10.0)
                        value = (mid_state * 0.65 + math.sin(2 * math.pi * 92.0 * t) * 0.38) * decay
                    elif any(word in description for word in ("rustle", "cloth", "leaves", "paper")):
                        motion = 0.35 + 0.65 * abs(math.sin(2 * math.pi * 4.3 * t))
                        value = (high_noise * 0.72 + mid_state * 0.16) * motion
                    else:
                        decay = math.exp(-t * 3.2)
                        value = (high_noise * 0.52 + math.sin(2 * math.pi * 118.0 * t) * 0.18) * decay

                # Fixed deterministic gain is bounded by the final limiter.
                # Approved perspective metadata changes distance/foreground balance.
                # Distant sounds are softer and darker; close sounds retain more transient detail.
                if any(word in perspective for word in ("distant", "far", "background")):
                    value = value * 0.62 + low_state * 0.10
                elif any(word in perspective for word in ("close", "near", "foreground")):
                    value *= 1.12
                value *= edge * (0.22 + 0.72 * intensity) * 2.5
                sample = int(max(-0.92, min(0.92, value)) * 32767)
                chunk.extend(struct.pack("<h", sample))
                if len(chunk) >= 8192:
                    wav.writeframesraw(chunk)
                    chunk.clear()
            if chunk:
                wav.writeframesraw(chunk)

        qc = inspect_wav(output_path)
        if not qc.passed:
            raise RuntimeError(
                f"generated SFX draft failed technical WAV/signal QC (RMS {qc.rms_dbfs:.1f} dBFS)"
            )
        return SfxDraft(output_path.resolve(), event.event_id, duration_ms,
                        self.sample_rate_hz, qc.sha256, qc)
