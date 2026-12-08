import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("frontend_export", ROOT / "frontend/scripts/export_research.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class FrontendExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = exporter.export_data()

    def test_canonical_candidate_values_and_exposure_buckets(self):
        original = exporter.base.load_json(ROOT / "experiments/002-constrained-fx/results.json")
        for actual, expected in zip(self.data["exposures"], original["forecast_net_buckets"]):
            for field in expected:
                self.assertEqual(actual[field], expected[field])
        for actual in self.data["scenarios"]:
            expected = next(c for c in original["cases"] if c["name"] == actual["id"])
            self.assertEqual(actual["selected_ratio"], expected["selected_ratio"])
            for row, reference in zip(actual["candidates"], expected["candidates"]):
                for field in reference:
                    self.assertEqual(row[field], reference[field])
                for field, display in row["display"].items():
                    self.assertEqual(display, exporter.usd(reference[field]))
        self.assertEqual(self.data["gross_exposure_display"], "$22.55M")
        self.assertEqual(self.data["economic_optimum_display"], "25%")

    def test_chart_ticks_and_points_share_each_scenario_usd_scale(self):
        from decimal import Decimal as D
        for scenario in self.data["scenarios"]:
            ticks = scenario["axis_ticks"]
            low, high = D(ticks[0]["value_usd"]), D(ticks[-1]["value_usd"])
            self.assertEqual(D(ticks[0]["y"]), 185)
            self.assertEqual(D(ticks[-1]["y"]), 50)
            for candidate in scenario["candidates"]:
                value, y = D(candidate["objective_usd"]), D(candidate["y"])
                self.assertLessEqual(low, value)
                self.assertLessEqual(value, high)
                self.assertAlmostEqual(value, low + (185 - y) / 135 * (high - low))
            if scenario["id"] == "certain_costless_unconstrained":
                self.assertEqual(ticks[0]["label"], "$0")
                self.assertEqual(ticks[-1]["label"], "$1.2M")
            else:
                self.assertEqual(ticks[0]["label"], "$800k")
                self.assertEqual(ticks[-1]["label"], "$1.8M")

    def test_all_24_answers_and_scores_are_archived_not_regenerated(self):
        summary = exporter.base.load_json(ROOT / exporter.RUN / "summary.json")
        for arm in ("unaided", "grounded"):
            responses = exporter.base.load_json(ROOT / exporter.RUN / (arm + "-responses.json"))
            self.assertEqual(len(self.data["cases"]), len(responses))
            for case in self.data["cases"]:
                actual = case["arms"][arm]
                self.assertEqual(actual["answer"], responses[case["id"]])
                self.assertEqual(actual["score"], next(r for r in summary["scores"][arm]["rows"] if r["id"] == case["id"]))
                if actual["answer"]["decision"] == "abstain":
                    self.assertIsNone(actual["constraints_display"])
                    self.assertIsNone(actual["audit"]["grid_equivalent"])

    def test_hypothetical_is_isolated_and_negative_results_remain(self):
        frozen, hypothetical = self.data["audit_modes"]
        self.assertEqual(frozen["row"]["reference_mask"], [True, True, False, False, False])
        self.assertEqual(hypothetical["row"]["reference_mask"], [True, True, True, False, False])
        self.assertEqual(hypothetical["row"]["model_mask"], frozen["row"]["model_mask"])
        self.assertEqual(hypothetical["costs"][2], "$169,125")
        self.assertEqual(frozen["costs"][2], "$225,500")
        self.assertEqual([p["truncations"] for p in self.data["pilots"]], [5, 0])
        self.assertTrue(all(p["outcome"] == "negative_or_inconclusive" for p in self.data["pilots"]))
        self.assertEqual(self.data["pilots"][1]["correct"], {"unaided": 3, "grounded": 3})

    def test_deterministic_export_and_source_integrity(self):
        self.assertEqual(self.data, exporter.export_data())
        self.assertTrue(self.data["synthetic"])
        for name, expected in self.data["sources"].items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected)
        self.assertEqual(exporter.export_data(), self.data)


if __name__ == "__main__":
    unittest.main()
