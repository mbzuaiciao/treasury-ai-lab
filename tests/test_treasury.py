import unittest
from decimal import Decimal
from treasury_ai.treasury import exposure, stress_usd, residual

class TreasuryTests(unittest.TestCase):
    def test_signed_exposure_and_maturity(self):
        cash = [{"currency":"EUR","date":"2027-03-01","amount":100},
                {"currency":"EUR","date":"2027-03-01","amount":-20},
                {"currency":"EUR","date":"2027-06-01","amount":50}]
        forwards = [{"currency":"EUR","date":"2027-03-01","amount":-60}]
        net = exposure(cash, forwards)
        self.assertEqual(net, {("EUR","2027-03-01"):Decimal(20),
                               ("EUR","2027-06-01"):Decimal(50)})
        self.assertEqual(stress_usd(net, {"EUR":"1.10"}, {"EUR":"-0.10"}), Decimal("-7.70"))

    def test_hedge_ratio(self):
        self.assertEqual(residual(-100, "0.75"), Decimal(-25))
        self.assertEqual(residual(100, 1), Decimal(0))
        with self.assertRaises(ValueError):
            residual(100, "1.1")
