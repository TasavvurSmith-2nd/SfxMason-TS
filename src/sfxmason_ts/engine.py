"""Production SFX artifact contract; procedural drafts require human approval before handoff."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from .contracts import AssetProvenance, SfxListeningReview, SoundEvent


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
    sample_rate_hz: int = 24000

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
    scene_id: str
    start_ms: int
    category: str
    engine_id: str
    provenance: AssetProvenance
    duration_ms: int
    sample_rate_hz: int
    review: SfxListeningReview

    def __post_init__(self) -> None:
        if not self.event_id or not self.scene_id or not self.category or not self.engine_id or not self.path.name:
            raise ValueError("event, scene, category, engine and artifact path metadata are required")
        if isinstance(self.start_ms, bool) or not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("artifact start_ms must be a non-negative integer")
        if self.duration_ms <= 0 or self.sample_rate_hz <= 0:
            raise ValueError("audio duration and sample rate must be positive")
        if self.review.status != "approved":
            raise ValueError("SFX artifact cannot be accepted before listening review approval")


@runtime_checkable
class SfxEngine(Protocol):
    @property
    def capabilities(self) -> SfxCapabilities: ...

    def generate(self, request: SfxRequest) -> SfxArtifact: ...


def validate_sfx_request(request: SfxRequest, capabilities: SfxCapabilities) -> None:
    """Reject event briefs the selected generator cannot honour."""
    event = request.event
    if event.category not in capabilities.categories:
        raise ValueError(f"engine does not support SFX category: {event.category}")
    if event.duration_ms is not None and not capabilities.supports_duration_control:
        raise ValueError("engine cannot honour requested event duration")
    if event.intensity != 0.5 and not capabilities.supports_intensity_control:
        raise ValueError("engine cannot honour requested event intensity")
    if event.variation_seed is not None and not capabilities.supports_variation_seed:
        raise ValueError("engine cannot honour requested variation seed")


def validate_sfx_artifact(request: SfxRequest, artifact: SfxArtifact,
                          capabilities: SfxCapabilities) -> None:
    """Bind generated audio to its Director-approved event and provenance."""
    if artifact.engine_id != capabilities.engine_id:
        raise ValueError("artifact engine_id does not match selected engine")
    if artifact.event_id != request.event.event_id:
        raise ValueError("artifact event_id does not match approved event")
    if artifact.scene_id != request.event.scene_id or artifact.start_ms != request.event.start_ms:
        raise ValueError("artifact scene/timeline metadata does not match approved event")
    if artifact.category != request.event.category:
        raise ValueError("artifact category does not match approved event")
    if artifact.sample_rate_hz != request.sample_rate_hz:
        raise ValueError("artifact sample rate does not match request")
    if not artifact.provenance.source.strip() or not artifact.provenance.license_or_permission.strip():
        raise ValueError("artifact provenance and rights evidence are required")
    if not artifact.provenance.content_sha256:
        raise ValueError("artifact output SHA-256 is required in provenance")
    if request.event.duration_ms is not None and abs(
        artifact.duration_ms - request.event.duration_ms
    ) > request.event.tolerance_ms:
        raise ValueError("artifact duration exceeds approved event timing tolerance")
