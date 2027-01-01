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

if __name__ == "__main__":
    unittest.main()
