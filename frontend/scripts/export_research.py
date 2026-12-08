"""Read-only, deterministic export of synthetic canonical research for static UI."""
import copy
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src")]
from treasury_ai import evaluation  # noqa: E402

v2 = evaluation.policy_v2
base = v2.v1
RUN = "experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01"
OLD = "experiments/003-policy-interpretation/runs/exp003-meta-issue14-20261207-01"
AUDIT = "experiments/004-output-budget/retrospective-constraint-audit"


def usd(value):
    return "Uncapped" if value is None else f"${D(value):,.0f}"


def percent(value):
    return f"{D(value) * 100:.0f}%"


def export_data():
    fixtures, candidates = v2.load_data()  # includes historical fixture hash checks
    audit = evaluation.constraint_audit.analyze()  # verifies source inventory and scores
    if audit != base.load_json(ROOT / AUDIT / "results.json"):
        raise ValueError("constraint audit replay mismatch")
    economic = base.load_json(ROOT / "experiments/002-constrained-fx/results.json")
    # Reproduce EXP-002 in memory; never use its output-writing main().
    engine = evaluation.constrained_fx
    fixture_bytes = (engine.DIRECTORY / "fixture.json").read_bytes()
    replay = engine.evaluate(json.loads(fixture_bytes))
    replay["fixture_sha256"] = hashlib.sha256(fixture_bytes).hexdigest()
    replay["protocol_sha256"] = hashlib.sha256((engine.DIRECTORY / "protocol.md").read_bytes()).hexdigest()
    if json.loads(json.dumps(replay, default=engine.decimal_json)) != economic:
        raise ValueError("EXP-002 replay mismatch")
    paths = ["experiments/001-fx-stress.md", "experiments/002-constrained-fx/results.json",
             "experiments/003-policy-interpretation/fixtures.json",
             "experiments/003-policy-interpretation/v2/fixtures.json",
             AUDIT + "/results.json"]
    result = {"synthetic": True, "mode": "static_archived_research",
              "source_commit": "97ef30d124dc275c358c2d75e746e2d2285cc3ec",
              "sources": {}, "exposures": [], "scenarios": [], "cases": [], "pilots": []}
    result["gross_exposure_display"] = f"${evaluation.stress.evaluate()[0][1] / D(1000000):.2f}M"
    result["economic_optimum_display"] = percent(next(c for c in economic["cases"] if c["name"] == "economic")["selected_ratio"])
    for row in economic["forecast_net_buckets"]:
        value = D(row["amount_foreign"])
        result["exposures"].append({**row, "amount_display": f"{value:+,.0f}",
                                    "direction": "Net receipt" if value > 0 else "Net payment"})
    for case in economic["cases"]:
        values = [D(c["objective_usd"]) for c in case["candidates"]]
        lo, hi = min(values), max(values)
        # Presentation coordinates only; scientific metrics are archived, unchanged.
        step = max(D(100000), ((hi - lo) / 4 / D(100000)).to_integral_value(rounding=ROUND_CEILING) * D(100000))
        axis_lo = (lo / step).to_integral_value(rounding=ROUND_FLOOR) * step
        axis_hi = (hi / step).to_integral_value(rounding=ROUND_CEILING) * step
        if axis_hi == axis_lo:
            axis_hi += step
        ticks = []
        tick = axis_lo
        while tick <= axis_hi:
            label = "$0" if tick == 0 else (f"${tick / D(1000000):.1f}M" if tick >= 1000000 else f"${tick / 1000:.0f}k")
            ticks.append({"value_usd": str(tick), "label": label,
                          "y": str(185 - (tick - axis_lo) / (axis_hi - axis_lo) * 135)})
            tick += step
        rows = []
        for index, candidate in enumerate(case["candidates"]):
            rows.append({**candidate, "ratio_display": percent(candidate["ratio"]),
                         "optimal": D(candidate["ratio"]) == D(case["selected_ratio"]),
                         "display": {key: usd(candidate[key]) for key in
                                     ("hedge_cost_usd", "collateral_usd", "cvar95_usd", "objective_usd")},
                         "x": str(108 + index * 110),
                         "y": str(185 - (D(candidate["objective_usd"]) - axis_lo) / (axis_hi - axis_lo) * 135)})
        result["scenarios"].append({"id": case["name"], "selected_ratio": case["selected_ratio"],
                                    "budget_display": usd(case["budget_usd"]), "axis_ticks": ticks, "candidates": rows})
    archived = base.load_json(ROOT / RUN / "summary.json")
    responses = {arm: base.load_json(ROOT / RUN / (arm + "-responses.json"))
                 for arm in ("unaided", "grounded")}
    for fixture in fixtures:
        case = {"id": fixture["id"], "split": fixture["split"], "stratum": fixture["stratum"],
                "cards": fixture["cards"], "reference": fixture["reference"], "arms": {}}
        for arm in responses:
            answer = responses[arm][fixture["id"]]
            score = next(r for r in archived["scores"][arm]["rows"] if r["id"] == fixture["id"])
            audit_row = next(r for r in audit["arms"][arm]["rows"] if r["id"] == fixture["id"])
            case["arms"][arm] = {
                "answer": answer, "score": score, "audit": audit_row,
                "selection_display": percent(score["selected_ratio"]) if score["selected_ratio"] is not None else "No hedge selected",
                "constraints_display": ({"allowed_ratios": ", ".join(percent(r) for r in answer["constraints"]["allowed_ratios"]),
                                         "collateral": usd(answer["constraints"]["collateral_budget_usd"]),
                                         "cost": usd(answer["constraints"]["max_cost_usd"])}
                                        if answer["decision"] == "apply" else None),
                "packet_evidence": v2.packet(fixture, arm, candidates)["quantitative_evidence"]}
        result["cases"].append(case)
    fraction = next(f for f in fixtures if f["id"] == "ms-fraction")
    changed = copy.deepcopy(candidates)
    changed[2]["hedge_cost_usd"] = "169125"
    result["audit_modes"] = []
    for name, grid in (("frozen", candidates), ("hypothetical", changed)):
        row = evaluation.constraint_audit.audit_case(fraction, responses["grounded"]["ms-fraction"], grid)
        result["audit_modes"].append({"id": name, "row": row,
                                      "costs": [usd(c["hedge_cost_usd"]) for c in grid]})
    for label, directory in (("EXP-003", OLD), ("EXP-004", RUN)):
        summary = base.load_json(ROOT / directory / "summary.json")
        analysis = base.load_json(ROOT / directory / "analysis.json")
        scores = summary["scores"]
        result["pilots"].append({"id": label, "tokens": 2048 if label == "EXP-003" else 4096,
                                 "truncations": analysis["execution"]["provider_status_counts"].get("incomplete", 0),
                                 "correct": {arm: scores[arm]["summary"]["multi_step_held_out"]["counts"]["complete_correct"] for arm in scores},
                                 "outcome": v2.comparison(scores["unaided"], scores["grounded"])["outcome"],
                                 "estimated_cost": analysis["cost"]["cache_adjusted_estimate_usd"],
                                 "report": directory + "/report.md"})
        paths.extend(directory + "/" + file for file in ("summary.json", "analysis.json", "unaided-responses.json", "grounded-responses.json"))
    result["sources"] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths}
    return result


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[1] / "src/data/research.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(export_data(), indent=2) + "\n")
    print("Exported verified synthetic research; no credentials or network accessed.")
