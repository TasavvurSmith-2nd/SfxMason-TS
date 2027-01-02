import json
import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import SoundEvent
from src.sfxmason_ts.procedural import ProceduralSfxRenderer
from src.sfxmason_ts.manifest import write_sfx_manifest


class SfxManifestTests(unittest.TestCase):
    def test_manifest_preserves_event_timing_provenance_and_qc(self):
        event = SoundEvent("rain-1", "scene-1", "soft rain", "ambience", 250,
                           True, duration_ms=1000, intensity=0.4, variation_seed=7)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            draft = ProceduralSfxRenderer().render_draft(event, root / "rain.wav")
            manifest_path = write_sfx_manifest(event, draft, root / "manifest.json")
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["event"]["event_id"], "rain-1")
            self.assertEqual(payload["event"]["start_ms"], 250)
            self.assertEqual(payload["output"]["sha256"], draft.sha256)
            self.assertEqual(payload["provenance"]["content_sha256"], draft.sha256)
            self.assertTrue(payload["provenance"]["asset_id"])
            self.assertTrue(payload["technical_qc"]["passed"])
            self.assertGreater(payload["technical_qc"]["rms_dbfs"], -42.0)
            self.assertEqual(payload["provenance"]["acquisition_route"], "procedural")
            self.assertEqual(payload["listening_review"]["status"], "pending")

    def test_manifest_rejects_mismatched_event(self):
        event = SoundEvent("e1", "s1", "rain", "ambience", 0, True)
        other = SoundEvent("e2", "s1", "rain", "ambience", 0, True)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralSfxRenderer().render_draft(event, Path(directory) / "rain.wav")
            with self.assertRaisesRegex(ValueError, "event_id"):
                write_sfx_manifest(other, draft, Path(directory) / "manifest.json")


if __name__ == "__main__":
    unittest.main()
