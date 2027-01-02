import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import AssetProvenance, SfxListeningReview, SoundEvent
from src.sfxmason_ts.engine import SfxRequest, SfxCapabilities, SfxArtifact


class SfxBoundaryTests(unittest.TestCase):
    def test_unapproved_event_is_rejected_before_request_creation(self):
        with self.assertRaises(ValueError):
            SoundEvent("e1", "s1", "rain", "ambience", 0, False)

    def test_request_accepts_approved_event(self):
        event = SoundEvent("e1", "s1", "rain", "ambience", 0, True)
        self.assertEqual(SfxRequest(event).output_format, "wav")
        self.assertEqual(SfxRequest(event).sample_rate_hz, 24000)

    def test_capabilities_require_categories(self):
        with self.assertRaises(ValueError):
            SfxCapabilities("demo", frozenset(), True, True, True)

    def test_artifact_rejects_pending_listening_review(self):
        provenance = AssetProvenance("asset1", "original_generation", "local generator", "original", content_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "listening review"):
            SfxArtifact(Path("rain.wav"), "e1", "s1", 0, "ambience", "demo", provenance, 1000, 48000,
                        SfxListeningReview("pending"))

    def test_artifact_requires_positive_duration(self):
        provenance = AssetProvenance("asset1", "original_generation", "local generator", "original")
        review = SfxListeningReview("approved", "heard end-to-end; event matched", True, True, False)
        with self.assertRaises(ValueError):
            SfxArtifact(Path("rain.wav"), "e1", "s1", 0, "ambience", "demo", provenance, 0, 48000, review)


if __name__ == "__main__":
    unittest.main()
