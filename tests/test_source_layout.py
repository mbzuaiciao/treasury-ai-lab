"""Read-only reproduction checks through the repository-local source namespace."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
try:
    from treasury_ai import core, evaluation, inference
finally:
    sys.path.pop(0)


class SourceLayoutTests(unittest.TestCase):
    def test_implementations_physically_migrated_and_execution_disabled(self):
        from treasury_ai import treasury
        self.assertIs(core.exposure, treasury.exposure)
        for name in ("treasury", "scenarios", "exp002", "exp003", "exp003_v2",
                     "audit_constraint_equivalence", "exp003_runner", "exp003_meta_runner", "exp004"):
            self.assertFalse((ROOT / (name + ".py")).exists())
            self.assertTrue((ROOT / "src/treasury_ai" / (name + ".py")).is_file())
        for module in (inference.original, inference.meta, inference.output_budget):
            with self.assertRaisesRegex(RuntimeError, "Historical runner only"):
                module.checked_manifest()
            with self.assertRaisesRegex(RuntimeError, "Historical runner only"):
                module.check_approval(None)
        for transport in (inference.original.OpenAITransport, inference.meta.MetaTransport):
            with self.assertRaisesRegex(RuntimeError, "Live inference is disabled"):
                transport({})

    def test_exp001_original_report_table(self):
        report = (ROOT / "experiments/001-fx-stress.md").read_text()
        for ratio, gross, changes, loss in evaluation.stress.evaluate():
            percent = format(evaluation.stress.Decimal(ratio) * 100, ".0f")
            self.assertIn(f"| {percent}% | {gross:,.0f} | {loss:,.0f} |", report)

    def test_exp002_original_result_and_report_bytes_without_writing(self):
        engine = evaluation.constrained_fx
        fixture = (engine.DIRECTORY / "fixture.json").read_bytes()
        results = engine.evaluate(json.loads(fixture))
        results["fixture_sha256"] = hashlib.sha256(fixture).hexdigest()
        results["protocol_sha256"] = hashlib.sha256((engine.DIRECTORY / "protocol.md").read_bytes()).hexdigest()
        encoded = json.dumps(results, default=engine.decimal_json, indent=2) + "\n"
        self.assertEqual(encoded.encode(), (engine.DIRECTORY / "results.json").read_bytes())
        self.assertEqual(engine.render_report(results).encode(), (engine.DIRECTORY / "report.md").read_bytes())

    def test_archived_exp003_exp004_scores_and_constraint_audit(self):
        verifier = evaluation.policy_v2
        fixtures, candidates = verifier.load_data()
        archives = (
            "experiments/003-policy-interpretation/runs/exp003-meta-issue14-20261207-01",
            "experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01")
        for name in archives:
            archive = ROOT / name
            summary = verifier.v1.load_json(archive / "summary.json")
            for arm in ("unaided", "grounded"):
                responses = verifier.v1.load_json(archive / (arm + "-responses.json"))
                self.assertEqual(verifier.score(responses, fixtures, candidates), summary["scores"][arm])
        result = evaluation.constraint_audit.analyze()
        encoded = json.dumps(result, indent=2) + "\n"
        archive = ROOT / "experiments/004-output-budget/retrospective-constraint-audit/results.json"
        self.assertEqual(encoded.encode(), archive.read_bytes())


if __name__ == "__main__":
    unittest.main()
