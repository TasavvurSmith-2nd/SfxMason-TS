import hashlib
import struct
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from src.sfxmason_ts.archive import stage_audio_archive
from src.sfxmason_ts.contracts import AssetProvenance, SfxListeningReview, SoundEvent
from src.sfxmason_ts.handoff import build_handoff_artifacts, build_manifest
from src.sfxmason_ts.ingestion import register_asset
from src.sfxmason_ts.library import SfxLibrary


class SfxLibraryPipelineTests(unittest.TestCase):
    def test_zip_ingestion_review_processing_and_speech_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "footsteps.wav"
            with wave.open(str(original), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(struct.pack("<h", 1200) * 24000)
            original_bytes = original.read_bytes()
            archive = root / "sfx.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
                bundle.write(original, "effects/footsteps.wav")
                bundle.writestr("notes.txt", "user notes")
            staged_root = root / "staged"
            report = stage_audio_archive(archive, staged_root)
            self.assertEqual(len(report.extracted_files), 1)
            self.assertEqual(report.ignored_non_audio, ())
            self.assertEqual(len(report.extracted_sidecars), 1)
            self.assertEqual(Path(report.extracted_sidecars[0]).read_text(encoding="utf-8"),
                             "user notes")
            staged = Path(report.extracted_files[0])
            digest = hashlib.sha256(staged.read_bytes()).hexdigest()
            provenance = AssetProvenance(
                "footsteps-01", "user_provided", "user-provided ZIP",
                "user-owned recording / permission confirmed",
                content_sha256=digest,
            )
            library = SfxLibrary()
            asset = register_asset(
                library, staged, asset_id="footsteps-01",
                name="Footsteps on dry leaves", category="footsteps",
                tags=("leaves", "walking"), provenance=provenance,
                rights_verified=True, material="leaves", environment="outdoor",
            )
            self.assertFalse(asset.listening_approved)
            approved = SfxListeningReview(
                "approved", "Listened: correct footsteps, natural, no unwanted noise.",
                True, True, False,
            )
            library.record_review(asset.asset_id, approved)
            event = SoundEvent(
                "event-01", "scene-01", "footsteps on dry leaves",
                "footsteps", 100, True, 500, material="leaves",
                environment="outdoor",
            )
            placement = library.place(event, 1000)
            self.assertFalse(placement.review_required)
            artifacts = build_handoff_artifacts(
                library, [placement], None, root / "handoff",
                processing_by_event={"event-01": {"fade_in_ms": 40, "fade_out_ms": 40}},
            )
            self.assertEqual(len(artifacts), 1)
            artifact = artifacts[0]
            self.assertEqual(artifact.source_codec_name, "pcm")
            self.assertEqual(artifact.source_container_format, "wav")
            self.assertEqual(artifact.source_sample_rate_hz, 24000)
            self.assertEqual(artifact.source_channels, 1)
            self.assertGreater(artifact.source_size_bytes, 44)
            self.assertEqual(artifact.trim_start_ms, 0)
            self.assertEqual(artifact.trim_end_ms, 500)
            self.assertEqual(artifact.fade_in_ms, 40)
            self.assertEqual(artifact.fade_out_ms, 40)
            self.assertFalse(artifact.looped)
            manifest = build_manifest(library, [placement], "request-01", 1000)
            self.assertTrue(manifest["production_ready"])
            self.assertEqual(
                manifest["placements"][0]["asset"]["listening_review"]["reviewer_note"],
                approved.reviewer_note,
            )
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 24000)
                self.assertEqual(audio.getnframes(), 12000)
            self.assertEqual(original.read_bytes(), original_bytes)


if __name__ == "__main__":
    unittest.main()
