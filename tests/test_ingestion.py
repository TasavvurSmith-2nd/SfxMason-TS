import json
import shutil
import subprocess
import struct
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
        audio.writeframes(bytes([1, 0]) * 2400)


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

    def test_compressed_audio_decodes_to_separate_pcm16_copy(self):
        from src.sfxmason_ts.decode import decode_to_pcm16_wav
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "steps.mp3"
            output = Path(directory) / "decoded" / "steps.wav"
            source.write_bytes(b"source-bytes")
            def fake_ffmpeg(args, **kwargs):
                target = Path(args[-1])
                with wave.open(str(target), "wb") as audio:
                    audio.setnchannels(1)
                    audio.setsampwidth(2)
                    audio.setframerate(24000)
                    audio.writeframes(bytes([1, 0]) * 2400)
                return Mock(returncode=0)
            with patch("src.sfxmason_ts.decode.shutil.which", return_value="/usr/bin/ffmpeg"), patch("src.sfxmason_ts.decode.subprocess.run", side_effect=fake_ffmpeg):
                info = decode_to_pcm16_wav(source, output)
            self.assertEqual(info.duration_ms, 100)
            self.assertEqual(info.channels, 1)
            self.assertEqual(source.read_bytes(), b"source-bytes")
            self.assertTrue(output.is_file())
            with self.assertRaises(FileExistsError):
                decode_to_pcm16_wav(source, output)

    def test_non_destructive_trim_fades_gain_and_loop(self):
        from src.sfxmason_ts.processing import process_pcm16_wav
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.wav"
            output = Path(directory) / "derived.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(1000)
                audio.writeframes(struct.pack("<h", 1000) * 1000)
            original = source.read_bytes()
            info = process_pcm16_wav(source, output, trim_start_ms=100,
                                     trim_end_ms=500, fade_in_ms=50,
                                     fade_out_ms=50, gain_db=3.0,
                                     loop_duration_ms=800, block_frames=73)
            self.assertEqual(info.frames, 800)
            self.assertTrue(info.looped)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(info.source_sha256, __import__("hashlib").sha256(original).hexdigest())
            self.assertNotEqual(info.source_sha256, info.output_sha256)
            with wave.open(str(output), "rb") as audio:
                self.assertEqual(audio.getnframes(), 800)
                samples = struct.unpack("<" + "h" * 800, audio.readframes(800))
            self.assertLess(abs(samples[0]), abs(samples[100]))
            self.assertLess(abs(samples[-1]), abs(samples[700]))

    def test_rejects_clipping_and_does_not_publish_partial_file(self):
        from src.sfxmason_ts.processing import process_pcm16_wav
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "loud.wav"
            output = Path(directory) / "too-loud.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(1000)
                audio.writeframes(struct.pack("<h", 30000) * 100)
            with self.assertRaisesRegex(ValueError, "clip"):
                process_pcm16_wav(source, output, gain_db=6.0)
            self.assertFalse(output.exists())

    def test_refuses_overwrite_and_bad_trim(self):
        from src.sfxmason_ts.processing import process_pcm16_wav
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.wav"
            output = Path(directory) / "derived.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(1000)
                audio.writeframes(struct.pack("<h", 1000) * 100)
            output.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                process_pcm16_wav(source, output)
            output.unlink()
            with self.assertRaises(ValueError):
                process_pcm16_wav(source, output, trim_start_ms=90, trim_end_ms=80)

    def test_loop_wraps_multiple_times_inside_one_processing_block(self):
        from src.sfxmason_ts.processing import process_pcm16_wav
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "short.wav"
            output = Path(directory) / "looped.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(100)
                audio.writeframes(struct.pack("<h", 500) * 10)
            info = process_pcm16_wav(source, output, loop_duration_ms=500,
                                     block_frames=4096)
            self.assertEqual(info.frames, 50)
            with wave.open(str(output), "rb") as audio:
                values = struct.unpack("<" + "h" * 50, audio.readframes(50))
            self.assertEqual(values, (500,) * 50)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "local FFmpeg/FFprobe tools are not installed")
    def test_real_local_flac_probe_and_24khz_decode(self):
        import hashlib
        import subprocess
        from src.sfxmason_ts.decode import decode_to_pcm16_wav
        from src.sfxmason_ts.media_probe import probe_compressed_audio
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_wav = root / "source.wav"
            compressed = root / "source.flac"
            decoded = root / "decoded.wav"
            with wave.open(str(source_wav), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(48000)
                audio.writeframes(struct.pack("<h", 1200) * 12000)
            original_hash = hashlib.sha256(source_wav.read_bytes()).hexdigest()
            subprocess.run([shutil.which("ffmpeg"), "-nostdin", "-v", "error",
                            "-y", "-i", str(source_wav), "-c:a", "flac",
                            str(compressed)], check=True, capture_output=True, timeout=30)
            metadata = probe_compressed_audio(compressed)
            self.assertEqual(metadata["codec_name"], "flac")
            info = decode_to_pcm16_wav(compressed, decoded)
            source_info = inspect_source(compressed)
            provenance = AssetProvenance(
                "real-flac", "user_provided", "local FLAC test fixture", "test permission",
                content_sha256=source_info.sha256,
            )
            library = SfxLibrary()
            registered = register_asset(
                library, compressed, asset_id="real-flac", name="FLAC test",
                category="ambience", tags=("test",), provenance=provenance,
                rights_verified=True,
            )
            self.assertEqual(registered.source_codec_name, "flac")
            self.assertEqual(registered.source_container_format, "flac")
            self.assertEqual(registered.source_sample_rate_hz, 48000)
            self.assertEqual(registered.source_channels, 1)
            self.assertEqual(registered.source_size_bytes, compressed.stat().st_size)
            self.assertEqual(info.sample_rate_hz, 24000)
            self.assertEqual(info.channels, 1)
            self.assertEqual(info.duration_ms, 250)
            self.assertEqual(hashlib.sha256(source_wav.read_bytes()).hexdigest(), original_hash)
            with wave.open(str(decoded), "rb") as audio:
                self.assertEqual(audio.getframerate(), 24000)
                self.assertEqual(audio.getsampwidth(), 2)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "local FFmpeg/FFprobe tools are not installed")
    def test_all_supported_compressed_formats_decode_locally_when_encoders_exist(self):
        import subprocess
        from src.sfxmason_ts.decode import decode_to_pcm16_wav
        from src.sfxmason_ts.media_probe import probe_compressed_audio
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_wav = root / "source.wav"
            with wave.open(str(source_wav), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(48000)
                audio.writeframes(struct.pack("<h", 1200) * 12000)
            cases = (
                ("mp3", "libmp3lame", ("-q:a", "5")),
                ("flac", "flac", ()),
                ("ogg", "libvorbis", ("-q:a", "4")),
                ("m4a", "aac", ("-b:a", "96k")),
                ("aac", "aac", ("-b:a", "96k", "-f", "adts")),
            )
            checked = []
            for extension, codec, extra_args in cases:
                compressed = root / f"source.{extension}"
                command = [shutil.which("ffmpeg"), "-nostdin", "-v", "error",
                           "-y", "-i", str(source_wav), "-c:a", codec,
                           *extra_args, str(compressed)]
                try:
                    subprocess.run(command, check=True, capture_output=True, timeout=30)
                except subprocess.CalledProcessError:
                    continue
                metadata = probe_compressed_audio(compressed)
                decoded = root / f"decoded-{extension}.wav"
                info = decode_to_pcm16_wav(compressed, decoded)
                self.assertGreaterEqual(info.duration_ms, 200)
                self.assertLessEqual(info.duration_ms, 350)
                self.assertEqual(info.sample_rate_hz, 24000)
                self.assertEqual(info.channels, 1)
                self.assertGreater(metadata["duration_ms"], 0)
                checked.append(extension)
            self.assertIn("flac", checked)
            self.assertGreaterEqual(len(checked), 4, f"formats exercised: {checked}")
            print("Compressed formats exercised:", ", ".join(checked))


if __name__ == "__main__":
    unittest.main()
