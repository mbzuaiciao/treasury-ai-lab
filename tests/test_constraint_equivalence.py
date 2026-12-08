import copy
import unittest

from treasury_ai import audit_constraint_equivalence as audit


class ConstraintEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures, cls.candidates = audit.experiment.load_data()
        cls.fixtures = {f["id"]: f for f in fixtures}

    def test_exact_and_equivalent_are_separate(self):
        fixture = self.fixtures["ms-fraction"]
        answer = copy.deepcopy(fixture["reference"])
        exact = audit.audit_case(fixture, answer, self.candidates)
        self.assertTrue(exact["constraint_exact"])
        self.assertTrue(exact["grid_equivalent"])
        answer["constraints"]["allowed_ratios"] = ["0", "0.25"]
        equivalent = audit.audit_case(fixture, answer, self.candidates)
        self.assertFalse(equivalent["constraint_exact"])
        self.assertFalse(equivalent["frozen_score"]["complete_correct"])
        self.assertTrue(equivalent["grid_equivalent"])
        self.assertEqual(equivalent["model_mask"], [True, True, False, False, False])
        # Hypothetical changed cost data: the equivalence is not global.
        changed = copy.deepcopy(self.candidates)
        changed[2]["hedge_cost_usd"] = "169125"
        self.assertFalse(audit.audit_case(fixture, answer, changed)["grid_equivalent"])

    def test_same_selection_does_not_prove_same_feasible_set(self):
        fixture = self.fixtures["ms-strict"]
        answer = copy.deepcopy(fixture["reference"])
        answer["constraints"]["allowed_ratios"].append("0.50")
        row = audit.audit_case(fixture, answer, self.candidates)
        self.assertTrue(row["frozen_score"]["selection_correct"])
        self.assertFalse(row["constraint_exact"])
        self.assertFalse(row["grid_equivalent"])
        self.assertEqual(row["reference_mask"], [True, True, False, False, False])
        self.assertEqual(row["model_mask"], [True, True, True, False, False])

    def test_abstentions_are_not_empty_feasible_sets(self):
        for name in ("dev-conflict", "held-ambiguous", "held-conflict", "ms-minimum"):
            fixture = self.fixtures[name]
            row = audit.audit_case(fixture, fixture["reference"], self.candidates)
            self.assertTrue(row["frozen_score"]["correct_abstention"])
            self.assertFalse(row["frozen_score"]["policy_violation"])
            for key in ("constraint_exact", "grid_equivalent", "reference_mask", "model_mask",
                        "reference_feasible_ratios", "model_feasible_ratios"):
                self.assertIsNone(row[key])
            self.assertEqual(audit.summarize([row])["apply_reference_cases"], 0)
        fixture = self.fixtures["ms-minimum"]
        answer = copy.deepcopy(fixture["reference"])
        answer["reason"] = "ambiguous"
        row = audit.audit_case(fixture, answer, self.candidates)
        self.assertIsNone(row["grid_equivalent"])
        self.assertFalse(row["frozen_score"]["correct_abstention"])

    def test_invalid_and_false_abstention_cannot_earn_credit(self):
        fixture = self.fixtures["dev-budget"]
        answer = copy.deepcopy(fixture["reference"])
        answer["evidence"]["allowed_ratios"] = ["invented"]
        false_abstain = {"decision": "abstain", "constraints": None, "reason": "ambiguous",
                         "evidence": {"reason": [fixture["cards"][0]["id"]]}}
        for invalid in (None, {}, answer, false_abstain):
            row = audit.audit_case(fixture, invalid, self.candidates)
            self.assertFalse(row["grid_equivalent"])
            self.assertIsNone(row["model_mask"])
            self.assertEqual(audit.summarize([row])["apply_reference_cases"], 1)
        self.assertTrue(audit.audit_case(fixture, false_abstain, self.candidates)
                        ["frozen_score"]["false_abstention"])
        # A valid apply output with no feasible candidates is an actual empty set.
        empty = copy.deepcopy(fixture["reference"])
        empty["constraints"]["allowed_ratios"] = ["1"]
        empty["constraints"]["collateral_budget_usd"] = "0"
        row = audit.audit_case(fixture, empty, self.candidates)
        self.assertTrue(row["frozen_score"]["valid"])
        self.assertEqual(row["model_feasible_ratios"], [])
        self.assertEqual(row["model_mask"], [False] * 5)
        self.assertFalse(row["grid_equivalent"])

    def test_archived_results_and_frozen_scores(self):
        result = audit.analyze()
        self.assertEqual(result["unchanged_strict_outcome"]["outcome"], "negative_or_inconclusive")
        for arm in result["arms"].values():
            summary = arm["summary"]
            self.assertEqual(summary["apply_reference_cases"], 8)
            self.assertEqual(summary["exact_constraints"], 7)
            self.assertEqual(summary["grid_equivalent"], 8)
            self.assertEqual(summary["apply_selection_agreement"], 8)
            self.assertEqual(summary["correct_abstentions"], 4)
            self.assertEqual(summary["policy_violations"], 0)
            discrepancies = [r["id"] for r in arm["rows"] if r["constraint_exact"] is False]
            self.assertEqual(discrepancies, ["ms-fraction"])


if __name__ == "__main__":
    unittest.main()
