import json
import unittest
from decimal import Decimal as D

from treasury_ai.exp002 import (DIRECTORY, evaluate, hedge_resources, new_hedges,
                    scenario_loss, select_candidate, weighted_cvar)
from treasury_ai.scenarios import CASHFLOWS, FORWARDS
from treasury_ai.treasury import exposure


class Exp002Tests(unittest.TestCase):
    def test_signed_exposures_and_dates(self):
        net = exposure(CASHFLOWS, FORWARDS)
        hedges = new_hedges(net, "0.5")
        self.assertEqual(len(net), 5)
        self.assertEqual(hedges["EUR", "2027-03-31"], D(-2500000))
        self.assertEqual(hedges["EUR", "2027-06-30"], D(-3000000))
        self.assertEqual(hedges["GBP", "2027-06-30"], D(1000000))
        self.assertEqual(hedges["JPY", "2027-03-31"], D(300000000))
        for ratio in ("-0.1", "1.01", "NaN"):
            with self.assertRaises(ValueError):
                new_hedges(net, ratio)

    def test_cashflow_surprise_against_explicit_settlement(self):
        key = ("EUR", "2027-03-31")
        cash = [{"currency": key[0], "date": key[1], "amount": 100}]
        forwards = [dict(cash[0], amount=-20)]
        hedges = new_hedges(exposure(cash, forwards), "1")  # sell another 80
        # Realized 50, benchmark K=2, spot S=3. USD settlement:
        # (50-20-80)*3 + (20+80)*2 = 50; benchmark 50*2 = 100.
        state = {"flow_multiplier": "0.5", "shocks": {"EUR": "0.5"}}
        self.assertEqual(scenario_loss(cash, forwards, hedges, {"EUR": "2"}, state), D(50))
        state["flow_multiplier"] = "0"
        self.assertEqual(scenario_loss(cash, forwards, hedges, {"EUR": "2"}, state), D(100))

    def test_payable_and_signed_gain(self):
        cash = [{"currency": "GBP", "date": "2027-06-30", "amount": -100}]
        state = {"flow_multiplier": "1", "shocks": {"GBP": "-0.1"}}
        self.assertEqual(scenario_loss(cash, [], {}, {"GBP": "2"}, state), D(-20))
        hedges = new_hedges(exposure(cash, []), "1")
        self.assertEqual(scenario_loss(cash, [], hedges, {"GBP": "2"}, state), 0)

    def test_fractional_weighted_cvar(self):
        # Worst atom contributes 3%, next atom contributes only 2%.
        self.assertEqual(weighted_cvar([D(100), D(20), D(-50)],
                                       [D(".03"), D(".10"), D(".87")]), D(68))
        self.assertEqual(weighted_cvar([D(-10), D(-20)], [D(".5"), D(".5")]), D(-10))
        self.assertEqual(weighted_cvar([D(1), D(9)], [D(0), D(1)]), D(9))
        for losses, probabilities, confidence in [([1], [D(".9")], D(".95")),
                                                  ([1, 2], [D(1)], D(".95")),
                                                  ([1, 2], [D("-.1"), D("1.1")], D(".95")),
                                                  ([1], [D(1)], D(1))]:
            with self.assertRaises(ValueError):
                weighted_cvar(losses, probabilities, confidence)

    def test_gross_cost_and_collateral_without_date_netting(self):
        hedges = {("EUR", "2027-03-31"): D(-100),
                  ("EUR", "2027-06-30"): D(100)}
        self.assertEqual(hedge_resources(hedges, {"EUR": "2"}, {"EUR": ".03"}, ".05"),
                         (D(400), D(6), D(20)))

    def test_frozen_cases_and_constraints(self):
        fixture = json.loads((DIRECTORY / "fixture.json").read_text())
        results = evaluate(fixture)
        self.assertTrue(results["partial_hedge_reproduced"])
        constrained, economic, control = results["cases"]
        self.assertEqual(constrained["selected_ratio"], D(".25"))
        self.assertFalse(constrained["candidates"][-1]["feasible"])
        self.assertTrue(economic["candidates"][-1]["feasible"])
        winner = select_candidate(economic["candidates"])
        self.assertEqual(winner["ratio"], D(".25"))
        for endpoint in (economic["candidates"][0], economic["candidates"][-1]):
            self.assertLess(winner["objective_usd"], endpoint["objective_usd"])
        self.assertEqual(control["selected_ratio"], D(1))
        full = control["candidates"][-1]
        self.assertEqual(full["objective_usd"], 0)
        self.assertEqual(set(full["scenario_losses_usd"].values()), {D(0)})
        self.assertTrue(all(c["hedge_cost_usd"] == 0 for c in control["candidates"]))
        fixture["cases"][0]["budget_usd"] = "281875"
        boundary = evaluate(fixture)["cases"][0]["candidates"]
        self.assertTrue(boundary[1]["feasible"])
        self.assertFalse(boundary[2]["feasible"])

    def test_infeasible_exclusion_and_deterministic_tie(self):
        candidates = [dict(ratio=D(1), feasible=False, objective_usd=D(-999)),
                      dict(ratio=D(".5"), feasible=True, objective_usd=D(20)),
                      dict(ratio=D(".25"), feasible=True, objective_usd=D(20))]
        self.assertEqual(select_candidate(candidates)["ratio"], D(".25"))
        with self.assertRaises(ValueError):
            select_candidate(candidates[:1])


if __name__ == "__main__":
    unittest.main()
