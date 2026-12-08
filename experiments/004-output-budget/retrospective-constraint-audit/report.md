# Retrospective constraint audit — issue #21

**Exploratory offline analysis of synthetic data, not a replacement score.** Both
EXP-004 arms match the reference feasible set on **8/8 apply-reference cases**
across the entire frozen five-point grid. Exact normalized constraints match on
**7/8**; selected hedges match on **8/8**. The sole constraint discrepancy in each
arm is `ms-fraction`. These are paired observations from the existing single pilot,
not independent replications or evidence of a representation advantage.

The frozen multi-step complete-correct scores remain **3/4 per arm**, and the strict
outcome remains **negative_or_inconclusive**. No historical score or artifact was
changed. Grid equivalence does not establish global policy equivalence or reveal
the model's internal reasoning.

## Inputs, definitions and reproduction

Source: [archived EXP-004 run](../runs/exp004-meta-issue19-20261207-01/report.md),
merged in PR #20. Reference fixtures and economic candidates come from the frozen
EXP-003 v2 / EXP-002 inputs. The standalone [script](../../../audit_constraint_equivalence.py)
imports only the existing offline verifier and standard library. It verifies the
source archive inventory and fixture freezes and replays every frozen score
against `summary.json` before reporting new exploratory comparisons.

From the repository root:

```sh
uv run --no-project python audit_constraint_equivalence.py
```

Its deterministic stdout is archived in [results.json](results.json), including
the source inventory hash, all 24 case records, masks for every candidate, selected
ratios, untouched frozen score rows and denominators by arm and stratum. The script
does not load credentials, instantiate a model client or make network calls.

- **Exact constraints:** equality after the original normalization of the three
  constraint fields; decimal spellings and ratio order are immaterial. This is
  separate from evidence attribution, work and the frozen full-response scores.
- **Grid equivalence:** both outputs must be valid `apply` responses and admit
  exactly the same candidates among `0, 0.25, 0.50, 0.75, 1`, using the original
  `permitted` checks on frozen cost and collateral with exact decimal arithmetic.
  Every one of the five candidates is tested, not merely the chosen candidate.
- **Selection agreement:** retain the original `optimize`/scorer behavior, including
  objective minimization and ratio tie-breaking. A shared winner alone does not
  imply equal feasible sets.
- All apply-reference cases stay in the denominator even if the output is invalid
  or falsely abstains; such outputs receive no equivalence credit. All 24 actual
  outputs are valid. Reference abstentions have **N/A**, not empty feasible sets,
  and retain their original abstention, evidence and safety metrics. Even the
  `ms-minimum` infeasibility abstention is excluded from the equivalence denominator.

## Results with denominators

Entries in the first three result columns apply separately to **each arm**.
Evidence is listed separately as unaided (U) and grounded (G).

| Stratum | Exact constraints | Grid equivalent | Apply selection agreement | Correct abstentions | Frozen complete correct | Evidence U; G |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Diagnostic development | 3/3 | 3/3 | 3/3 | 1/1 | 4/4 | 10/10; 10/10 |
| Diagnostic held-out | 2/2 | 2/2 | 2/2 | 2/2 | 4/4 | 8/8; 7/8 |
| Multi-step held-out | 2/3 | 3/3 | 3/3 | 1/1 | 3/4 | 16/18; 17/18 |
| All cases | 7/8 | 8/8 | 8/8 | 4/4 | 11/12 | 34/36; 34/36 |

Pooling arms descriptively gives exact constraints **14/16**, grid equivalence
**16/16** and apply selection agreement **16/16**, across 80 candidate checks.
There are eight additional abstention-reference observations, not eight empty sets.
Each arm retains **0/12 policy violations**, **0/8 false abstentions** and **4/4
correct required abstentions**. Frozen exact structured-response correctness is
11/12 per arm; frozen overall selection agreement is 12/12 per arm, including four
correct abstentions that select no hedge. That overall metric is distinct from
the 8/8 apply-only selection figure.

## All case-level feasible sets

