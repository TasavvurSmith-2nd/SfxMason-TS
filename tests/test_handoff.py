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



if __name__ == "__main__":
    unittest.main()
