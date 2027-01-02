import tempfile
import unittest
import wave
from pathlib import Path

from src.sfxmason_ts.processing import process_pcm16_wav


class AudioProcessingInputTests(unittest.TestCase):
    def test_gain_must_be_finite_numeric_and_not_boolean(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(bytes([1, 0]) * 240)
            for index, gain in enumerate((True, "loud", float("nan"), float("inf"))):
                target = root / f"invalid-{index}.wav"
                with self.subTest(gain=gain), self.assertRaises(ValueError):
                    process_pcm16_wav(source, target, gain_db=gain)
                self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
