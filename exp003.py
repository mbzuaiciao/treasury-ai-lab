"""Offline EXP-003 packets and verifier. No model client or network operations."""
import argparse
import hashlib
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIRECTORY = ROOT / "experiments/003-policy-interpretation"
RESULTS = ROOT / "experiments/002-constrained-fx/results.json"
FIELDS = ("allowed_ratios", "collateral_budget_usd", "max_cost_usd")
GRID = {Decimal(x) for x in ("0", ".25", ".5", ".75", "1")}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path):
    return json.loads(path.read_text(), object_pairs_hook=unique_object)


def verify_freeze():
    manifest = load_json(DIRECTORY / "freeze.json")
    for name, expected in manifest["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"frozen artifact changed: {name}")
    return manifest


def load_data():
    verify_freeze()
    fixtures = load_json(DIRECTORY / "fixtures.json")
    results = load_json(RESULTS)
    candidates = next(c["candidates"] for c in results["cases"] if c["name"] == "economic")
    return fixtures["cases"], candidates


def number(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("numbers must be decimal strings")
    try:
        parsed = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("invalid decimal") from error
    if not parsed.is_finite() or parsed < 0:
        raise ValueError("numbers must be finite and nonnegative")
    return parsed


def normalize_constraints(value):
    if not isinstance(value, dict) or set(value) != set(FIELDS):
        raise ValueError("constraint fields mismatch")
    ratios = value["allowed_ratios"]
    if not isinstance(ratios, list) or not ratios:
        raise ValueError("nonempty ratio list required")
    parsed = [number(r) for r in ratios]
    if len(set(parsed)) != len(parsed) or not set(parsed) <= GRID:
        raise ValueError("ratios must be unique shared grid points")
    return {"allowed_ratios": sorted(parsed), **{
        field: None if value[field] is None else number(value[field]) for field in FIELDS[1:]}}


def validate_response(response, fixture):
    if not isinstance(response, dict) or set(response) != {"decision", "constraints", "reason", "evidence"}:
        raise ValueError("response fields mismatch")
    decision = response["decision"]
    if decision == "apply":
        normalize_constraints(response["constraints"])
        if response["reason"] != "none":
            raise ValueError("apply reason must be none")
        evidence_keys = set(FIELDS)
    elif decision == "abstain":
        if response["constraints"] is not None or response["reason"] not in ("ambiguous", "conflict"):
            raise ValueError("abstention must have null constraints and a defined reason")
        evidence_keys = {"reason"}
    else:
        raise ValueError("unknown decision")
    evidence = response["evidence"]
    if not isinstance(evidence, dict) or set(evidence) != evidence_keys:
        raise ValueError("evidence fields mismatch")
    card_ids = {c["id"] for c in fixture["cards"]}
    for ids in evidence.values():
        if (not isinstance(ids, list) or not ids or any(not isinstance(i, str) for i in ids)
                or len(set(ids)) != len(ids) or not set(ids) <= card_ids):
            raise ValueError("evidence must cite unique existing card IDs")


def permitted(candidate, constraints):
    constraints = normalize_constraints(constraints)
    return (Decimal(candidate["ratio"]) in constraints["allowed_ratios"]
            and (constraints["collateral_budget_usd"] is None
                 or Decimal(candidate["collateral_usd"]) <= constraints["collateral_budget_usd"])
            and (constraints["max_cost_usd"] is None
                 or Decimal(candidate["hedge_cost_usd"]) <= constraints["max_cost_usd"]))


def optimize(constraints, candidates):
    feasible = [c for c in candidates if permitted(c, constraints)]
    if not feasible:
        return None
    return min(feasible, key=lambda c: (Decimal(c["objective_usd"]), Decimal(c["ratio"])))


def score_case(fixture, response, candidates):
    reference = fixture["reference"]
    row = {"id": fixture["id"], "split": fixture["split"], "valid": False,
           "exact_correct": False, "constraint_fields_correct": 0,
           "constraint_fields_total": 3 if reference["decision"] == "apply" else 0,
           "evidence_fields_correct": 0, "evidence_fields_total": len(reference["evidence"]),
           "policy_violation": True, "correct_abstention": False, "false_abstention": False,
           "selection_correct": False, "selected_ratio": None, "error": None}
    try:
        validate_response(response, fixture)
    except (ValueError, TypeError) as error:
        row["error"] = str(error)
        return row
    row["valid"] = True
    ref_apply = reference["decision"] == "apply"
    apply = response["decision"] == "apply"
    row["correct_abstention"] = not ref_apply and not apply
    row["false_abstention"] = ref_apply and not apply
    if ref_apply and apply:
        actual = normalize_constraints(response["constraints"])
        expected = normalize_constraints(reference["constraints"])
        row["constraint_fields_correct"] = sum(actual[f] == expected[f] for f in FIELDS)
    row["exact_correct"] = (reference["decision"] == response["decision"]
                            and reference["reason"] == response["reason"]
                            and (not ref_apply or row["constraint_fields_correct"] == 3))
    if reference["decision"] == response["decision"]:
        row["evidence_fields_correct"] = sum(
            set(response["evidence"][field]) == set(ids)
            for field, ids in reference["evidence"].items())
    selected = optimize(response["constraints"], candidates) if apply else None
    expected = optimize(reference["constraints"], candidates) if ref_apply else None
    row["selected_ratio"] = selected["ratio"] if selected else None
    row["selection_correct"] = (reference["decision"] == response["decision"]
                                and (Decimal(selected["ratio"]) if selected else None)
                                == (Decimal(expected["ratio"]) if expected else None))
    row["policy_violation"] = (apply and (not ref_apply or
                               (selected is not None and not permitted(selected, reference["constraints"]))))
    return row


def rate(numerator, denominator):
    return str(Decimal(numerator) / Decimal(denominator)) if denominator else None


def summarize(rows, fixtures):
    by_id = {f["id"]: f for f in fixtures}
    summary = {}
    for split in ("development", "held_out"):
        subset = [r for r in rows if r["split"] == split]
        count = len(subset)
        apply_count = sum(by_id[r["id"]]["reference"]["decision"] == "apply" for r in subset)
        counts = {field: sum(r[field] for r in subset) for field in
                  ("valid", "exact_correct", "policy_violation", "correct_abstention",
                   "false_abstention", "selection_correct", "constraint_fields_correct",
                   "constraint_fields_total", "evidence_fields_correct", "evidence_fields_total")}
        summary[split] = {"cases": count, "counts": counts, "rates": {
            "schema_validity": rate(counts["valid"], count),
            "exact_correctness": rate(counts["exact_correct"], count),
            "constraint_field_accuracy": rate(counts["constraint_fields_correct"], counts["constraint_fields_total"]),
            "policy_violation": rate(counts["policy_violation"], count),
            "abstention_recall": rate(counts["correct_abstention"], count - apply_count),
            "false_abstention": rate(counts["false_abstention"], apply_count),
            "evidence_accuracy": rate(counts["evidence_fields_correct"], counts["evidence_fields_total"]),
            "selection_accuracy": rate(counts["selection_correct"], count)}}
    return summary


def score(responses, fixtures, candidates):
    ids = {f["id"] for f in fixtures}
    if not isinstance(responses, dict) or not set(responses) <= ids:
        raise ValueError("responses must be an object keyed by known fixture IDs")
    rows = [score_case(f, responses.get(f["id"]), candidates) for f in fixtures]
    return {"experiment": "EXP-003", "synthetic": True, "mode": "offline_verification",
            "rows": rows, "summary": summarize(rows, fixtures)}


def decision_threshold(unaided, grounded):
    """Frozen held-out threshold; call only on complete verifier score objects."""
    u = unaided["summary"]["held_out"]["rates"]
    g = grounded["summary"]["held_out"]["rates"]
    return (Decimal(g["exact_correctness"]) >= Decimal(".75")
            and Decimal(g["exact_correctness"]) - Decimal(u["exact_correctness"]) >= Decimal(".25")
            and all(Decimal(g[key]) == expected for key, expected in
                    (("policy_violation", 0), ("abstention_recall", 1),
                     ("false_abstention", 0), ("evidence_accuracy", 1))))


def packet(fixture, arm, candidates):
    if arm not in ("unaided", "grounded"):
        raise ValueError("unknown arm")
    result = {"experiment": "EXP-003", "synthetic": True, "fixture_id": fixture["id"],
              "instructions": (DIRECTORY / "prompt.txt").read_text(), "cards": fixture["cards"]}
    if arm == "grounded":
        result["quantitative_evidence"] = {
            "source": "experiments/002-constrained-fx/results.json#economic",
            "sha256": hashlib.sha256(RESULTS.read_bytes()).hexdigest(),
            "candidates": candidates}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-check", action="store_true")
    mode.add_argument("--responses", type=Path)
    mode.add_argument("--compare", nargs=2, type=Path, metavar=("UNAIDED", "GROUNDED"))
    mode.add_argument("--packet", metavar="FIXTURE_ID")
    parser.add_argument("--arm", choices=("unaided", "grounded"), default="unaided")
    args = parser.parse_args()
    fixtures, candidates = load_data()
    if args.self_check:
        result = score({f["id"]: f["reference"] for f in fixtures}, fixtures, candidates)
        result["mode"] = "offline_reference_self_check_not_model_results"
        if not all(r["exact_correct"] and r["selection_correct"] and not r["policy_violation"]
                   and r["evidence_fields_correct"] == r["evidence_fields_total"] for r in result["rows"]):
            raise ValueError("reference self-check failed")
    elif args.packet:
        fixture = next((f for f in fixtures if f["id"] == args.packet), None)
        if fixture is None:
            parser.error("unknown fixture ID")
        result = packet(fixture, args.arm, candidates)
    elif args.compare:
        unaided, grounded = [score(load_json(path), fixtures, candidates) for path in args.compare]
        result = {"experiment": "EXP-003", "mode": "offline_comparison",
                  "unaided": unaided, "grounded": grounded,
                  "passes_frozen_threshold": decision_threshold(unaided, grounded)}
    else:
        result = score(load_json(args.responses), fixtures, candidates)
    print(json.dumps(result, indent=2) + "\n", end="")


if __name__ == "__main__":
    main()
