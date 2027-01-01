import unittest

from sfxmason.candidates import MossSoundEffectAdapter


class MossSFXCandidateTests(unittest.TestCase):
    def test_accepts_documented_duration_range(self):
        MossSoundEffectAdapter.validate_request("A deep forest wind", 10)
        MossSoundEffectAdapter.validate_request("An axe hitting wood", 0.5)
        MossSoundEffectAdapter.validate_request("Water splash", 30)

    def test_rejects_empty_or_non_text_prompt(self):
        for prompt in ("  ", None, 123):
            with self.subTest(prompt=prompt), self.assertRaisesRegex(ValueError, "prompt"):
                MossSoundEffectAdapter.validate_request(prompt, 5)

    def test_rejects_duration_outside_model_limit(self):
        for duration in (0, -1, 30.1, float("nan"), float("inf"), True, "5"):
            with self.subTest(duration=duration), self.assertRaisesRegex(ValueError, "duration"):
                MossSoundEffectAdapter.validate_request("Footsteps on gravel", duration)

    def test_rejects_invalid_generation_parameters(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            MossSoundEffectAdapter(num_inference_steps=0)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            MossSoundEffectAdapter(num_inference_steps=True)
        with self.assertRaisesRegex(ValueError, "non-negative"):
            MossSoundEffectAdapter(cfg_scale=-0.1)
        with self.assertRaisesRegex(ValueError, "finite"):
            MossSoundEffectAdapter(cfg_scale=float("nan"))
        with self.assertRaisesRegex(ValueError, "finite"):
            MossSoundEffectAdapter(cfg_scale=True)

    def test_rejects_missing_model_and_device(self):
        for kwargs in ({"model_id": " "}, {"device": " "}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                MossSoundEffectAdapter(**kwargs)


if __name__ == "__main__":
    unittest.main()