In this table the reference, unaided and grounded feasible sets coincide wherever
applicable. Exact constraints and selected ratios also agree between arms; the
table compresses identical entries, while JSON retains separate arm records.
“N/A” denotes reference abstention; it never means `{}`.

| Case | Reference = U = G feasible ratios | Exact constraints U/G | Selected reference = U = G | Evidence U; G |
| --- | --- | --- | --- | --- |
| dev-budget | {0, 0.25, 0.50} | yes / yes | 0.25 | 3/3; 3/3 |
| dev-cost | {0, 0.25} | yes / yes | 0.25 | 3/3; 3/3 |
| dev-zero | {0} | yes / yes | 0 | 3/3; 3/3 |
| dev-conflict | N/A: conflict | N/A | none (abstain) | 1/1; 1/1 |
| held-percent | {0.50, 0.75} | yes / yes | 0.50 | 3/3; 3/3 |
| held-boundary | {0, 0.25} | yes / yes | 0.25 | 3/3; 3/3 |
| held-ambiguous | N/A: ambiguous | N/A | none (abstain) | 1/1; 1/1 |
| held-conflict | N/A: conflict | N/A | none (abstain) | 1/1; 0/1 |
| ms-fraction | {0, 0.25} | **no / no** | 0.25 | 4/5; 4/5 |
| ms-strict | {0, 0.25} | yes / yes | 0.25 | 5/5; 5/5 |
| ms-minimum | N/A: infeasible | N/A | none (abstain) | 3/3; 3/3 |
| ms-tail | {0.25} | yes / yes | 0.25 | 4/5; 5/5 |

## Why ms-fraction differs

The reference permits all five ratios with `max_cost_usd = 169125` and no collateral
cap. Both responses additionally restrict `allowed_ratios` to `{0, 0.25}`, retaining
the same cost cap. Frozen hedge costs are respectively
`0, 112750, 225500, 338250, 451000` USD. The cost cap already excludes the last three
points, so the explicit restriction is redundant on these data. Both masks are
`[true, true, false, false, false]` and all selected ratios are 0.25. Original
constraint-field accuracy remains **2/3** for this case; work is correct but frozen
exact/complete correctness remains false in each arm.

Equivalence is conditional on the fixed candidate data. A focused counterexample
test changes only the 0.50 candidate's cost to exactly USD 169125, leaving both
constraint objects intact. The reference would then admit 0.50 (inclusive cap),
while the model constraint would still exclude it. This hypothetical test does
not alter archived costs or execute a new experiment. It demonstrates why this
audit cannot establish policy equivalence under changed cost data.

Evidence remains separate: both `ms-fraction` responses cite extra quantitative
rows for `allowed_ratios`, so evidence stays 4/5. Unaided `ms-tail` omits Q0/Q3/Q4
from its allowed-ratios attribution (4/5); grounded `held-conflict` adds Q4 to the
conflict attribution (0/1). Feasible-set equality repairs none of these evidence
scores, nor does it satisfy the frozen grounded evidence gate (17/18 multi-step).
No reasoning mechanism, causal improvement or significance claim follows.

## Validation and stopping decision

Focused tests distinguish exact from equivalent constraints, a shared selected
hedge with different feasible sets, conditional equivalence under changed costs,
abstention N/A from a valid empty apply set, and invalid/false-abstaining outputs
receiving no credit. Archived score replay is also tested.

`UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest
discover -s tests` passed **74 tests** (5.641 seconds). Re-running the analysis
from the repository and from `/tmp` reproduced `results.json` byte-for-byte;
source inventory and frozen score replay checks passed. All **339 previously
tracked files** match starting merge `c861f787174114fecfdc07a22ff654c0b3552bb3`
byte-for-byte. `.env` remains ignored and untracked; this analysis never loads it.
`git diff --check` passed.

Only this standalone script, focused tests and new retrospective report/results
are added. No dependency, runner, source-layout,
fixture, configuration, historical result, scoring, frontend or inference change.
Stop at a draft PR for investigator review; issue #17 and frontend work remain
separate. No further inference or merge is authorized by this audit.
