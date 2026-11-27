import unittest

from src.redact_service import CourseDelivery, decide_archive


class ArchiveDecisionTest(unittest.TestCase):
    def test_completed_delivery_is_redacted_before_archive(self) -> None:
        delivery = CourseDelivery("math-101", "learner-7", "2026-11-01", "passed", b"pdf")
        decision = decide_archive(delivery)
        self.assertTrue(decision.archive)
        self.assertEqual(decision.patterns, ("email", "phone", "name"))

    def test_missing_deadline_stays_out_of_archive(self) -> None:
        delivery = CourseDelivery("math-101", "learner-7", "", "draft", b"pdf")
        self.assertFalse(decide_archive(delivery).archive)


if __name__ == "__main__":
    unittest.main()

