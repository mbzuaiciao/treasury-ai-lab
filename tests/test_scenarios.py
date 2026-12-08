import unittest
from decimal import Decimal
from treasury_ai.scenarios import evaluate

class ScenarioTests(unittest.TestCase):
    def test_baseline_and_full_hedge(self):
        rows = evaluate()
        self.assertEqual(rows[0][1], Decimal("22550000"))
        self.assertEqual(rows[0][3], Decimal("2182000"))
        self.assertEqual(rows[-1][1], Decimal(0))
        self.assertEqual(rows[-1][3], Decimal(0))

    def test_half_hedge(self):
        rows = evaluate()
        self.assertEqual(rows[1][3], rows[0][3] / 2)
