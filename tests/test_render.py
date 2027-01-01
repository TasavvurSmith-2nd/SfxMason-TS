import tempfile
import unittest
import wave
from pathlib import Path

from sfxmason.contracts import SoundCategory, SoundEvent
from sfxmason.render import render_event


class RenderTests(unittest.TestCase):
    def test_approved_event_renders_pcm_wav(self):
        event = SoundEvent("splash-1", "scene-1", SoundCategory.IMPACT,
                           "Axe splash", 1000, 300, 0.8, True)
        with tempfile.TemporaryDirectory() as tmp:
            path = render_event(event, Path(tmp) / "splash.wav")
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 7200)

    def test_unapproved_event_is_blocked(self):
        event = SoundEvent("wind-1", "scene-1", SoundCategory.ENVIRONMENT,
                           "Wind", 0, 200, 0.5, False)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PermissionError):
                render_event(event, Path(tmp) / "wind.wav")


if __name__ == "__main__":
    unittest.main()
