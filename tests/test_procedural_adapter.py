import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import SoundEvent
from src.sfxmason_ts.engine import SfxRequest
from src.sfxmason_ts.procedural_adapter import ProceduralSfxAdapter, ProceduralSfxEngineAdapter


class ProceduralSfxAdapterTests(unittest.TestCase):
    def event(self):
        return SoundEvent(
            "footsteps-01", "scene-01", "footsteps on gravel", "foley", 500,
            True, duration_ms=650, intensity=0.75, variation_seed=17,
            material="gravel", environment="outdoor",
        )

    def test_architecture_engine_adapter_name_is_exported(self):
        self.assertIs(ProceduralSfxEngineAdapter, ProceduralSfxAdapter)

    def test_adapter_generates_a_real_unapproved_cpu_draft(self):
        with tempfile.TemporaryDirectory() as directory:
            adapter = ProceduralSfxAdapter()
            draft = adapter.generate_draft(SfxRequest(self.event()), Path(directory) / "steps.wav")
            self.assertEqual(adapter.execution_device, "cpu")
            self.assertEqual(adapter.execution_location, "local")
            self.assertEqual(adapter.capabilities.engine_id, draft.engine_id)
            self.assertEqual(draft.event_id, "footsteps-01")
            self.assertEqual(draft.sample_rate_hz, 24000)
            self.assertEqual(draft.duration_ms, 650)
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(draft.qc.passed)
            self.assertEqual(draft.status, "draft_requires_listening_review")

    def test_adapter_rejects_unavailable_export_settings(self):
        adapter = ProceduralSfxAdapter()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "fixed at 24000"):
                adapter.generate_draft(
                    SfxRequest(self.event(), sample_rate_hz=48000),
                    Path(directory) / "wrong-rate.wav",
                )
            with self.assertRaisesRegex(ValueError, "WAV only"):
                adapter.generate_draft(
                    SfxRequest(self.event(), output_format="flac"),
                    Path(directory) / "wrong-format.flac",
                )

    def test_adapter_rejects_unsupported_director_category(self):
        adapter = ProceduralSfxAdapter()
        event = SoundEvent("thunder", "scene", "thunder", "weather", 0, True)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "engine does not support SFX category"):
                adapter.generate_draft(SfxRequest(event), Path(directory) / "weather.wav")


if __name__ == "__main__":
    unittest.main()
