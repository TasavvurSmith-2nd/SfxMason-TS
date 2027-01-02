import tempfile
import unittest
import wave
from pathlib import Path

from src.sfxmason_ts.wav_qc import inspect_wav


class SfxWavQCTests(unittest.TestCase):
    def test_silence_is_detected_as_not_passed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "silence.wav"
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(24000)
                wav.writeframes(b"\x00\x00" * 2400)
            report = inspect_wav(path)
            self.assertFalse(report.passed)
            self.assertEqual(report.peak_abs, 0)


if __name__ == "__main__":
    unittest.main()
