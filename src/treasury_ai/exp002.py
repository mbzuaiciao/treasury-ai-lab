"""EXP-002: deterministic synthetic FX grid search; no external services."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path

from treasury_ai.scenarios import CASHFLOWS, FORWARDS, RATES
from treasury_ai.treasury import exposure, stress_usd

DIRECTORY = Path(__file__).resolve().parents[2] / "experiments/002-constrained-fx"
ZERO = D(0)


def weighted_cvar(losses, probabilities, confidence=D("0.95")):
    """Mean of the worst (1-confidence) mass, splitting boundary atoms."""
    confidence = D(confidence)
    losses, probabilities = list(map(D, losses)), list(map(D, probabilities))
    if not losses or len(losses) != len(probabilities):
        raise ValueError("losses and probabilities must be nonempty and aligned")
    if (any(not p.is_finite() or p < 0 for p in probabilities)
            or sum(probabilities) != 1
            or any(not loss.is_finite() for loss in losses)
            or not confidence.is_finite() or not 0 <= confidence < 1):
        raise ValueError("finite losses, normalized probabilities and 0<=confidence<1 required")
    tail = remaining = 1 - confidence
    total = ZERO
    for loss, probability in sorted(zip(losses, probabilities), reverse=True):
        mass = min(remaining, probability)
        total += mass * loss
        remaining -= mass
        if remaining == 0:
            break
    return total / tail


def new_hedges(forecast, ratio):
    ratio = D(ratio)
    if not ratio.is_finite() or not 0 <= ratio <= 1:
        raise ValueError("ratio must be between zero and one")
    return {key: -ratio * amount for key, amount in forecast.items()}


def scenario_loss(cashflows, forwards, hedges, rates, scenario):
    """Signed USD loss against realized cash flows settled at benchmark K."""
    actual = [dict(row, amount=D(str(row["amount"])) * D(scenario["flow_multiplier"]))
              for row in cashflows]
    remaining = exposure(actual, forwards)
    for key, amount in hedges.items():
        remaining[key] = remaining.get(key, ZERO) + amount
    return -stress_usd(remaining, rates, scenario["shocks"])


def hedge_resources(hedges, rates, unit_costs, collateral_fraction):
    notional = sum((abs(amount) * D(rates[currency])
                    for (currency, date), amount in hedges.items()), ZERO)
    cost = sum((abs(amount) * D(unit_costs[currency])
                for (currency, date), amount in hedges.items()), ZERO)
    return notional, cost, notional * D(collateral_fraction)


def select_candidate(candidates):
    feasible = [row for row in candidates if row["feasible"]]
    if not feasible:
        raise ValueError("no feasible grid candidate")
    return min(feasible, key=lambda row: (row["objective_usd"], row["ratio"]))


def evaluate(fixture):
    forecast = exposure(CASHFLOWS, FORWARDS)
    cases = []
    for case in fixture["cases"]:
        scenarios = fixture["control_scenarios"] if case["control"] else fixture["scenarios"]
        probabilities = [D(s["probability"]) for s in scenarios]
        costs = ({currency: "0" for currency in RATES} if case["control"]
                 else fixture["cost_usd_per_foreign_unit"])
        budget = None if case["budget_usd"] is None else D(case["budget_usd"])
        candidates = []
        for ratio in fixture["ratios"]:
            hedges = new_hedges(forecast, ratio)
            losses = [scenario_loss(CASHFLOWS, FORWARDS, hedges, RATES, s)
                      for s in scenarios]
            cvar = weighted_cvar(losses, probabilities, D(fixture["confidence"]))
            expected = sum((p * loss for p, loss in zip(probabilities, losses)), ZERO)
            notional, cost, collateral = hedge_resources(
                hedges, RATES, costs, fixture["collateral_fraction"])
            feasible = budget is None or collateral <= budget
            candidates.append({
                "ratio": D(ratio), "new_notional_usd": notional,
                "hedge_cost_usd": cost, "collateral_usd": collateral,
                "feasible": feasible,
                "policy_reason": "within budget" if feasible else "collateral exceeds budget",
                "scenario_losses_usd": {s["name"]: loss for s, loss in zip(scenarios, losses)},
                "expected_signed_loss_usd": expected, "cvar95_usd": cvar,
                "objective_usd": expected + D(fixture["risk_aversion"]) * cvar + cost,
            })
        winner = select_candidate(candidates)
        cases.append({"name": case["name"], "budget_usd": budget,
                      "scenarios": scenarios, "selected_ratio": winner["ratio"],
                      "candidates": candidates})
    economic = next(c for c in cases if c["name"] == "economic")
    control = next(c for c in cases if c["name"] == "certain_costless_unconstrained")
    best = select_candidate(economic["candidates"])
    endpoints = [c for c in economic["candidates"] if c["ratio"] in (0, 1)]
    reproduced = (0 < best["ratio"] < 1 and all(c["feasible"] for c in endpoints)
                  and all(best["objective_usd"] < c["objective_usd"] for c in endpoints)
                  and control["selected_ratio"] == 1
                  and all(loss == 0 for loss in control["candidates"][-1]["scenario_losses_usd"].values()))
    return {"experiment": "EXP-002", "synthetic": True,
            "units": "USD except ratios, probabilities and foreign bucket amounts",
            "forecast_net_buckets": [
                {"currency": currency, "date": date, "amount_foreign": amount}
                for (currency, date), amount in sorted(forecast.items())],
            "cases": cases, "partial_hedge_reproduced": reproduced,
            "decision": "stop for investigator review"}


def decimal_json(value):
    if isinstance(value, D):
        return format(value, "f") if value else "0"
    raise TypeError(type(value).__name__)


def render_report(results):
    lines = ["# EXP-002 — Constrained FX hedging under uncertainty", "",
             "Synthetic, illustrative inputs only. No live data, trading or model calls.", "",
             "## Assumptions and reproducibility", "",
             "The pre-evaluation fixture and equations are frozen in [protocol.md](protocol.md) "
             "and [fixture.json](fixture.json). Forecast cash flows, existing forwards and "
             "benchmark rates come unchanged from EXP-001's `scenarios.py`. Actual flows vary "
             "jointly with FX; fixed-rate settlement of actual flows defines the benchmark. "
             "Losses are signed, and gains stay negative. All table amounts are USD.", "",
             "Run from the repository root: `uv run --no-project python exp002.py`.",
             "Validation: `uv run --no-project python -m unittest discover -s tests`.", "",
             f"Fixture SHA-256: `{results['fixture_sha256']}`.",
             f"Protocol SHA-256: `{results['protocol_sha256']}`.", "",
             "The objective is expected signed FX loss + 0.5 × CVaR95 + new hedge cost. "
             "CVaR uses fractional worst-5% probability mass. Costs are 2% of new gross "
             "benchmark notional; collateral is 5%. Both are additive across separate "
             "currency/date buckets. Exact ties favor the lower ratio. Full hedge means "
             "100% of forecast net exposure after existing forwards, not realized flows.", ""]
    for case in results["cases"]:
        lines += [f"## {case['name']}", "",
                  f"Collateral budget USD: {case['budget_usd'] if case['budget_usd'] is not None else 'unconstrained'}. "
                  f"Selected ratio: {case['selected_ratio']}.", "",
                  "| Ratio | Expected loss | CVaR95 | Cost | Collateral | Feasible | Objective |",
                  "| --- | ---: | ---: | ---: | ---: | --- | ---: |"]
        for row in case["candidates"]:
            lines.append("| " + " | ".join(str(row[key]) if key in ("ratio", "feasible")
                         else f"{row[key]:,.2f}" for key in
                         ("ratio", "expected_signed_loss_usd", "cvar95_usd", "hedge_cost_usd",
                          "collateral_usd", "feasible", "objective_usd")) + " |")
        lines += ["", "Scenario probabilities and each candidate's signed scenario losses "
                  "are preserved in [results.json](results.json).", ""]
    outcome = ("The frozen partial-hedge case was reproduced. Full hedge is feasible but "
               "economically inferior in the economic case. The control selects full hedge "
               "and eliminates modeled FX loss." if results["partial_hedge_reproduced"] else
               "Negative result: the frozen partial-hedge acceptance condition was not reproduced. "
               "Preserve this outcome; do not tune the fixture.")
    lines += ["## Decision and limitations", "", outcome, "",
              "Cash-flow cancellations leave binding forward positions, so more hedging can "
              "increase tail loss. The constrained case also shows the full-hedge outcome "
              "even though its collateral exceeds the budget. Selection excludes infeasible candidates.", "",
              "This is one small shared-ratio grid with subjective probabilities, common flow "
              "multipliers, illustrative costs and a static collateral proxy. It omits forward "
              "points, discounting, timing of margin calls and counterparty risk. It does not "
              "establish a market-optimal hedge or AI value. No extra modules were evaluated.", "",
              "Stopping rule reached: stop for investigator review of issue #1. No LLM or "
              "frontend evaluation and no merge are authorized by this result.", ""]
    return "\n".join(lines)


def main():
    fixture_bytes = (DIRECTORY / "fixture.json").read_bytes()
    results = evaluate(json.loads(fixture_bytes))
    results["fixture_sha256"] = hashlib.sha256(fixture_bytes).hexdigest()
    results["protocol_sha256"] = hashlib.sha256((DIRECTORY / "protocol.md").read_bytes()).hexdigest()
    (DIRECTORY / "results.json").write_text(
        json.dumps(results, default=decimal_json, indent=2) + "\n")
    (DIRECTORY / "report.md").write_text(render_report(results))
    print(json.dumps({"partial_hedge_reproduced": results["partial_hedge_reproduced"],
                      "selected_ratios": {c["name"]: str(c["selected_ratio"]) for c in results["cases"]}}))


if __name__ == "__main__":
    main()
