import unittest

from burnout_engine import assess_burnout, reverse_score


class BurnoutEngineTests(unittest.TestCase):
    def test_low_risk(self):
        answers = {f"q{number}": 1 for number in range(1, 11)}
        answers["q8"] = 5
        answers["q9"] = 5
        answers["q10"] = 5
        result = assess_burnout(answers)
        self.assertLessEqual(result["score"], 39)
        self.assertEqual(result["risk_category"], "Low")

    def test_moderate_risk(self):
        answers = {f"q{number}": 3 for number in range(1, 11)}
        result = assess_burnout(answers)
        self.assertGreaterEqual(result["score"], 40)
        self.assertLessEqual(result["score"], 69)
        self.assertEqual(result["risk_category"], "Moderate")

    def test_high_risk(self):
        answers = {f"q{number}": 5 for number in range(1, 11)}
        answers["q8"] = 1
        answers["q9"] = 1
        answers["q10"] = 1
        result = assess_burnout(answers)
        self.assertGreaterEqual(result["score"], 70)
        self.assertEqual(result["risk_category"], "High")

    def test_reverse_scoring(self):
        self.assertEqual(reverse_score(1), 5)
        self.assertEqual(reverse_score(5), 1)
        self.assertEqual(reverse_score(3), 3)

    def test_incomplete_survey_is_rejected(self):
        with self.assertRaises(ValueError):
            assess_burnout({"q1": 3})


if __name__ == "__main__":
    unittest.main()
