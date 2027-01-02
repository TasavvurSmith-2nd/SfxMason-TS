import tempfile
import unittest
from pathlib import Path

from src.sfxmason_ts.contracts import AssetProvenance, SfxListeningReview, SoundEvent
from src.sfxmason_ts.library import SfxAsset, SfxLibrary, file_sha256, write_catalogue


def asset(asset_id="steps-leaves", approved=True):
    return SfxAsset(asset_id, "library/steps.wav", "Footsteps on dry leaves",
                    "footsteps", ("walking", "leaves", "outdoor"), 2400,
                    AssetProvenance(asset_id, "user_provided", "user upload", "user permission"),
                    True, approved, "leaves", "outdoor", "a" * 64)


class SfxLibraryTests(unittest.TestCase):
    def test_matching_is_ranked_and_stable(self):
        library = SfxLibrary([asset("z-leaves"), asset("a-leaves")])
        event = SoundEvent("e1", "s1", "footsteps on leaves", "footsteps", 500, True,
                           duration_ms=1800, material="leaves", environment="outdoor")
        self.assertEqual([x.asset_id for x in library.find_matches(event)],
                         ["a-leaves", "z-leaves"])

    def test_unreviewed_asset_is_placed_but_flagged_for_human_review(self):
        library = SfxLibrary([asset(approved=False)])
        event = SoundEvent("e1", "s1", "footsteps leaves", "footsteps", 500, True)
        placement = library.place(event, 5000)
        self.assertEqual(placement.asset_id, "steps-leaves")
        self.assertTrue(placement.review_required)

    def test_no_match_fails_closed(self):
        library = SfxLibrary([asset()])
        event = SoundEvent("e2", "s1", "glass shattering", "impact", 0, True)
        with self.assertRaises(LookupError):
            library.place(event, 5000)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            SfxLibrary([asset(), asset()])

    def test_catalogue_export_is_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            write_catalogue(target, SfxLibrary([asset()]))
            first = target.read_bytes()
            write_catalogue(target, SfxLibrary([asset()]))
            self.assertEqual(first, target.read_bytes())

    def test_hash_helper(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample.bin"
            target.write_bytes(b"sample")
            self.assertEqual(len(file_sha256(target)), 64)

    def test_source_path_must_stay_inside_library_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "library"
            root.mkdir()
            outside = Path(directory) / "outside.wav"
            outside.write_bytes(b"source")
            item = asset()
            from src.sfxmason_ts.library import verify_asset_file
            item = SfxAsset(item.asset_id, "../outside.wav", item.name, item.category,
                            item.tags, item.duration_ms, item.provenance,
                            item.rights_verified, item.listening_approved,
                            item.material, item.environment)
            with self.assertRaises(ValueError):
                verify_asset_file(item, root)


    def test_catalogue_round_trip(self):
        from src.sfxmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            original = SfxLibrary([asset()])
            write_catalogue(target, original)
            loaded = load_catalogue(target)
            self.assertEqual(loaded.assets, original.assets)

    def test_catalogue_rejects_unknown_schema(self):
        from src.sfxmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            target.write_text('{"schema_version":"99","assets":[]}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_catalogue(target)

    def test_duplicate_content_hashes_are_reported_without_mutation(self):
        from src.sfxmason_ts.library import duplicate_asset_hashes
        library = SfxLibrary([asset("copy-a"), asset("copy-b")])
        before = tuple(item.asset_id for item in library.assets)
        duplicates = duplicate_asset_hashes(library)
        self.assertEqual(duplicates, {"a" * 64: ("copy-a", "copy-b")})
        self.assertEqual(tuple(item.asset_id for item in library.assets), before)

    def test_record_review_persists_human_evidence_and_updates_selectability(self):
        from src.sfxmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            library = SfxLibrary([asset(approved=False)])
            review = SfxListeningReview("approved", "Human listened and approved.",
                                        True, True, False)
            updated = library.record_review("steps-leaves", review)
            self.assertTrue(updated.listening_approved)
            self.assertEqual(updated.listening_review, review)
            write_catalogue(target, library)
            loaded = load_catalogue(target)
            self.assertEqual(loaded.assets[0].listening_review, review)
            self.assertTrue(loaded.assets[0].listening_approved)

    def test_rejected_review_removes_asset_from_matching(self):
        library = SfxLibrary([asset()])
        library.record_review("steps-leaves", SfxListeningReview(
            "rejected", "Unwanted noise.", False, False, True
        ))
        event = SoundEvent("e1", "s1", "footsteps leaves", "footsteps", 0, True)
        self.assertEqual(library.find_matches(event), ())
        with self.assertRaises(LookupError):
            library.place(event, 5000)

    def test_placement_varies_deterministically_and_avoids_recent_assets(self):
        library = SfxLibrary([asset("a-leaves"), asset("b-leaves"), asset("c-leaves")])
        first_event = SoundEvent("e1", "s1", "footsteps on leaves", "footsteps", 0, True,
                                 material="leaves", environment="outdoor")
        second_event = SoundEvent("e2", "s1", "footsteps on leaves", "footsteps", 800, True,
                                  material="leaves", environment="outdoor")
        first = library.place(first_event, 5000)
        second = library.place(second_event, 5000, previous_asset_ids=(first.asset_id,))
        repeated = library.place(second_event, 5000, previous_asset_ids=(first.asset_id,))
        self.assertNotEqual(first.asset_id, second.asset_id)
        self.assertEqual(second, repeated)

    def test_source_media_metadata_survives_catalogue_roundtrip(self):
        from src.sfxmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            item = SfxAsset(
                "compressed", "library/ambience.flac", "Rain ambience", "ambience",
                ("rain",), 12000,
                AssetProvenance("compressed", "user_provided", "user upload", "permission"),
                True, True, sha256="c" * 64,
                listening_review=SfxListeningReview("approved", "Listened.",
                                                    True, True, False),
                source_codec_name="flac", source_container_format="flac",
                source_sample_rate_hz=48000, source_channels=2, source_size_bytes=98765,
            )
            write_catalogue(target, SfxLibrary([item]))
            restored = load_catalogue(target).assets[0]
            self.assertEqual(restored.source_codec_name, "flac")
            self.assertEqual(restored.source_container_format, "flac")
            self.assertEqual(restored.source_sample_rate_hz, 48000)
            self.assertEqual(restored.source_channels, 2)
            self.assertEqual(restored.source_size_bytes, 98765)


if __name__ == "__main__":
    unittest.main()
