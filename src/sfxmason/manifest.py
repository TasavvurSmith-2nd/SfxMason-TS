"""Machine-readable Phase 1 SFX handoff manifest."""
from __future__ import annotations
import json
from pathlib import Path
from .contracts import SoundPackage

def write_manifest(package: SoundPackage, audio_path: str | Path, output_path: str | Path, *, sample_rate: int = 24000) -> Path:
    """Write metadata for approved events only."""
    events = [
        {"event_id": e.event_id, "scene_id": e.scene_id, "category": e.category.value,
         "description": e.description, "start_ms": e.start_ms, "duration_ms": e.duration_ms,
         "intensity": e.intensity, "source_action_id": e.source_action_id, "approved": True}
        for e in package.approved_events()
    ]
    payload = {"schema_version": "1.0", "engine": "SfxMason-TS", "status": "prototype",
               "scene_id": package.scene_id, "timeline_id": package.timeline_id,
               "audio": {"path": str(audio_path), "format": "wav_pcm_s16le_mono", "sample_rate": sample_rate},
               "events": events}
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
