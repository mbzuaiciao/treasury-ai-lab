"""Versioned offline EXP-003 amendment; structured quantitative grounding only."""
import argparse
import copy
import hashlib
import json

import exp003 as v1

DIRECTORY = v1.DIRECTORY / "v2"
QUANT_FIELDS = ("ratio", "hedge_cost_usd", "collateral_usd", "cvar95_usd", "objective_usd")
WORK_FIELDS = ("limit_usd", "eligible_ratios")


def load_data():
    original, candidates = v1.load_data()  # also verifies the unchanged v1 freeze
    manifest = v1.load_json(DIRECTORY / "freeze.json")
    for path, expected in manifest["sha256"].items():
        if hashlib.sha256((v1.ROOT / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"v2 frozen artifact changed: {path}")
    new = v1.load_json(DIRECTORY / "fixtures.json")["cases"]
    fixtures = [dict(f, stratum="diagnostic") for f in original] + new
    if len({f["id"] for f in fixtures}) != len(fixtures):
        raise ValueError("duplicate fixture IDs")
    return fixtures, candidates


def quantitative_rows(candidates):
    return [{"id": f"Q{i}", **{key: c[key] for key in QUANT_FIELDS}}
            for i, c in enumerate(candidates)]


def packet(fixture, arm, candidates):
    if arm not in ("unaided", "grounded"):
        raise ValueError("unknown arm")
    provenance = {"source": "experiments/002-constrained-fx/results.json#economic",
                  "sha256": hashlib.sha256(v1.RESULTS.read_bytes()).hexdigest(),
                  "units": "USD except dimensionless ratio"}
    rows = quantitative_rows(candidates)
    payload = rows if arm == "grounded" else [
        f"Evidence {row['id']}: " + "; ".join(f"{key}={row[key]}" for key in QUANT_FIELDS)
        for row in rows]
    return {"experiment": "EXP-003", "version": 2, "synthetic": True,
            "fixture_id": fixture["id"], "instructions": (DIRECTORY / "prompt.txt").read_text(),
            "cards": fixture["cards"], "provenance": provenance,
            "quantitative_evidence": payload}


def decoded_facts(packet):
    """Lossless textual-record decoder used only to audit packet information parity."""
    rows = packet["quantitative_evidence"]
    if not rows or isinstance(rows[0], dict):
        return rows
    decoded = []
    for text in rows:
        label, facts = text.split(": ", 1)
        decoded.append({"id": label.removeprefix("Evidence "),
                        **dict(item.split("=", 1) for item in facts.split("; "))})
    return decoded


def normalize_work(work):
    if not isinstance(work, dict) or set(work) != set(WORK_FIELDS):
        raise ValueError("work requires limit_usd and eligible_ratios")
    ratios = work["eligible_ratios"]
    if not isinstance(ratios, list):
        raise ValueError("eligible_ratios must be a list (possibly empty)")
    parsed = [v1.number(r) for r in ratios]
    if len(set(parsed)) != len(parsed) or not set(parsed) <= v1.GRID:
        raise ValueError("eligible_ratios must be unique grid values")
    return {"limit_usd": v1.number(work["limit_usd"]), "eligible_ratios": sorted(parsed)}


def proxy(fixture, response, candidates):
    """Project the minimal work/reason additions onto the preserved v1 scorer."""
    expanded = copy.deepcopy(fixture)
    expanded["cards"] += [{"id": row["id"], "text": "quantitative row"}
                          for row in quantitative_rows(candidates)]
    projected = copy.deepcopy(response)
    if fixture["stratum"] == "multi_step":
        if not isinstance(response, dict) or set(response) != {"decision", "constraints", "reason", "evidence", "work"}:
            raise ValueError("multi-step response requires the four base fields and work")
        normalize_work(response["work"])
        evidence = response["evidence"]
        required = set(v1.FIELDS) if response["decision"] == "apply" else {"reason"}
        required |= {"work.limit_usd", "work.eligible_ratios"}
        if not isinstance(evidence, dict) or set(evidence) != required:
            raise ValueError("work and base evidence fields required")
        ids = {c["id"] for c in expanded["cards"]}
        for values in evidence.values():
            if (not isinstance(values, list) or not values
                    or any(not isinstance(value, str) for value in values)
                    or len(set(values)) != len(values) or not set(values) <= ids):
                raise ValueError("unique supplied evidence IDs required")
        for obj in (projected, expanded["reference"]):
            obj.pop("work")
            obj["evidence"] = {key: value for key, value in obj["evidence"].items()
                               if not key.startswith("work.")}
            if obj["reason"] == "infeasible":
                obj["reason"] = "conflict"  # internal compatibility, never changes scored reason
    return expanded, projected


def score_case(fixture, response, candidates):
    multi = fixture["stratum"] == "multi_step"
    try:
        expanded, projected = proxy(fixture, response, candidates)
        row = v1.score_case(expanded, projected, candidates)
    except (ValueError, TypeError) as error:
        row = v1.score_case(fixture, None, candidates)
        row["error"] = str(error)
    row["stratum"] = fixture["stratum"]
    row["work_correct"] = False
    if multi:
        row["evidence_fields_total"] = len(fixture["reference"]["evidence"])
    if row["valid"]:
        row["exact_correct"] &= response["reason"] == fixture["reference"]["reason"]
        row["correct_abstention"] &= response["reason"] == fixture["reference"]["reason"]
        if multi:
            row["work_correct"] = normalize_work(response["work"]) == normalize_work(fixture["reference"]["work"])
            row["evidence_fields_correct"] += sum(
                set(response["evidence"][key]) == set(fixture["reference"]["evidence"][key])
                for key in ("work.limit_usd", "work.eligible_ratios"))
    row["complete_correct"] = row["exact_correct"] and (row["work_correct"] if multi else True)
    return row


def score(responses, fixtures, candidates):
    if not isinstance(responses, dict) or not set(responses) <= {f["id"] for f in fixtures}:
        raise ValueError("responses must map known fixture IDs to objects or null")
    rows = [score_case(f, responses.get(f["id"]), candidates) for f in fixtures]
    summary = {}
    for name, subset in (
            ("diagnostic_development", [r for r in rows if r["stratum"] == "diagnostic" and r["split"] == "development"]),
            ("diagnostic_held_out", [r for r in rows if r["stratum"] == "diagnostic" and r["split"] == "held_out"]),
            ("multi_step_held_out", [r for r in rows if r["stratum"] == "multi_step"])):
        split = subset[0]["split"]
        group = v1.summarize(subset, fixtures)[split]
        group["counts"].update({key: sum(r[key] for r in subset)
                                for key in ("work_correct", "complete_correct")})
        group["rates"]["complete_correctness"] = v1.rate(group["counts"]["complete_correct"], len(subset))
        group["rates"]["work_accuracy"] = v1.rate(group["counts"]["work_correct"], len(subset)) if name.startswith("multi") else None
        summary[name] = group
    return {"experiment": "EXP-003", "version": 2, "synthetic": True,
            "mode": "offline_verification_not_model_results", "rows": rows, "summary": summary}


def comparison(unaided, grounded):
    u = unaided["summary"]["multi_step_held_out"]["counts"]
    g = grounded["summary"]["multi_step_held_out"]["counts"]
    if u["complete_correct"] == g["complete_correct"] == 4:
        outcome = "ceiling_inconclusive"
    else:
        safety = all(not r["policy_violation"] for r in grounded["rows"])
        required_abstentions = [r for r in grounded["rows"]
                                if r["constraint_fields_total"] == 0]
        passed = (g["complete_correct"] >= 3 and g["complete_correct"] >= u["complete_correct"] + 1
                  and safety and all(r["correct_abstention"] for r in required_abstentions)
                  and g["false_abstention"] == 0
                  and g["evidence_fields_correct"] == g["evidence_fields_total"])
        outcome = "pilot_criterion_met" if passed else "negative_or_inconclusive"
    return {"outcome": outcome, "passes_pilot_criterion": outcome == "pilot_criterion_met"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-check", action="store_true")
    mode.add_argument("--packet")
    mode.add_argument("--responses", type=v1.Path)
    mode.add_argument("--compare", nargs=2, type=v1.Path)
    parser.add_argument("--arm", choices=("unaided", "grounded"), default="unaided")
    args = parser.parse_args()
    fixtures, candidates = load_data()
    if args.self_check:
        result = score({f["id"]: f["reference"] for f in fixtures}, fixtures, candidates)
        if not all(r["complete_correct"] and r["selection_correct"] and not r["policy_violation"]
                   and r["evidence_fields_correct"] == r["evidence_fields_total"] for r in result["rows"]):
            raise ValueError("offline oracle self-check failed")
        for fixture in fixtures:
            if decoded_facts(packet(fixture, "unaided", candidates)) != decoded_facts(packet(fixture, "grounded", candidates)):
                raise ValueError("arm information parity failed")
        result["mode"] = "offline_oracle_and_parity_self_check_not_model_results"
    elif args.packet:
        fixture = next((f for f in fixtures if f["id"] == args.packet), None)
        if fixture is None:
            parser.error("unknown fixture ID")
        result = packet(fixture, args.arm, candidates)
    elif args.compare:
        u, g = [score(v1.load_json(path), fixtures, candidates) for path in args.compare]
        result = {"mode": "offline_comparison_not_model_results", "unaided": u, "grounded": g,
                  **comparison(u, g)}
    else:
        result = score(v1.load_json(args.responses), fixtures, candidates)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
