import unittest

from sfxmason.contracts import SoundCategory, SoundEvent, SoundPackage


class SoundContractTests(unittest.TestCase):
    def make_event(self, **changes):
        values = dict(
            event_id="evt-001", scene_id="scene-01",
            category=SoundCategory.FOLEY, description="Axe hits water",
            start_ms=1200, duration_ms=900, intensity=0.8, approved=True,
        )
        values.update(changes)
        return SoundEvent(**values)

    def test_valid_event_and_approval_guard(self):
        event = self.make_event()
        event.require_approval()
        pending = self.make_event(approved=False)
        with self.assertRaises(PermissionError):
            pending.require_approval()

    def test_rejects_negative_time_and_bad_intensity(self):
        for kwargs in ({"start_ms": -1}, {"intensity": 1.2}, {"start_ms": 1.5},
                       {"duration_ms": True}, {"intensity": float("nan")},
                       {"intensity": float("inf")}, {"intensity": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.make_event(**kwargs)

    def test_approval_and_provenance_fields_are_strict(self):
        for kwargs in ({"approved": 1}, {"approved": "yes"}, {"source_action_id": "  "}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.make_event(**kwargs)

    def test_package_filters_only_approved_events(self):
        approved = self.make_event()
        pending = self.make_event(event_id="evt-002", approved=False)
        package = SoundPackage("scene-01", (approved, pending))
        self.assertEqual(package.approved_events(), (approved,))

    def test_package_rejects_cross_scene_events(self):
        with self.assertRaises(ValueError):
            SoundPackage("scene-01", (self.make_event(scene_id="scene-02"),))

    def test_package_requires_nonempty_timeline_identity_and_typed_events(self):
        with self.assertRaisesRegex(ValueError, "timeline_id"):
            SoundPackage("scene-01", timeline_id="  ")
        with self.assertRaisesRegex(ValueError, "SoundEvent"):
            SoundPackage("scene-01", events=("not-an-event",))


if __name__ == "__main__":
    unittest.main()
