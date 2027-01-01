"""Machine-readable Phase 1 SFX handoff manifest."""
from __future__ import annotations

import json
from pathlib import Path

from .contracts import SoundPackage


def write_manifest(
    package: SoundPackage,
    audio_path: str | Path,
    output_path: str | Path,
    *,
    sample_rate: int = 24000,
) -> Path:
    """Write approved events and explicitly identify the non-production fallback."""
    if isinstance(sample_rate, bool) or not isinstance(sample_rate, int) or sample_rate != 24000:
        raise ValueError("Phase 1 handoff audio must use 24000 Hz")
    audio_value = str(audio_path)
    if not audio_value.strip():
        raise ValueError("audio_path is required")
    events = [
        {
            "event_id": event.event_id,
            "scene_id": event.scene_id,
            "category": event.category.value,
            "description": event.description,
            "start_ms": event.start_ms,
            "duration_ms": event.duration_ms,
            "intensity": event.intensity,
            "source_action_id": event.source_action_id,
            "approved": True,
        }
        for event in package.approved_events()
    ]
    payload = {
        "schema_version": "1.0",
        "engine": "SfxMason-TS",
        "status": "prototype",
        "provenance": {
            "source_type": "procedural_test_fallback",
            "external_asset": False,
            "production_quality_approved": False,
            "license_review": "not_applicable_no_external_asset",
        },
        "scene_id": package.scene_id,
        "timeline_id": package.timeline_id,
        "audio": {
            "path": audio_value,
            "format": "wav_pcm_s16le_mono",
            "sample_rate": 24000,
        },
        "events": events,
    }
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
