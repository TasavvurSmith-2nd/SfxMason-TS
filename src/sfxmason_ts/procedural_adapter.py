"""Request adapter for the local CPU procedural SFX draft renderer.

The adapter deliberately returns a draft. The separate approval function
requires an explicit human listening review before creating an SfxArtifact.
"""
from __future__ import annotations

from pathlib import Path

from .contracts import SoundEvent
from .engine import SfxCapabilities, SfxRequest, validate_sfx_request
from .procedural import ProceduralSfxRenderer, SfxDraft


class ProceduralSfxAdapter:
    """Adapt Director SfxRequest contracts to the local procedural renderer."""

    engine_id = ProceduralSfxRenderer.engine_id
    execution_device = "cpu"
    execution_location = "local"

    def __init__(self, renderer: ProceduralSfxRenderer | None = None) -> None:
        self._renderer = renderer or ProceduralSfxRenderer()
        self._capabilities = SfxCapabilities(
            engine_id=self.engine_id,
            categories=ProceduralSfxRenderer.supported_categories,
            supports_duration_control=True,
            supports_intensity_control=True,
            supports_variation_seed=True,
        )

    @property
    def capabilities(self) -> SfxCapabilities:
        return self._capabilities

    def generate_draft(self, request: SfxRequest, output_path: Path) -> SfxDraft:
        """Validate a Director request and generate an unapproved local WAV draft."""
        if not isinstance(request, SfxRequest):
            raise TypeError("request must be an SfxRequest")
        validate_sfx_request(request, self.capabilities)
        if request.output_format != "wav":
            raise ValueError("local procedural SFX adapter supports WAV only")
        if request.sample_rate_hz != self._renderer.sample_rate_hz:
            raise ValueError("local procedural SFX adapter is fixed at 24000 Hz")
        draft = self._renderer.render_draft(request.event, output_path)
        if draft.event_id != request.event.event_id:
            raise RuntimeError("SFX renderer returned a draft for a different event")
        if draft.sample_rate_hz != request.sample_rate_hz:
            raise RuntimeError("SFX renderer sample rate does not match the request")
        if request.event.duration_ms is not None and abs(
            draft.duration_ms - request.event.duration_ms
        ) > request.event.tolerance_ms:
            raise RuntimeError("SFX renderer duration exceeds approved timing tolerance")
        return draft


# Explicit architecture-facing adapter name.
ProceduralSfxEngineAdapter = ProceduralSfxAdapter
