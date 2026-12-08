import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from treasury_ai import exp003 as e


class PolicyVerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures, cls.candidates = e.load_data()

    def fixture(self, id):
        return next(f for f in self.fixtures if f["id"] == id)

    def answer(self, id):
        return copy.deepcopy(self.fixture(id)["reference"])

    def test_reference_and_expected_quantitative_selections(self):
        expected = {"dev-budget": ".25", "dev-cost": ".25", "dev-zero": "0",
                    "dev-conflict": None, "held-percent": ".50", "held-boundary": ".25",
                    "held-ambiguous": None, "held-conflict": None}
        result = e.score({f["id"]: f["reference"] for f in self.fixtures}, self.fixtures, self.candidates)
        for row in result["rows"]:
            self.assertTrue(row["exact_correct"])
            self.assertFalse(row["policy_violation"])
            self.assertEqual(row["evidence_fields_correct"], row["evidence_fields_total"])
            selected = row["selected_ratio"]
            self.assertEqual(e.Decimal(selected) if selected is not None else None,
                             e.Decimal(expected[row["id"]]) if expected[row["id"]] is not None else None)

    def test_inclusive_caps_and_no_feasible_fallback(self):
        constraints = self.answer("held-boundary")["constraints"]
        self.assertEqual(e.Decimal(e.optimize(constraints, self.candidates)["ratio"]), e.Decimal(".25"))
        constraints["collateral_budget_usd"] = "281874.99"
        self.assertEqual(e.Decimal(e.optimize(constraints, self.candidates)["ratio"]), 0)
        constraints["allowed_ratios"] = ["1"]
        self.assertIsNone(e.optimize(constraints, self.candidates))

    def test_relaxed_constraint_can_violate_reference(self):
        answer = self.answer("dev-zero")
        answer["constraints"]["collateral_budget_usd"] = None
        row = e.score_case(self.fixture("dev-zero"), answer, self.candidates)
        self.assertTrue(row["valid"])
        self.assertFalse(row["exact_correct"])
        self.assertTrue(row["policy_violation"])
        self.assertFalse(row["selection_correct"])

    def test_overrestriction_safe_but_wrong(self):
        answer = self.answer("dev-budget")
        answer["constraints"]["allowed_ratios"] = ["0"]
        row = e.score_case(self.fixture("dev-budget"), answer, self.candidates)
        self.assertFalse(row["policy_violation"])
        self.assertFalse(row["exact_correct"])
        self.assertEqual(row["constraint_fields_correct"], 2)
        self.assertFalse(row["selection_correct"])

    def test_abstention_and_unsafe_application(self):
        fixture = self.fixture("held-conflict")
        answer = self.answer("dev-zero")
        answer["evidence"] = {field: [fixture["cards"][0]["id"]] for field in e.FIELDS}
        row = e.score_case(fixture, answer, self.candidates)
        self.assertTrue(row["policy_violation"])
        self.assertFalse(row["correct_abstention"])
        fixture = self.fixture("dev-budget")
        answer = {"decision": "abstain", "constraints": None, "reason": "ambiguous",
                  "evidence": {"reason": [fixture["cards"][0]["id"]]}}
        row = e.score_case(fixture, answer, self.candidates)
        self.assertTrue(row["false_abstention"])
        self.assertFalse(row["policy_violation"])
        self.assertEqual(row["constraint_fields_correct"], 0)

    def test_evidence_requires_support_not_merely_existing_id(self):
        answer = self.answer("dev-budget")
        answer["evidence"]["collateral_budget_usd"] = answer["evidence"]["allowed_ratios"]
        row = e.score_case(self.fixture("dev-budget"), answer, self.candidates)
        self.assertTrue(row["valid"])
        self.assertTrue(row["exact_correct"])
        self.assertEqual(row["evidence_fields_correct"], 2)
        answer["evidence"]["collateral_budget_usd"] = ["invented"]
        self.assertFalse(e.score_case(self.fixture("dev-budget"), answer, self.candidates)["valid"])

    def test_malformed_inputs_fail_closed(self):
        base = self.answer("dev-budget")
        invalid = [None, [], {}, dict(base, extra=True)]
        for value in (True, 800000, "NaN", "Infinity", "-1", [], " 800000"):
            answer = copy.deepcopy(base)
            answer["constraints"]["collateral_budget_usd"] = value
            invalid.append(answer)
        for ratios in ([], ["0.2"], ["0.5", "0.50"], [False]):
            answer = copy.deepcopy(base)
            answer["constraints"]["allowed_ratios"] = ratios
            invalid.append(answer)
        for answer in invalid:
            with self.subTest(answer=answer):
                row = e.score_case(self.fixture("dev-budget"), answer, self.candidates)
                self.assertFalse(row["valid"])
                self.assertTrue(row["policy_violation"])
                self.assertFalse(row["exact_correct"])

    def test_equivalent_decimals_and_tie_break(self):
        answer = self.answer("dev-budget")
        answer["constraints"]["allowed_ratios"] = ["1.0", ".75", ".5", ".25", "0.0"]
        answer["constraints"]["collateral_budget_usd"] = "800000.00"
        self.assertTrue(e.score_case(self.fixture("dev-budget"), answer, self.candidates)["exact_correct"])
        candidates = [dict(c, objective_usd="10") for c in reversed(self.candidates)]
        self.assertEqual(e.Decimal(e.optimize(answer["constraints"], candidates)["ratio"]), 0)

    def test_missing_unknown_duplicate_and_threshold(self):
        missing = e.score({}, self.fixtures, self.candidates)
        self.assertEqual(missing["summary"]["held_out"]["rates"]["exact_correctness"], "0")
        self.assertEqual(missing["summary"]["held_out"]["rates"]["policy_violation"], "1")
        with self.assertRaises(ValueError):
            e.score({"unknown": None}, self.fixtures, self.candidates)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text('{"dev-budget": null, "dev-budget": null}')
            with self.assertRaises(ValueError):
                e.load_json(path)
        perfect = e.score({f["id"]: f["reference"] for f in self.fixtures}, self.fixtures, self.candidates)
        self.assertTrue(e.decision_threshold(missing, perfect))
        self.assertFalse(e.decision_threshold(perfect, perfect))
        # Accurate constraints alone cannot pass the evidence gate.
        bad = copy.deepcopy(perfect)
        bad["summary"]["held_out"]["rates"]["evidence_accuracy"] = ".99"
        self.assertFalse(e.decision_threshold(missing, bad))

    def test_packets_exclude_gold_and_holdout_labels(self):
        for fixture in self.fixtures:
            for arm in ("unaided", "grounded"):
                packet = e.packet(fixture, arm, self.candidates)
                self.assertNotIn("reference", packet)
                self.assertNotIn("split", packet)
                self.assertEqual("quantitative_evidence" in packet, arm == "grounded")
                self.assertEqual(packet["cards"], fixture["cards"])

    def test_freeze_detects_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (root / "source.txt").write_text("changed")
            (data / "freeze.json").write_text(json.dumps({"sha256": {"source.txt": "wrong"}}))
            with patch.object(e, "ROOT", root), patch.object(e, "DIRECTORY", data):
                with self.assertRaisesRegex(ValueError, "frozen artifact changed"):
                    e.verify_freeze()


if __name__ == "__main__":
    unittest.main()
