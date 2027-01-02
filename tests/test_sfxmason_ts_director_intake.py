import unittest

from src.sfxmason_ts.director import parse_director_instruction


def packet():
    return {
        "schema_version": "1.0",
        "request_id": "job-1",
        "instruction_id": "sfx-1",
        "issued_by": "HyperAutomation-TS/Director",
        "approved": True,
        "timeline_duration_ms": 6000,
        "output": {"format": "wav", "sample_rate_hz": 48000},
        "events": [{
            "event_id": "axe-fall", "scene_id": "scene-1",
            "description": "A metal axe falls into a pond with a short splash.",
            "category": "impact", "start_ms": 1000, "duration_ms": 1200,
            "approved": True, "intensity": 0.7
        }]
    }


class DirectorSfxIntakeTests(unittest.TestCase):
    def test_accepts_approved_hats_instruction(self):
        job = parse_director_instruction(packet())
        self.assertEqual(job.requests[0].event.event_id, "axe-fall")
        self.assertEqual(job.requests[0].event.start_ms, 1000)

    def test_rejects_unapproved_job(self):
        data = packet()
        data["approved"] = False
        with self.assertRaisesRegex(ValueError, "unapproved"):
            parse_director_instruction(data)

    def test_rejects_event_outside_timeline(self):
        data = packet()
        data["events"][0]["start_ms"] = 5500
        with self.assertRaisesRegex(ValueError, "outside"):
            parse_director_instruction(data)

    def test_rejects_duplicate_event_ids(self):
        data = packet()
        data["events"].append(dict(data["events"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_director_instruction(data)


if __name__ == "__main__":
    unittest.main()
