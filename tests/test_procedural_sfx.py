import tempfile
import unittest
import wave
from pathlib import Path

from src.sfxmason_ts.contracts import SoundEvent
from src.sfxmason_ts.procedural import ProceduralSfxRenderer
from src.sfxmason_ts.wav_qc import inspect_wav


class ProceduralSfxTests(unittest.TestCase):
    def test_approved_foley_generates_real_deterministic_wav(self):
        event = SoundEvent("steps-1", "scene-1", "footsteps on gravel",
                           "foley", 1000, True, duration_ms=750,
                           intensity=0.8, variation_seed=21)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "steps.wav"
            draft = ProceduralSfxRenderer().render_draft(event, path)
            qc = inspect_wav(path)
            self.assertTrue(path.is_file())
            self.assertEqual(draft.status, "draft_requires_listening_review")
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(qc.passed)
            self.assertEqual(qc.duration_ms, 750)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 18000)
                self.assertGreater(wav.getnframes(), 0)

    def test_unapproved_and_unsupported_events_are_rejected(self):
        renderer = ProceduralSfxRenderer()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "Director-approved"):
                renderer.render_draft(SoundEvent("e", "s", "rain", "ambience", 0, False),
                                      Path(directory) / "x.wav")
            with self.assertRaisesRegex(ValueError, "unsupported"):
                renderer.render_draft(SoundEvent("e", "s", "thunder", "weather", 0, True),
                                      Path(directory) / "x.wav")


if __name__ == "__main__":
    unittest.main()
