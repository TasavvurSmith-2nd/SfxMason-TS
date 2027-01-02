import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.adapter import ProceduralSfxEngineAdapter
from src.sfxmason_ts.approval import approve_procedural_sfx_draft
from src.sfxmason_ts.contracts import SfxListeningReview, SoundEvent
from src.sfxmason_ts.engine import SfxRequest


class ProceduralSfxAdapterTests(unittest.TestCase):
    def test_director_request_runs_through_adapter_to_reviewed_artifact(self):
        event = SoundEvent("rain-1", "scene-1", "rain and wind", "ambience", 0,
                           True, duration_ms=400, intensity=0.6, variation_seed=7)
        with tempfile.TemporaryDirectory() as tmp:
            adapter = ProceduralSfxEngineAdapter()
            draft = adapter.generate_draft(SfxRequest(event), Path(tmp) / "rain.wav")
            self.assertTrue(draft.path.is_file())
            self.assertEqual(draft.event_id, event.event_id)
            self.assertEqual(draft.sample_rate_hz, 24000)
            self.assertTrue(draft.qc.passed)
            review = SfxListeningReview(
                "approved", "Synthetic test approval fixture",
                event_matches=True, naturalness_acceptable=True,
                unwanted_artifacts=False,
            )
            artifact = approve_procedural_sfx_draft(event, draft, review)
            self.assertEqual(artifact.event_id, event.event_id)
            self.assertEqual(artifact.scene_id, event.scene_id)
            self.assertEqual(artifact.start_ms, event.start_ms)
            self.assertEqual(artifact.category, event.category)
            self.assertEqual(artifact.provenance.content_sha256, draft.sha256)
            self.assertEqual(adapter.capabilities.engine_id, draft.engine_id)

    def test_rejects_unsupported_sample_rate_and_format(self):
        event = SoundEvent("rain-2", "scene-1", "rain", "ambience", 0, True)
        with tempfile.TemporaryDirectory() as tmp:
            adapter = ProceduralSfxEngineAdapter()
            with self.assertRaisesRegex(ValueError, "fixed at 24000"):
                adapter.generate_draft(SfxRequest(event, sample_rate_hz=48000), Path(tmp) / "x.wav")
            with self.assertRaisesRegex(ValueError, "WAV only"):
                adapter.generate_draft(SfxRequest(event, output_format="flac"), Path(tmp) / "x.wav")


if __name__ == "__main__":
    unittest.main()
