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
        item = AssetProvenance(
            "a1", "approved_external", "Free Music Archive track",
            "CC0 1.0 Universal",
            attribution="No attribution required under CC0",
            source_url="https://freemusicarchive.org/example-track",
            creator="Example Artist",
            license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            downloaded_on="2027-01-02",
            content_sha256="a" * 64,
            license_name="CC0 1.0 Universal",
            license_version="1.0",
            restrictions="No additional restrictions",
        )
        self.assertEqual(item.license_or_permission, "CC0 1.0 Universal")

    def test_invalid_asset_digest_is_rejected(self):
        with self.assertRaises(ValueError):
            AssetProvenance("a1", "original_generation", "internal generator", "original",
                            content_sha256="not-a-digest")

    def test_external_asset_requires_complete_licence_provenance(self):
        with self.assertRaisesRegex(ValueError, "complete source"):
            AssetProvenance("a1", "approved_external", "external source", "CC-BY")

    def test_external_asset_rejects_invalid_download_date(self):
        with self.assertRaisesRegex(ValueError, "ISO date"):
            AssetProvenance(
                "a2", "approved_external", "Approved external audio",
                "CC0 1.0 Universal", attribution="No attribution required",
                source_url="https://example.org/track", creator="Example Artist",
                license_url="https://creativecommons.org/publicdomain/zero/1.0/",
                downloaded_on="yesterday", license_name="CC0 1.0 Universal",
                license_version="1.0", restrictions="No additional restrictions",
            )


if __name__ == "__main__":
    unittest.main()
