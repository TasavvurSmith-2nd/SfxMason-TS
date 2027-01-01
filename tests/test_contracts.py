import unittest

from src.sfxmason_ts.contracts import SoundEvent, AssetProvenance


class SfxContractTests(unittest.TestCase):
    def test_approved_event_is_accepted(self):
        event = SoundEvent("e1", "scene1", "wooden footsteps", "foley", 1200, True,
                           duration_ms=1800, intensity=0.7)
        self.assertEqual(event.start_ms, 1200)

    def test_unapproved_event_is_rejected(self):
        with self.assertRaises(ValueError):
            SoundEvent("e1", "scene1", "footsteps", "foley", 0, False)

    def test_invalid_intensity_is_rejected(self):
        with self.assertRaises(ValueError):
            SoundEvent("e1", "scene1", "impact", "impact", 0, True, intensity=1.5)

    def test_negative_timing_is_rejected(self):
        with self.assertRaises(ValueError):
            SoundEvent("e1", "scene1", "impact", "impact", -1, True)

    def test_non_string_event_fields_are_rejected_cleanly(self):
        with self.assertRaises(ValueError):
            SoundEvent(None, "scene1", "impact", "impact", 0, True)

    def test_asset_requires_rights_evidence(self):
        with self.assertRaises(ValueError):
            AssetProvenance("a1", "approved_external", "source url", "")

    def test_external_asset_provenance_is_accepted(self):
        item = AssetProvenance("a1", "approved_external", "approved source", "CC0",
                               content_sha256="a" * 64)
        self.assertEqual(item.license_or_permission, "CC0")

    def test_invalid_asset_digest_is_rejected(self):
        with self.assertRaises(ValueError):
            AssetProvenance("a1", "original_generation", "internal generator", "original",
                            content_sha256="not-a-digest")


if __name__ == "__main__":
    unittest.main()
