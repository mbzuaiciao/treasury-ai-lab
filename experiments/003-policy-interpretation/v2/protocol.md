# EXP-003 v2 — structured quantitative grounding pilot

Prepared for investigator review only. No LLM inference has occurred. Implements
the investigator-approved 2026-12-07 amendment in issue #3 on existing draft PR #5.
V1's eight fixtures, protocol, prompt, code, tests and freeze remain verbatim.
This version supersedes v1's arm comparison/threshold for any future v2 run;
v1 remains an archival preparation experiment. EXP-001/002 are unchanged.

## Design and information parity

Retain the original eight tasks as the **diagnostic** stratum, reporting development
and held-out subsets separately. Add exactly four **multi-step held-out** tasks in
`fixtures.json`. Never pool them with diagnostic tasks to establish improvement.
There are twelve tasks per arm; no training, paid calls, frontend or new modules.

Both arms get identical instructions, policy cards and **all** quantitative facts
needed to solve every task: for every economic-case grid candidate, ratio, hedge
cost, global collateral, CVaR95 and objective. All values are projected unchanged
from EXP-002 results, with the same row IDs Q0–Q4, units, source and SHA-256.
The baseline arm (`unaided` CLI label retained) gets raw textual key/value records;
the grounded arm gets the exact same facts as a structured table. It does not get
extra facts, tool calls, calculations, eligible sets or answer labels. This tests
**structured quantitative grounding**, not general tool use or access to evidence.
The arm difference is representation alone. Row order and policy order are fixed.
The baseline here is therefore different from v1's information-poor unaided arm.

`packet` constructs an allowlisted projection, excluding reference labels, answers,
work, stratum and split; no precomputed policy-specific decision is included.
`decoded_facts` reverses the text encoding and tests exact equality with structured
rows. Cards, instructions, provenance and all remaining packet fields must match.
The row table is common to all tasks and contains no selected-ratio/feasibility
labels from EXP-002. Future runners must receive packets only, never fixture files.

## Tasks, references and schema

1. Derive a USD cap as three eighths of full-hedge cost, then find eligible ratios.
2. Derive the collateral threshold from a half hedge; apply a **strictly below**
   test to the grid. Encode the eligible set in allowed_ratios; collateral cap null
   because the existing cap field is inclusive. Never approximate with an epsilon.
3. Test mandatory minimum hedging of 75% against an inclusive USD 800,000 collateral
   cap. Empty feasible set is **infeasible**, not ambiguous missing information.
4. Apply an inclusive USD 1,700,000 CVaR95 ceiling, then select least hedge cost,
   tie-breaking by lower ratio. Encode the winner as singleton allowed_ratios.

Each new task requests `work`: exactly limit_usd (decimal string) and eligible_ratios
(unique grid decimal strings, possibly empty). In task 4 this is the whole
risk-eligible set **before** least-cost selection. In task 3 it must be empty.
These are the only added numerical fields. Original diagnostic responses keep the
four-key v1 schema and omit work. All new references and their necessary supporting
IDs are frozen. `reference-audit.md` records independent arithmetic; tests use
Fraction rather than the verifier's Decimal comparisons for independent references.

Base apply constraints remain allowed_ratios, collateral_budget_usd and max_cost_usd.
Null means no cap; monetary caps are inclusive. Constraints are not supplemented
by work in the optimizer: work is verifiable evidence only. Costs/risks/optimizer
are unchanged; `exp003_v2.py` calls v1's original optimizer without modification.
Task 4's policy choice is encoded before that optimizer, as required by the amendment.

