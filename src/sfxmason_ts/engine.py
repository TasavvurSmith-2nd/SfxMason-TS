"""Replaceable SFX generation/acquisition boundary; no renderer is bundled."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from .contracts import AssetProvenance, SoundEvent


@dataclass(frozen=True)
class SfxCapabilities:
    engine_id: str
    categories: frozenset[str]
    supports_duration_control: bool
    supports_intensity_control: bool
    supports_variation_seed: bool

    def __post_init__(self) -> None:
        if not self.engine_id.strip() or not self.categories:
            raise ValueError("engine_id and at least one supported category are required")


@dataclass(frozen=True)
class SfxRequest:
    event: SoundEvent
    output_format: str = "wav"
    sample_rate_hz: int = 48000

    def __post_init__(self) -> None:
        if not self.event.approved:
            raise ValueError("unapproved events cannot be sent to an SFX engine")
        if self.output_format not in {"wav", "flac"}:
            raise ValueError("SFX output must be wav or flac")
        if self.sample_rate_hz not in {22050, 24000, 44100, 48000}:
            raise ValueError("unsupported sample rate")


@dataclass(frozen=True)
class SfxArtifact:
    path: Path
    event_id: str
    engine_id: str
    provenance: AssetProvenance
    duration_ms: int
    sample_rate_hz: int

    def __post_init__(self) -> None:
        if self.event_id != self.provenance.asset_id and not self.event_id:
            raise ValueError("event_id is required")
        if self.duration_ms <= 0 or self.sample_rate_hz <= 0:
            raise ValueError("audio duration and sample rate must be positive")
        if not self.engine_id or not self.path.name:
            raise ValueError("engine_id and artifact path are required")


@runtime_checkable
class SfxEngine(Protocol):
    @property
    def capabilities(self) -> SfxCapabilities: ...

    def generate(self, request: SfxRequest) -> SfxArtifact: ...
