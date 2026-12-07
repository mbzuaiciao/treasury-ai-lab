# EXP-002 frozen protocol

Synthetic research only. Frozen before the first evaluation; preserve this fixture,
protocol, EXP-001 and all negative results. No model evaluation, live data or trades.

Reuse the exact forecast cash flows, existing forwards and benchmark rates from
`scenarios.py`. Each currency/date bucket remains separate. Receipts and bought
foreign legs are positive; payments and sold foreign legs are negative.
`fixture.json` freezes probabilities, joint FX/flow states, costs and budgets.
Flow multipliers apply to every forecast cash-flow row, including payments;
existing forwards remain binding even when flows disappear.

For bucket b, forecast cash flow C, existing foreign forward leg F, benchmark
USD/foreign rate K, and common portfolio grid ratio h, new foreign leg H is
`-h * (C + F)`. Full hedge means h=1 of forecast net exposure after existing
forwards; no hedge means no **additional** forwards. Existing and new forwards
settle at K, with fixed USD legs `-F*K` and `-H*K`. No forward points or discounting.
Scenario actual cash flow A equals multiplier times C, and spot S=K*(1+shock).
The fixed-rate benchmark settles **actual** A at K. Thus signed FX loss is
`sum(A*K - ((A+F+H)*S - (F+H)*K))`, equivalently
`-sum((A+F+H)*(S-K))`. This isolates FX effects from the value of missing cash
flows, while retaining FX risk from overhedging. Gains are negative losses.

All monetary calculations use Decimal and USD. Expected loss is probability
weighted. 95% CVaR is the probability-weighted mean of the worst 5% signed
losses: sort descending and take fractional probability mass at the boundary.
Do not clamp gains or substitute a percentile for tail mean.
Objective: expected signed FX loss + 0.5 * CVaR95 + hedge cost.
Cost is sum of absolute **new** foreign legs times the currency-specific USD
cost per foreign unit (2% of benchmark notional). Existing costs are sunk.
Collateral is 5% of gross new benchmark USD notional across all dates/currencies;
this is a static illustrative global liquidity proxy, not a margin model.
Feasible means collateral <= budget (inclusive); null budget is unconstrained.
Cost is charged in the objective, not reserved again in the collateral budget.

Evaluate all five shared ratios; this is a deliberately small one-dimensional
grid, not independent bucket optimization. Report all outcomes, including
infeasible full hedges. Select feasible minimum `(objective, ratio)` so exact ties
favor less hedging. No intermediate rounding; JSON uses exact decimal strings.

The constrained and economic cases share identical states and costs, differing
only in budget. The control has certain flows, symmetric FX states, zero costs
and no budget. Acceptance requires a strictly partial feasible winner beating
both endpoints in the economic case, a feasible constrained decision, and full
hedge winning the control with zero FX loss. Tests cover signed maturity buckets,
flow surprise, fractional CVaR, costs, budget boundaries and infeasible exclusion.

Run `python exp002.py` to write deterministic `results.json` and `report.md` in
this directory; run `python -m unittest discover -s tests` for validation. If
Python is unavailable as `python`, use `uv run --no-project python ...` (no added
dependencies or project metadata). Repeat generation and compare bytes.
Stop after this frozen evaluation reproduces the partial-hedge case or records
a negative result. Do not tune fixtures after seeing results. Open a PR referencing
issue #1 with test output and stop for investigator review without merging.
