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


if __name__ == "__main__":
    unittest.main()
