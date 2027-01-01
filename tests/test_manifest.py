import json
import tempfile
import unittest
from pathlib import Path

from sfxmason.contracts import SoundCategory, SoundEvent, SoundPackage
from sfxmason.manifest import write_manifest


class ManifestTests(unittest.TestCase):
    def test_manifest_contains_only_approved_events(self):
        package = SoundPackage("scene-1", (
            SoundEvent("approved", "scene-1", SoundCategory.IMPACT, "Splash", 120, 300, 0.7, True),
            SoundEvent("blocked", "scene-1", SoundCategory.FOLEY, "Footstep", 500, 100, 0.4, False),
        ))
        with tempfile.TemporaryDirectory() as tmp:
            path = write_manifest(package, "scene.wav", Path(tmp) / "manifest.json")
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([item["event_id"] for item in data["events"]], ["approved"])
        self.assertEqual(data["audio"]["format"], "wav_pcm_s16le_mono")
        self.assertEqual(data["timeline_id"], "scene-ms-v1")

    def test_manifest_does_not_misrepresent_procedural_fallback_as_cleared_library_audio(self):
        package = SoundPackage("scene-1", (
            SoundEvent("impact-1", "scene-1", SoundCategory.IMPACT, "Impact", 0, 200, 0.5, True),
        ))
        with tempfile.TemporaryDirectory() as tmp:
            path = write_manifest(package, "scene.wav", Path(tmp) / "manifest.json")
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["provenance"]["source_type"], "procedural_test_fallback")
        self.assertFalse(data["provenance"]["external_asset"])
        self.assertFalse(data["provenance"]["production_quality_approved"])
        self.assertEqual(data["provenance"]["license_review"], "not_applicable_no_external_asset")

    def test_manifest_rejects_sample_rate_that_breaks_shared_handoff_contract(self):
        package = SoundPackage("scene-1")
        with tempfile.TemporaryDirectory() as tmp:
            for rate in (16000, 48000, 0, True, 24000.0):
                with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "24000"):
                    write_manifest(package, "scene.wav", Path(tmp) / "manifest.json", sample_rate=rate)

    def test_manifest_rejects_empty_audio_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "audio_path"):
                write_manifest(SoundPackage("scene-1"), "  ", Path(tmp) / "manifest.json")

    def test_manifest_rejects_invalid_path_and_package_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "manifest.json"
            package = SoundPackage("scene-1")
            for bad_path in (None, 123, object()):
                with self.subTest(audio_path=bad_path), self.assertRaisesRegex(ValueError, "audio_path"):
                    write_manifest(package, bad_path, destination)
            with self.assertRaisesRegex(ValueError, "output_path"):
                write_manifest(package, "audio.wav", None)
            with self.assertRaisesRegex(ValueError, "package"):
                write_manifest(object(), "audio.wav", destination)


if __name__ == "__main__":
    unittest.main()
