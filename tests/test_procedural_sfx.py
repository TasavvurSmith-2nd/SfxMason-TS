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
            self.assertTrue(path.is_file())
            self.assertEqual(draft.status, "draft_requires_listening_review")
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(draft.qc.passed)
            self.assertGreater(draft.qc.peak_abs, 1000)
            self.assertGreater(draft.qc.rms_dbfs, -42.0)
            self.assertEqual(draft.qc.duration_ms, 750)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 18000)
                self.assertGreater(wav.getnframes(), 0)

    def test_seeded_rendering_is_reproducible_and_variation_seed_changes_output(self):
        base = SoundEvent("steps", "scene", "footsteps on gravel", "foley", 0,
                          True, duration_ms=500, intensity=0.6, variation_seed=4)
        changed = SoundEvent("steps", "scene", "footsteps on gravel", "foley", 0,
                             True, duration_ms=500, intensity=0.6, variation_seed=5)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralSfxRenderer()
            first = renderer.render_draft(base, root / "first.wav")
            second = renderer.render_draft(base, root / "second.wav")
            third = renderer.render_draft(changed, root / "third.wav")
            self.assertEqual(first.sha256, second.sha256)
            self.assertNotEqual(first.sha256, third.sha256)

    def test_surface_descriptors_change_footstep_texture(self):
        gravel = SoundEvent("surface", "scene", "footsteps on gravel", "foley", 0,
                            True, duration_ms=600, intensity=0.7, variation_seed=9)
        wood = SoundEvent("surface", "scene", "footsteps on wooden floor", "foley", 0,
                          True, duration_ms=600, intensity=0.7, variation_seed=9)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralSfxRenderer()
            gravel_draft = renderer.render_draft(gravel, root / "gravel.wav")
            wood_draft = renderer.render_draft(wood, root / "wood.wav")
            self.assertNotEqual(gravel_draft.sha256, wood_draft.sha256)
            self.assertTrue(gravel_draft.qc.passed)
            self.assertTrue(wood_draft.qc.passed)


    def test_environment_metadata_changes_ambience_texture(self):
        rain = SoundEvent(
            "ambience", "scene", "continuous outdoor ambience", "ambience", 0,
            True, duration_ms=1200, intensity=0.7, variation_seed=19,
            environment="rain",
        )
        wind = SoundEvent(
            "ambience", "scene", "continuous outdoor ambience", "ambience", 0,
            True, duration_ms=1200, intensity=0.7, variation_seed=19,
            environment="wind",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralSfxRenderer()
            rain_draft = renderer.render_draft(rain, root / "rain.wav")
            wind_draft = renderer.render_draft(wind, root / "wind.wav")
            self.assertNotEqual(rain_draft.sha256, wind_draft.sha256)
            self.assertTrue(rain_draft.qc.passed)
            self.assertTrue(wind_draft.qc.passed)


    def test_perspective_metadata_changes_distance_balance(self):
        close = SoundEvent(
            "perspective", "scene", "wooden impact", "foley", 0,
            True, duration_ms=700, intensity=0.65, variation_seed=12,
            material="wood", perspective="close foreground",
        )
        distant = SoundEvent(
            "perspective", "scene", "wooden impact", "foley", 0,
            True, duration_ms=700, intensity=0.65, variation_seed=12,
            material="wood", perspective="distant background",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralSfxRenderer()
            near_draft = renderer.render_draft(close, root / "close.wav")
            far_draft = renderer.render_draft(distant, root / "distant.wav")
            self.assertNotEqual(near_draft.sha256, far_draft.sha256)
            self.assertTrue(near_draft.qc.passed)
            self.assertTrue(far_draft.qc.passed)

    def test_duration_and_format_limits_are_explicit(self):
        renderer = ProceduralSfxRenderer()
        with tempfile.TemporaryDirectory() as directory:
            long_event = SoundEvent("long", "s", "impact", "foley", 0,
                                    True, duration_ms=30001)
            with self.assertRaisesRegex(ValueError, "limited"):
                renderer.render_draft(long_event, Path(directory) / "long.wav")
            normal = SoundEvent("format", "s", "impact", "foley", 0, True)
            with self.assertRaisesRegex(ValueError, "WAV only"):
                renderer.render_draft(normal, Path(directory) / "sound.flac")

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
