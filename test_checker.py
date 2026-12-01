import unittest
from pathlib import Path

from checker import Verdict, check_answer


EXAMPLES = Path(__file__).resolve().parent / "examples"


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        reference = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
        expected = {
            "supported": [
                Verdict(
                    "Customers can return unopened items within 30 days of delivery.",
                    "supported",
                    "Customers can return unopened items within 30 days of delivery.",
                ),
                Verdict(
                    "Refunds go to the original payment method.",
                    "supported",
                    "Refunds go to the original payment method.",
                ),
            ],
            "unsupported": [
                Verdict(
                    "Customers can return opened items within 30 days of delivery.",
                    "unsupported",
                    None,
                ),
                Verdict("The store pays for return shipping.", "unsupported", None),
            ],
            "mixed": [
                Verdict(
                    "Refunds go to the original payment method",
                    "supported",
                    "Refunds go to the original payment method.",
                ),
                Verdict(
                    "refunds arrive within two business days.", "unsupported", None
                ),
            ],
        }
        for name, verdicts in expected.items():
            with self.subTest(case=name):
                answer = (EXAMPLES / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(check_answer(reference, answer), verdicts)

    def test_extra_promises_and_missing_conditions_are_unsupported(self):
        reference = (
            "Refunds go to the original payment method.\n"
            "Customers who cancel within 24 hours receive a refund."
        )
        answer = (
            "Refunds go to the original payment method within 24 hours.\n"
            "Customers receive a refund."
        )
        self.assertEqual(
            [verdict.status for verdict in check_answer(reference, answer)],
            ["unsupported", "unsupported"],
        )


if __name__ == "__main__":
    unittest.main()
