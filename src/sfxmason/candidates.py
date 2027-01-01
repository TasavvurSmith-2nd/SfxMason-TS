"""Optional Apache-2.0 text-to-SFX model candidates."""
from __future__ import annotations

import math
import wave
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GeneratedSFX:
    candidate: str
    output_path: Path
    sample_rate: int
    channels: int
    duration_seconds: float


class MossSoundEffectAdapter:
    """Optional adapter for OpenMOSS-Team/MOSS-SoundEffect-v2.0.

    Upstream inference is CUDA-oriented and requires its isolated Python 3.12
    environment. The model is not loaded by core CI or the procedural fallback.
    """

    candidate_id = "moss-soundeffect-v2"

    def __init__(
        self,
        model_id: str = "OpenMOSS-Team/MOSS-SoundEffect-v2.0",
        *,
        device: str = "cuda",
        num_inference_steps: int = 100,
        cfg_scale: float = 4.0,
    ) -> None:
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("model_id is required")
        if not isinstance(device, str) or not device.strip():
            raise ValueError("device is required")
        if type(num_inference_steps) is not int or num_inference_steps <= 0:
            raise ValueError("num_inference_steps must be a positive integer")
        if isinstance(cfg_scale, bool) or not isinstance(cfg_scale, (int, float)) or not math.isfinite(cfg_scale) or cfg_scale < 0:
            raise ValueError("cfg_scale must be finite and non-negative")
        self.model_id = model_id
        self.device = device
        self.num_inference_steps = num_inference_steps
        self.cfg_scale = cfg_scale
        self._pipeline = None

    @staticmethod
    def validate_request(prompt: str, seconds: float) -> None:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must not be empty")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or not 0 < seconds <= 30:
            raise ValueError("MOSS-SoundEffect duration must be finite, greater than 0 and at most 30 seconds")

    def _load(self):
        if self._pipeline is None:
            import torch
            from moss_soundeffect_v2 import MossSoundEffectPipeline
            if not self.device.startswith("cuda"):
                raise RuntimeError("MOSS-SoundEffect v2 candidate currently requires a CUDA device")
            self._pipeline = MossSoundEffectPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.bfloat16,
                device=self.device,
            )
        return self._pipeline

    def generate(
        self,
        prompt: str,
        seconds: float,
        output_path: str | Path,
    ) -> GeneratedSFX:
        self.validate_request(prompt, seconds)
        output = Path(output_path).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            if not output.is_file():
                raise ValueError(f"Audio output path is not a regular file: {output}")
            output.unlink()
        pipeline = self._load()
        audio = pipeline(
            prompt=prompt,
            seconds=float(seconds),
            num_inference_steps=self.num_inference_steps,
            cfg_scale=self.cfg_scale,
        )
        pipeline.save_audio(audio, str(output))
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError("MOSS-SoundEffect did not create a non-empty WAV output")

        try:
            import torch
            import torchaudio
        except ImportError as exc:
            raise RuntimeError("MOSS-SoundEffect output normalization requires torch and torchaudio") from exc

        waveform, sample_rate = torchaudio.load(str(output))
        if (
            not isinstance(sample_rate, int)
            or isinstance(sample_rate, bool)
            or sample_rate <= 0
            or waveform.ndim != 2
            or waveform.shape[0] <= 0
            or waveform.shape[1] <= 0
            or waveform.numel() == 0
            or not bool(torch.isfinite(waveform).all())
        ):
            raise RuntimeError("MOSS-SoundEffect returned an empty, malformed, or non-finite audio tensor")
        waveform = waveform.mean(dim=0, keepdim=True)
        if sample_rate != 24000:
            waveform = torchaudio.functional.resample(waveform, sample_rate, 24000)
            sample_rate = 24000
        waveform = torch.clamp(waveform, -1.0, 1.0)
        torchaudio.save(
            str(output),
            waveform,
            sample_rate,
            encoding="PCM_S",
            bits_per_sample=16,
        )
        with wave.open(str(output), "rb") as wav:
            channels = wav.getnchannels()
            frames = wav.getnframes()
            if channels != 1 or wav.getsampwidth() != 2 or wav.getframerate() != 24000 or frames <= 0:
                raise RuntimeError("MOSS-SoundEffect output failed 24 kHz mono PCM16 normalization")
            return GeneratedSFX(
                self.candidate_id,
                output,
                wav.getframerate(),
                channels,
                frames / wav.getframerate(),
            )
