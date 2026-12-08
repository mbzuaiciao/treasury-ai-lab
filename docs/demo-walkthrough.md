# Three-minute treasury research demo

Start the [local showcase](../README.md#run-the-showcase-locally). All displayed
inputs are synthetic and every model answer is archived; there is no live AI,
bank connection or trading. The demo selects frozen data and does not execute an
experiment.

**0:00–0:35 · Exposure.** Introduce the question: can AI interpret treasury policy
reliably when numerical facts come from a deterministic engine? Starting gross
exposure is $22.55M. Filter GBP and show that receipts and payments retain separate
settlement dates and signed foreign units. [EXP-001 evidence](../experiments/001-fx-stress.md).

**0:35–1:15 · Compare.** In “Economic trade-off,” inspect 25%: cost $112,750,
collateral $281,875, CVaR95 $1,636,500, objective $988,860. CVaR95 averages the worst
5% of modeled losses by probability. Read the USD axis and expand the exact table.
Select “Certain, costless control”: its axis reaches zero and full hedge wins.
This difference comes from frozen assumptions, not an AI recommendation.
[EXP-002 evidence and limitations](../experiments/002-constrained-fx/report.md).

**1:15–2:00 · Interpret.** Select “Fractional cost limit” and switch between unaided
and grounded. The baseline uses text records and grounded uses structured rows;
both receive the same financial facts. Expand the archived response and
intermediate work. Both choose 25%, yet fail frozen complete correctness because
their allowed-ratio constraint differs from the reference. Complete correctness
checks exact constraints or abstention reasons and required intermediate work;
evidence attribution and safety violations remain separate. Select “Infeasible
minimum hedge” to show why an abstention has null constraints, rather than an empty
feasible set. [EXP-004 archived scores](../experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01/summary.json)
and [frozen criteria](../experiments/003-policy-interpretation/v2/protocol.md).

**2:00–2:35 · Verify.** In the retrospective audit, compare all five ratios. Both
answers allow only 0% and 25%; the reference cost cap happens to admit exactly
those ratios on this grid. Toggle “Hypothetical costs”: lowering only the 50%
candidate cost to the cap exposes different feasible sets. This is a labeled,
precomputed illustration, not a new result or replacement score. Restore frozen
costs. [Canonical audit](../experiments/004-output-budget/retrospective-constraint-audit/report.md).

**2:35–3:00 · Findings.** EXP-003 had 5/24 truncated responses; EXP-004 had 0/24.
The strict outcome stays negative or inconclusive. One temporal follow-up and a
single synthetic portfolio cannot establish a causal effect or AI advantage. Close
with the need for human review and the preserved failures.
[EXP-003 report](../experiments/003-policy-interpretation/runs/exp003-meta-issue14-20261207-01/report.md),
[EXP-004 report](../experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01/report.md).
