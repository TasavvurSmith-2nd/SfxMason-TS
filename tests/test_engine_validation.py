import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import AssetProvenance, SfxListeningReview, SoundEvent
from src.sfxmason_ts.engine import (
    SfxRequest, SfxCapabilities, SfxArtifact,
    validate_sfx_request, validate_sfx_artifact,
)


class SfxEngineValidationTests(unittest.TestCase):
    def setUp(self):
        self.capabilities = SfxCapabilities("sfx-demo", frozenset({"foley", "ambience"}),
                                            True, True, True)
        self.event = SoundEvent("event-1", "scene-1", "footsteps on gravel",
                                "foley", 1000, True, duration_ms=1500,
                                intensity=0.8, variation_seed=17)
        self.request = SfxRequest(self.event)
        self.provenance = AssetProvenance("asset-1", "original_generation",
                                           "local original generator", "original generation", content_sha256="0" * 64)
        self.review = SfxListeningReview("approved", "listened; event matched; clean", True, True, False)

    def test_request_rejects_unsupported_category(self):
        event = SoundEvent("e2", "s1", "thunder", "weather", 0, True)
        with self.assertRaisesRegex(ValueError, "category"):
            validate_sfx_request(SfxRequest(event), self.capabilities)

    def test_request_rejects_unavailable_intensity_control(self):
        caps = SfxCapabilities("sfx-demo", frozenset({"foley"}), True, False, True)
        with self.assertRaisesRegex(ValueError, "intensity"):
            validate_sfx_request(self.request, caps)

    def test_artifact_must_reference_same_event(self):
        artifact = SfxArtifact(Path("footsteps.wav"), "other-event", "scene-1", 1000, "foley", "sfx-demo",
                               self.provenance, 1500, 24000, self.review)
        with self.assertRaisesRegex(ValueError, "event_id"):
            validate_sfx_artifact(self.request, artifact, self.capabilities)

    def test_artifact_must_match_timing_tolerance(self):
        artifact = SfxArtifact(Path("footsteps.wav"), "event-1", "scene-1", 1000, "foley", "sfx-demo",
                               self.provenance, 1900, 24000, self.review)
        with self.assertRaisesRegex(ValueError, "tolerance"):
            validate_sfx_artifact(self.request, artifact, self.capabilities)

    def test_artifact_must_match_scene_timeline_and_category(self):
        wrong_start = SfxArtifact(
            Path("footsteps.wav"), "event-1", "scene-1", 1200, "foley",
            "sfx-demo", self.provenance, 1500, 24000, self.review,
        )
        with self.assertRaisesRegex(ValueError, "scene/timeline"):
            validate_sfx_artifact(self.request, wrong_start, self.capabilities)
        wrong_category = SfxArtifact(
            Path("footsteps.wav"), "event-1", "scene-1", 1000, "ambience",
            "sfx-demo", self.provenance, 1500, 24000, self.review,
        )
        with self.assertRaisesRegex(ValueError, "category"):
            validate_sfx_artifact(self.request, wrong_category, self.capabilities)

    def test_valid_artifact_passes(self):
        artifact = SfxArtifact(Path("footsteps.wav"), "event-1", "scene-1", 1000, "foley", "sfx-demo",
                               self.provenance, 1550, 24000, self.review)
        validate_sfx_artifact(self.request, artifact, self.capabilities)


if __name__ == "__main__":
    unittest.main()
