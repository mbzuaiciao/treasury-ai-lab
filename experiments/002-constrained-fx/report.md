# EXP-002 — Constrained FX hedging under uncertainty

Synthetic, illustrative inputs only. No live data, trading or model calls.

## Assumptions and reproducibility

The pre-evaluation fixture and equations are frozen in [protocol.md](protocol.md) and [fixture.json](fixture.json). Forecast cash flows, existing forwards and benchmark rates come unchanged from EXP-001's `scenarios.py`. Actual flows vary jointly with FX; fixed-rate settlement of actual flows defines the benchmark. Losses are signed, and gains stay negative. All table amounts are USD.

Run from the repository root: `uv run --no-project python exp002.py`.
Validation: `uv run --no-project python -m unittest discover -s tests`.

Fixture SHA-256: `3e36cc23fbbc01f04a4145ddd582080e4b9dd655099bcfeb572193ca33c56609`.
Protocol SHA-256: `ac696370a015e6cc9c6afc525182de2c0c26ac47a2539849627476b5039e0d2d`.

The objective is expected signed FX loss + 0.5 × CVaR95 + new hedge cost. CVaR uses fractional worst-5% probability mass. Costs are 2% of new gross benchmark notional; collateral is 5%. Both are additive across separate currency/date buckets. Exact ties favor the lower ratio. Full hedge means 100% of forecast net exposure after existing forwards, not realized flows.

## constrained

Collateral budget USD: 800000. Selected ratio: 0.25.

| Ratio | Expected loss | CVaR95 | Cost | Collateral | Feasible | Objective |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 0 | 57,860.00 | 2,182,000.00 | 0.00 | 0.00 | True | 1,148,860.00 |
| 0.25 | 57,860.00 | 1,636,500.00 | 112,750.00 | 281,875.00 | True | 988,860.00 |
| 0.50 | 57,860.00 | 1,659,800.00 | 225,500.00 | 563,750.00 | True | 1,113,260.00 |
| 0.75 | 57,860.00 | 1,987,100.00 | 338,250.00 | 845,625.00 | False | 1,389,660.00 |
| 1 | 57,860.00 | 2,314,400.00 | 451,000.00 | 1,127,500.00 | False | 1,666,060.00 |

Scenario probabilities and each candidate's signed scenario losses are preserved in [results.json](results.json).

## economic

Collateral budget USD: 2000000. Selected ratio: 0.25.

| Ratio | Expected loss | CVaR95 | Cost | Collateral | Feasible | Objective |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 0 | 57,860.00 | 2,182,000.00 | 0.00 | 0.00 | True | 1,148,860.00 |
| 0.25 | 57,860.00 | 1,636,500.00 | 112,750.00 | 281,875.00 | True | 988,860.00 |
| 0.50 | 57,860.00 | 1,659,800.00 | 225,500.00 | 563,750.00 | True | 1,113,260.00 |
| 0.75 | 57,860.00 | 1,987,100.00 | 338,250.00 | 845,625.00 | True | 1,389,660.00 |
| 1 | 57,860.00 | 2,314,400.00 | 451,000.00 | 1,127,500.00 | True | 1,666,060.00 |

Scenario probabilities and each candidate's signed scenario losses are preserved in [results.json](results.json).

## certain_costless_unconstrained

Collateral budget USD: unconstrained. Selected ratio: 1.

| Ratio | Expected loss | CVaR95 | Cost | Collateral | Feasible | Objective |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 0 | 0.00 | 2,182,000.00 | 0.00 | 0.00 | True | 1,091,000.00 |
| 0.25 | 0.00 | 1,636,500.00 | 0.00 | 281,875.00 | True | 818,250.00 |
| 0.50 | 0.00 | 1,091,000.00 | 0.00 | 563,750.00 | True | 545,500.00 |
| 0.75 | 0.00 | 545,500.00 | 0.00 | 845,625.00 | True | 272,750.00 |
| 1 | 0.00 | 0.00 | 0.00 | 1,127,500.00 | True | 0.00 |

Scenario probabilities and each candidate's signed scenario losses are preserved in [results.json](results.json).

## Decision and limitations

The frozen partial-hedge case was reproduced. Full hedge is feasible but economically inferior in the economic case. The control selects full hedge and eliminates modeled FX loss.

Cash-flow cancellations leave binding forward positions, so more hedging can increase tail loss. The constrained case also shows the full-hedge outcome even though its collateral exceeds the budget. Selection excludes infeasible candidates.

This is one small shared-ratio grid with subjective probabilities, common flow multipliers, illustrative costs and a static collateral proxy. It omits forward points, discounting, timing of margin calls and counterparty risk. It does not establish a market-optimal hedge or AI value. No extra modules were evaluated.

Stopping rule reached: stop for investigator review of issue #1. No LLM or frontend evaluation and no merge are authorized by this result.