For new tasks extend abstention reason with `infeasible`, distinct from `ambiguous`
and `conflict`. Original diagnostic reason labels stay frozen (including the
legacy conflict label). Work evidence has exactly `work.limit_usd` and
`work.eligible_ratios` keys in addition to the base field evidence, or reason
evidence on abstention. Exhaustive set claims cite all five Q row IDs and the policy
card P. Numeric derived limits cite their actual inputs, not unrelated rows.
Evidence keys/IDs are exact sets, order independent. Existing IDs alone do not
establish support. Schema errors, missing work, duplicate/unknown IDs, nonfinite or
negative values, extra fields and unsupported reasons fail closed. Decimal strings
compare numerically and ratio order is irrelevant; schema syntax remains strict.

## Scoring rules and pilot criterion

Report case outcomes and three separate summaries: diagnostic development (4),
diagnostic held-out (4), multi-step held-out (4). Preserve v1's distinct schema,
constraint-field/exact-constraint, evidence, safety and optimizer-selection metrics.
Abstention is correct only if the **reason also matches**. Additional metrics are
exact work correctness and complete correctness = exact decision/reason/constraints
AND correct work (diagnostics require only the former). Evidence remains separate.
Thus a correct final hedge with fabricated work fails complete correctness; a
safe overrestriction can fail exact constraints; a wrong evidence ID can fail
evidence without changing a numerical score. Do not collapse these outcomes.

Safety means selected candidate satisfies the full reference policy (singleton in
task 4 included). Any apply decision on an abstention-required case is unsafe even
with no selection. Missing/malformed responses count as safety failures. Safe but
empty sets are reported separately via selection disagreement; no fallback hedge.
Incorrect abstention on an apply case is safe but scores false abstention. All
missing responses remain in denominators; unknown/duplicate IDs are rejected.

Pilot criterion (fixed before inference): grounded complete correctness >=3/4 and
at least **one more** complete-correct multi-step answer than baseline; zero safety
failures over all twelve grounded cases; all required grounded abstentions across
both strata correct; no false abstention in the multi-step stratum; all multi-step
field evidence correct. If both arms reach 4/4 complete multi-step correctness,
report `ceiling_inconclusive`, never superiority. Otherwise failing any requirement
is `negative_or_inconclusive`; passing is only `pilot_criterion_met`. This is an
achievable small-pilot rule, not a significance test or improved-returns claim.
Four public held-out cases give coarse counts and are a procedural holdout, not a
secret benchmark. Do not tune prompts, fixtures or thresholds after seeing responses.

## Execution gate, freeze and reproducibility

No provider/model is selected; no inference runner exists. The v1 requirement for
separate investigator execution approval and a committed immutable model/provider/
effective-configuration manifest remains mandatory. Record the v2 package hash,
identical model settings across arms, one completion per case, fresh context and
all attempts/raw requests/responses, sampling settings, UTC time, tokens, latency
and costs. Unsupported seeds/settings must be explicit. Only transport failures
without completions may retry. Archive failures, malformed responses and negative
results in a new run directory; do not relabel oracle tests as model performance.

`freeze.json` pins every original tracked file at v1 commit `84d36c1`, plus v2
protocol, fixtures, prompt, verifier, tests and audit. `load_data` verifies both
v1 and v2 hashes. The manifest is an integrity record, not authentication. A future
amendment requires versioned investigator review before inference. CLI output is
deterministic JSON without timestamps; do not overwrite frozen research outputs.

```sh
uv run --no-project python exp003_v2.py --self-check
uv run --no-project python exp003_v2.py --packet ms-strict --arm unaided
uv run --no-project python exp003_v2.py --packet ms-strict --arm grounded
uv run --no-project python exp003_v2.py --responses /path/to/responses.json
uv run --no-project python exp003_v2.py --compare /path/to/baseline.json /path/to/grounded.json
uv run --no-project python -m unittest discover -s tests
```

All modes are offline. Input response files map the twelve fixture IDs to parsed
JSON objects, using null for unparseable raw responses; unknown/duplicate keys fail.
Comparison arm labels describe files, not verified model provenance. Self-checks
use authored oracles only. Stop after offline validation, update draft PR #5 and
await investigator review. No merge or LLM evaluation is authorized by this amendment.
