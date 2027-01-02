"""Human-review approval gate for procedural SFX drafts."""
from __future__ import annotations

import hashlib

from .contracts import AssetProvenance, SfxListeningReview, SoundEvent
from .engine import SfxArtifact
from .procedural import SfxDraft


def approve_procedural_sfx_draft(
    event: SoundEvent, draft: SfxDraft, review: SfxListeningReview
) -> SfxArtifact:
    """Convert a technical draft into a handoff artifact only after human approval."""
    if draft.event_id != event.event_id:
        raise ValueError("draft event_id does not match approved SoundEvent")
    if not draft.qc.passed or draft.sha256 != draft.qc.sha256:
        raise ValueError("SFX draft failed technical QC or hash verification")
    if not draft.path.is_file():
        raise FileNotFoundError(f"generated SFX draft is missing: {draft.path}")
    digest = hashlib.sha256()
    with draft.path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != draft.sha256.lower():
        raise ValueError("SFX draft bytes changed after technical QC")
    if review.status != "approved":
        raise ValueError("human listening review must be approved before SFX handoff")
    provenance = AssetProvenance(
        asset_id=f"sfx-{event.event_id}-{draft.sha256[:12]}",
        acquisition_route="procedural",
        source=draft.engine_id,
        license_or_permission="original procedural synthesis; no third-party sample or model assets used",
        content_sha256=draft.sha256,
    )
    return SfxArtifact(
        draft.path, event.event_id, event.scene_id, event.start_ms, event.category,
        draft.engine_id, provenance, draft.duration_ms, draft.sample_rate_hz, review,
    )
