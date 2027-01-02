import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.approval import approve_procedural_sfx_draft
from src.sfxmason_ts.contracts import SfxListeningReview, SoundEvent
from src.sfxmason_ts.procedural import ProceduralSfxRenderer


class SfxApprovalTests(unittest.TestCase):
    def test_approved_review_converts_draft_to_provenanced_artifact(self):
        event = SoundEvent("step-1", "scene-1", "footsteps", "foley", 0, True,
                           duration_ms=500, variation_seed=9)
        review = SfxListeningReview("approved", "Event matched; no unwanted artifacts.",
                                    True, True, False)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralSfxRenderer().render_draft(event, Path(directory) / "step.wav")
            artifact = approve_procedural_sfx_draft(event, draft, review)
            self.assertEqual(artifact.event_id, event.event_id)
            self.assertEqual(artifact.provenance.content_sha256, draft.sha256)
            self.assertEqual(artifact.review.status, "approved")

    def test_approval_rejects_audio_changed_after_qc(self):
        event = SoundEvent("step-2", "scene-1", "footsteps", "foley", 0, True,
                           duration_ms=500, variation_seed=10)
        review = SfxListeningReview("approved", "Approved fixture.", True, True, False)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tampered.wav"
            draft = ProceduralSfxRenderer().render_draft(event, path)
            path.write_bytes(path.read_bytes() + b"tamper")
            with self.assertRaisesRegex(ValueError, "bytes changed after technical QC"):
                approve_procedural_sfx_draft(event, draft, review)

    def test_pending_review_cannot_approve_draft(self):
        event = SoundEvent("step-1", "scene-1", "footsteps", "foley", 0, True,
                           duration_ms=500, variation_seed=9)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralSfxRenderer().render_draft(event, Path(directory) / "step.wav")
            with self.assertRaisesRegex(ValueError, "must be approved"):
                approve_procedural_sfx_draft(event, draft, SfxListeningReview("pending"))


if __name__ == "__main__":
    unittest.main()
