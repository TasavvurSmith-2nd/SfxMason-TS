"""Versioned handoff manifest for SFX draft WAVs."""
from __future__ import annotations

import json
from pathlib import Path

from .contracts import SoundEvent
from .procedural import SfxDraft


def write_sfx_manifest(event: SoundEvent, draft: SfxDraft, output_path: Path) -> Path:
    if draft.event_id != event.event_id:
        raise ValueError("draft event_id does not match approved SoundEvent")
    if not draft.qc.passed or draft.sha256 != draft.qc.sha256:
        raise ValueError("SFX draft must pass technical WAV QC before manifest export")
    payload = {
        "schema_version": 1,
        "asset_type": "sfx",
        "status": draft.status,
        "event": {
            "event_id": event.event_id,
            "scene_id": event.scene_id,
            "description": event.description,
            "category": event.category,
            "start_ms": event.start_ms,
            "requested_duration_ms": event.duration_ms,
            "rendered_duration_ms": draft.duration_ms,
            "intensity": event.intensity,
            "variation_seed": event.variation_seed,
        },
        "output": {
            "file_name": draft.path.name,
            "format": "wav",
            "sample_rate_hz": draft.sample_rate_hz,
            "channels": draft.qc.channels,
            "sample_width_bytes": draft.qc.sample_width_bytes,
            "sha256": draft.sha256,
        },
        "technical_qc": {
            "passed": draft.qc.passed,
            "peak_abs": draft.qc.peak_abs,
            "rms_abs": draft.qc.rms_abs,
            "rms_dbfs": draft.qc.rms_dbfs,
            "clipped_samples": draft.qc.clipped_samples,
            "zero_samples": draft.qc.zero_samples,
            "total_samples": draft.qc.total_samples,
        },
        "listening_review": {
            "status": "pending",
            "required_checks": ["event_relevance", "naturalness", "unwanted_artifacts"],
        },
        "provenance": {
            "asset_id": f"sfx-{event.event_id}-{draft.sha256[:12]}",
            "content_sha256": draft.sha256,
            "source_repository": "SfxMason-TS",
            "acquisition_route": "procedural",
            "source": "original SfxMason-TS CPU procedural renderer",
            "license_or_permission": "original generated audio; no third-party sample or model assets used",
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    temporary.replace(output_path)
    return output_path.resolve()
