# EXP-001 — Synthetic FX stress baseline

## Scope and assumptions

Illustrative, fictional multinational AI firm. Cash receipts are positive, payments negative; existing forwards offset specific maturity-matched foreign legs. FX rates are hypothetical USD per foreign unit. Cash flows are assumed certain; USD compute obligations have no direct FX sensitivity and are not modeled. No forward points, collateral, fees, discounting, liquidity or forecast uncertainty. Compare additional hedge ratios of 0%, 50%, 75%, 100% applied separately to each residual currency/date exposure.

## Results

Run `python scenarios.py`. Gross exposure sums absolute USD-equivalent residuals without netting different dates. Worst loss is the largest negative aggregate USD change across the four fixed shocks.

| Additional hedge | Gross residual USD | Worst stress loss USD |
| --- | ---: | ---: |
| 0% | 22,550,000 | 2,182,000 |
| 50% | 11,275,000 | 1,091,000 |
| 75% | 5,637,500 | 545,500 |
| 100% | 0 | 0 |

Baseline loss in the USD-strengthening shock is $915,000; divergence shock is worse because EUR and GBP weaken and JPY strengthens. The June GBP payable offsets March GBP receivables in aggregate stress but remains a distinct settlement exposure.

## Interpretation and stopping rule

Four unit tests pass. This is a numerical feasibility baseline, not evidence of AI value or an optimal policy. A full hedge mechanically eliminates modeled spot sensitivity under these assumptions, so the next evaluation must introduce explicit constraints or costs and heterogeneous situations where selecting a hedge is nontrivial. Stop here before any LLM integration. Freeze a separate evaluation protocol before comparing models.
