import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import AssetProvenance, SoundEvent
from src.sfxmason_ts.engine import SfxRequest, SfxCapabilities, SfxArtifact


class SfxBoundaryTests(unittest.TestCase):
    def test_request_rejects_unapproved_event(self):
        event = SoundEvent("e1", "s1", "rain", "ambience", 0, False)
        with self.assertRaises(ValueError):
            SfxRequest(event)

    def test_request_accepts_approved_event(self):
        event = SoundEvent("e1", "s1", "rain", "ambience", 0, True)
        self.assertEqual(SfxRequest(event).output_format, "wav")

    def test_capabilities_require_categories(self):
        with self.assertRaises(ValueError):
            SfxCapabilities("demo", frozenset(), True, True, True)

    def test_artifact_requires_positive_duration(self):
        provenance = AssetProvenance("asset1", "original_generation", "local generator", "original")
        with self.assertRaises(ValueError):
            SfxArtifact(Path("rain.wav"), "e1", "demo", provenance, 0, 48000)


if __name__ == "__main__":
    unittest.main()
