import unittest

from src.sfxmason_ts.contracts import AssetProvenance, SoundEvent
from src.sfxmason_ts.library import SfxAsset, SfxLibrary
from src.sfxmason_ts.handoff import build_manifest


class SfxHandoffTests(unittest.TestCase):
    def test_manifest_preserves_event_scene_asset_and_rights(self):
        asset = SfxAsset("a1", "library/steps.wav", "Footsteps leaves", "footsteps",
                         ("leaves",), 3000,
                         AssetProvenance("a1", "user_provided", "user upload", "user permission"),
                         True, True, sha256="a" * 64)
        library = SfxLibrary([asset])
        event = SoundEvent("e1", "scene-2", "footsteps leaves", "footsteps", 1000, True, 2000)
        placement = library.place(event, 5000)
        manifest = build_manifest(library, [placement], "request-1", 5000)
        self.assertEqual(manifest["placements"][0]["placement"]["scene_id"], "scene-2")
        self.assertEqual(manifest["placements"][0]["asset"]["provenance"]["license_or_permission"],
                         "user permission")
        self.assertTrue(manifest["production_ready"])

    def test_manifest_rejects_out_of_timeline_placement(self):
        asset = SfxAsset("a1", "library/steps.wav", "Footsteps leaves", "footsteps",
                         ("leaves",), 3000,
                         AssetProvenance("a1", "user_provided", "user upload", "user permission"),
                         True, True)
        library = SfxLibrary([asset])
        event = SoundEvent("e1", "s1", "footsteps leaves", "footsteps", 1000, True, 2000)
        placement = library.place(event, 5000)
        with self.assertRaises(ValueError):
            build_manifest(library, [placement], "request-1", 2500)

    def test_pending_review_blocks_production_readiness(self):
        asset = SfxAsset("a1", "library/steps.wav", "Footsteps leaves", "footsteps",
                         ("leaves",), 3000,
                         AssetProvenance("a1", "user_provided", "user upload", "user permission"),
                         True, False)
        library = SfxLibrary([asset])
        event = SoundEvent("e1", "s1", "footsteps leaves", "footsteps", 1000, True, 2000)
        placement = library.place(event, 5000)
        manifest = build_manifest(library, [placement], "request-1", 5000)
        self.assertFalse(manifest["production_ready"])
        self.assertEqual(manifest["review_required_asset_ids"], ["a1"])


    def test_reviewed_event_handoff_creates_trimmed_pcm16_derivative(self):
        import hashlib
        import struct
        import tempfile
        import wave
        from pathlib import Path
        from src.sfxmason_ts.contracts import SfxListeningReview
        from src.sfxmason_ts.handoff import build_handoff_artifacts
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "footsteps.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(struct.pack("<h", 1200) * 24000)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            provenance = AssetProvenance("steps", "user_provided", "user upload", "permission")
            asset = SfxAsset("steps", str(source), "Footsteps leaves", "footsteps",
                             ("leaves",), 1000, provenance, True, True, sha256=digest)
            library = SfxLibrary([asset])
            event = SoundEvent("event-1", "scene-1", "footsteps leaves",
                               "footsteps", 100, True, 400)
            placement = library.place(event, 1000)
            review = SfxListeningReview("approved", "Listened and approved.",
                                        True, True, False)
            artifacts = build_handoff_artifacts(library, [placement],
                                                  {"steps": review}, root / "handoff")
            self.assertEqual(len(artifacts), 1)
            artifact = artifacts[0]
            self.assertEqual(artifact.duration_ms, 400)
            self.assertEqual(artifact.review.status, "approved")
            self.assertEqual(artifact.provenance.content_sha256,
                             hashlib.sha256(artifact.path.read_bytes()).hexdigest())
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getnframes(), 9600)


if __name__ == "__main__":
    unittest.main()
