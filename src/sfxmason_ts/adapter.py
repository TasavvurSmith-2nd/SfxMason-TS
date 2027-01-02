"""Request-to-draft adapter for the original CPU SFX renderer.

A draft is deliberately not a final SfxArtifact: the existing human listening
approval gate remains mandatory before any downstream handoff.
"""
from __future__ import annotations

from pathlib import Path

from .engine import SfxCapabilities, SfxRequest, validate_sfx_request
from .procedural import ProceduralSfxRenderer, SfxDraft


class ProceduralSfxEngineAdapter:
    engine_id = ProceduralSfxRenderer.engine_id
    sample_rate_hz = ProceduralSfxRenderer.sample_rate_hz

    def __init__(self, renderer: ProceduralSfxRenderer | None = None) -> None:
        self.renderer = renderer or ProceduralSfxRenderer()
        self._capabilities = SfxCapabilities(
            engine_id=self.engine_id,
            categories=self.renderer.supported_categories,
            supports_duration_control=True,
            supports_intensity_control=True,
            supports_variation_seed=True,
        )

    @property
    def capabilities(self) -> SfxCapabilities:
        return self._capabilities

    def generate_draft(self, request: SfxRequest, output_path: Path) -> SfxDraft:
        validate_sfx_request(request, self.capabilities)
        if request.output_format != "wav":
            raise ValueError("procedural SFX adapter currently exports WAV only")
        if request.sample_rate_hz != self.sample_rate_hz:
            raise ValueError(
                f"procedural SFX output is fixed at {self.sample_rate_hz} Hz; resampling is not implicit"
            )
        draft = self.renderer.render_draft(request.event, output_path)
        if draft.sample_rate_hz != request.sample_rate_hz:
            raise RuntimeError("SFX renderer output sample rate does not match request")
        if request.event.duration_ms is not None and abs(
            draft.duration_ms - request.event.duration_ms
        ) > request.event.tolerance_ms:
            raise RuntimeError("SFX renderer output exceeds approved event timing tolerance")
        return draft
