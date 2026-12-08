"""Issue #21: retrospective, synthetic EXP-004 grid audit; offline only.

Print deterministic JSON. This does not replace any frozen metric or criterion.
"""
import hashlib
import json

from treasury_ai import exp003_v2 as experiment

base = experiment.v1
ARCHIVE = base.ROOT / "experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01"


def feasible_mask(constraints, candidates):
    """Evaluate every candidate using the original exact-decimal policy checks."""
    return [base.permitted(candidate, constraints) for candidate in candidates]


def audit_case(fixture, response, candidates):
    frozen = experiment.score_case(fixture, response, candidates)
    reference = fixture["reference"]
    applicable = reference["decision"] == "apply"
    model_apply = frozen["valid"] and response["decision"] == "apply"
    expected_mask = feasible_mask(reference["constraints"], candidates) if applicable else None
    actual_mask = feasible_mask(response["constraints"], candidates) if model_apply else None
    expected_selection = base.optimize(reference["constraints"], candidates) if applicable else None
    return {
        "id": fixture["id"], "stratum": fixture["stratum"], "split": fixture["split"],
        "reference_decision": reference["decision"],
        "model_decision": response.get("decision") if isinstance(response, dict) else None,
        "applicable": applicable,
        "constraint_exact": (bool(model_apply and base.normalize_constraints(response["constraints"])
                                  == base.normalize_constraints(reference["constraints"]))
                             if applicable else None),
        # Invalid or abstaining apply-reference outputs receive no equivalence credit.
        # Reference abstentions are N/A, never interpreted as an empty feasible set.
        "grid_equivalent": (bool(model_apply and actual_mask == expected_mask)
                            if applicable else None),
        "reference_mask": expected_mask, "model_mask": actual_mask,
        "reference_feasible_ratios": ([c["ratio"] for c, yes in zip(candidates, expected_mask) if yes]
                                      if applicable else None),
        "model_feasible_ratios": ([c["ratio"] for c, yes in zip(candidates, actual_mask) if yes]
                                  if model_apply else None),
        "reference_selected_ratio": expected_selection["ratio"] if expected_selection else None,
        "frozen_score": frozen,
    }


def summarize(rows):
    applies = [row for row in rows if row["applicable"]]
    abstentions = [row for row in rows if not row["applicable"]]
    return {
        "all_cases": len(rows), "apply_reference_cases": len(applies),
        "valid_apply_outputs": sum(row["frozen_score"]["valid"] and row["model_decision"] == "apply"
                                   for row in applies),
        "exact_constraints": sum(row["constraint_exact"] for row in applies),
        "grid_equivalent": sum(row["grid_equivalent"] for row in applies),
        "apply_selection_agreement": sum(row["frozen_score"]["selection_correct"] for row in applies),
        "abstention_reference_cases": len(abstentions),
        "correct_abstentions": sum(row["frozen_score"]["correct_abstention"] for row in abstentions),
        "false_abstentions": sum(row["frozen_score"]["false_abstention"] for row in rows),
        "policy_violations": sum(row["frozen_score"]["policy_violation"] for row in rows),
        "frozen_exact_correct": sum(row["frozen_score"]["exact_correct"] for row in rows),
        "frozen_complete_correct": sum(row["frozen_score"]["complete_correct"] for row in rows),
        "evidence_fields_correct": sum(row["frozen_score"]["evidence_fields_correct"] for row in rows),
        "evidence_fields_total": sum(row["frozen_score"]["evidence_fields_total"] for row in rows),
    }


def analyze():
    fixtures, candidates = experiment.load_data()  # verifies frozen fixture inputs
    if len(candidates) != 5 or {base.number(c["ratio"]) for c in candidates} != base.GRID:
        raise ValueError("expected the frozen five-point grid")
    inventory_path = ARCHIVE / "integrity.json"
    inventory = base.load_json(inventory_path)
    for name, expected in inventory["files"].items():
        if hashlib.sha256((base.ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError("historical EXP-004 archive changed")
    archived = base.load_json(ARCHIVE / "summary.json")
    result = {
        "issue": 21, "synthetic": True, "mode": "retrospective_exploratory_offline_audit",
        "scope": "fixed five-point candidate grid and frozen cost/collateral/objective data only",
        "archive": str(ARCHIVE.relative_to(base.ROOT)),
        "source_integrity_sha256": hashlib.sha256(inventory_path.read_bytes()).hexdigest(),
        "grid_order": [c["ratio"] for c in candidates], "arms": {},
    }
    for arm in ("unaided", "grounded"):
        responses = base.load_json(ARCHIVE / (arm + "-responses.json"))
        scores = experiment.score(responses, fixtures, candidates)
        if scores != archived["scores"][arm]:
            raise ValueError("frozen score replay mismatch")
        rows = [audit_case(f, responses.get(f["id"]), candidates) for f in fixtures]
        if [r["frozen_score"] for r in rows] != scores["rows"]:
            raise ValueError("case replay mismatch")
        strata = {name: summarize([r for r in rows if r["stratum"] == stratum and r["split"] == split])
                  for name, stratum, split in (
                      ("diagnostic_development", "diagnostic", "development"),
                      ("diagnostic_held_out", "diagnostic", "held_out"),
                      ("multi_step_held_out", "multi_step", "held_out"))}
        result["arms"][arm] = {"summary": summarize(rows), "strata": strata, "rows": rows}
    result["unchanged_strict_outcome"] = experiment.comparison(
        archived["scores"]["unaided"], archived["scores"]["grounded"])
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2) + "\n", end="")
