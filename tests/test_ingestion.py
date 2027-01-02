import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch, Mock

from src.sfxmason_ts.contracts import AssetProvenance
from src.sfxmason_ts.ingestion import inspect_source, register_asset
from src.sfxmason_ts.library import SfxLibrary


def make_wav(path):
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(24000)
        audio.writeframes(b"\\x01\\x00" * 2400)


class SfxIngestionTests(unittest.TestCase):
    def test_inspects_pcm_wav_without_modifying_source(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "steps.wav"
            make_wav(path)
            before = path.read_bytes()
            info = inspect_source(path)
            self.assertEqual(info.duration_ms, 100)
            self.assertEqual(info.sample_rate_hz, 24000)
            self.assertEqual(path.read_bytes(), before)

    def test_registers_pending_human_review_asset_with_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "steps.wav"
            make_wav(path)
            provenance = AssetProvenance("steps", "user_provided", "user upload", "user permission")
            library = SfxLibrary()
            asset = register_asset(library, path, asset_id="steps", name="Footsteps",
                                   category="footsteps", tags=("walking",),
                                   provenance=provenance, rights_verified=True)
            self.assertEqual(asset.sha256, inspect_source(path).sha256)
            self.assertFalse(asset.listening_approved)
            self.assertEqual(len(library.assets), 1)

    def test_rejects_unverified_rights_and_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "steps.wav"
            make_wav(path)
            library = SfxLibrary()
            provenance = AssetProvenance("steps", "user_provided", "user upload", "permission",
                                         content_sha256="f" * 64)
            with self.assertRaises(ValueError):
                register_asset(library, path, asset_id="steps", name="Footsteps",
                               category="footsteps", tags=("walking",),
                               provenance=provenance, rights_verified=True)
            with self.assertRaises(ValueError):
                register_asset(library, path, asset_id="steps", name="Footsteps",
                               category="footsteps", tags=("walking",),
                               provenance=AssetProvenance("steps", "user_provided", "user upload", "permission"),
                               rights_verified=False)

    def test_compressed_source_metadata_is_registered_via_local_ffprobe(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "steps.mp3"
            path.write_bytes(b"compressed-fixture")
            result = Mock(returncode=0, stdout=json.dumps({"streams":[{"codec_name":"mp3","sample_rate":"44100","channels":2,"duration":"2.5"}],"format":{"format_name":"mp3","duration":"2.5"}}), stderr="")
            with patch("src.sfxmason_ts.media_probe.shutil.which", return_value="/usr/bin/ffprobe"), patch("src.sfxmason_ts.media_probe.subprocess.run", return_value=result):
                info = inspect_source(path)
            self.assertEqual(info.codec_name, "mp3")
            self.assertEqual(info.duration_ms, 2500)
            self.assertEqual(info.channels, 2)
            self.assertEqual(info.sample_width_bytes, 0)

    def test_rejects_non_wav_unknown_or_unreadable_source(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.wav"
            path.write_bytes(b"not audio")
            with self.assertRaises(ValueError):
                inspect_source(path)


if __name__ == "__main__":
    unittest.main()
