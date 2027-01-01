import tempfile
import unittest
import wave
from pathlib import Path

from sfxmason.contracts import SoundCategory, SoundEvent, SoundPackage
from sfxmason.render import render_event, render_package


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

    def test_rejects_sample_rate_outside_shared_handoff_contract(self):
        event = SoundEvent("rate", "scene-1", SoundCategory.IMPACT, "Impact", 0, 100, 0.5, True)
        with tempfile.TemporaryDirectory() as tmp:
            for rate in (0, 16000, 48000, True, 24000.0):
                with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "24000"):
                    render_event(event, Path(tmp) / "bad.wav", sample_rate=rate)
                    render_package(SoundPackage("scene-1", (event,)), Path(tmp) / "bad-package.wav", sample_rate=rate)

    def test_package_without_approved_events_is_rejected(self):
        unapproved = SoundEvent("pending", "scene-1", SoundCategory.FOLEY,
                                "Pending footstep", 0, 100, 0.5, False)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "at least one approved event"):
                render_package(SoundPackage("scene-1", (unapproved,)),
                               Path(tmp) / "empty.wav")
            with self.assertRaisesRegex(ValueError, "at least one approved event"):
                render_package(SoundPackage("scene-1", ()), Path(tmp) / "empty.wav")

    def test_package_places_events_on_scene_timeline(self):
        events = (
            SoundEvent("one", "scene-1", SoundCategory.FOLEY, "Footstep", 0, 100, 0.5, True),
            SoundEvent("two", "scene-1", SoundCategory.IMPACT, "Impact", 500, 100, 0.7, True),
        )
        package = SoundPackage("scene-1", events)
        with tempfile.TemporaryDirectory() as tmp:
            path = render_package(package, Path(tmp) / "scene.wav")
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getnframes(), 14400)


if __name__ == "__main__":
    unittest.main()
