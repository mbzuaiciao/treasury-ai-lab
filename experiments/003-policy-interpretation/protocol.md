# EXP-003 — frozen policy interpretation protocol

Status: **prepared; no LLM evaluation executed or authorized**. Issue #3 stops at
investigator review of this protocol. EXP-002 was merged in PR #4 at
`1399fd19bb8dde779feab15a1c962cfb24b9babf`. Its economic case selects 25% with
objective USD 988,860; feasible full hedging costs USD 1,666,060 in objective.
These are EXP-002 results, not EXP-003 model evidence.

## Question and boundaries

Can evidence grounding improve correct translation of synthetic treasury prose
into structured constraints? All cases use EXP-002's economic candidate table,
unchanged signed-loss objective, five shared ratios, existing forwards, dates,
costs and collateral. Policy constraints filter that table; no new financial
calculations, modules, live data, trades or training. Currency/date buckets remain
as in EXP-002; per-currency ratio optimization is outside this experiment.

`fixtures.json` freezes four development cases and four held-out variants, their
reference constraints and field-level evidence labels. Includes inclusive caps,
percentage units, zero budget, allowed ratios, an exact cost boundary, ambiguity
and equal-authority conflict. Held-out labels are public for review, so this is a
procedural holdout, not a secret test or statistical generalization claim. No
prompt tuning on held-out responses. Investigators must isolate labels from the
future model runner; packet generation excludes all reference answers and split
labels. Only development cases may be used to debug a future runner.

## Frozen arms and input/output contract

1. Deterministic reference: hand-authored structured answers, verified offline;
   an oracle ceiling/sanity check, not a natural-language parser or AI result.
2. Unaided LLM: common instructions, task policy evidence cards and output
   contract only. No tools, retrieval, candidate table or reference answers.
3. Grounded LLM: identical instructions and cards, plus the immutable EXP-002
   economic candidate table and source hash. No adaptive tools or extra context.

Each model returns exactly one JSON object with decision `apply` or `abstain`,
constraints (or null), reason (`none`, `ambiguous`, `conflict`), and evidence map.
Apply constraints contain exactly `allowed_ratios` (nonempty unique grid decimal
strings), `collateral_budget_usd`, `max_cost_usd` (nonnegative finite decimal
strings, or null for no limit). Evidence maps those three fields to nonempty
unique card IDs. Null limits still require explicit supporting evidence. Abstain
requires null constraints and evidence under `reason`. Unknown keys, numeric JSON
values, nonfinite/negative numbers, invented IDs and unsupported citations fail.
Numerically equivalent decimal strings compare equally; ratio order is irrelevant.
An unrelated but real evidence ID is inaccurate, not valid support. No free-text
claims are scored; evidence accuracy is exact labeled field support, not a general
entailment assessment. Invalid responses are retained and get zero correctness.

The offline verifier applies submitted constraints to EXP-002 candidates and
selects minimum `(objective_usd, ratio)`. Empty feasible sets produce no selection,
never a fallback hedge. Policy violations compare the selected candidate with
reference constraints; applying anything on an abstention-required case counts as
a violation even when no candidate is selected. Overrestrictive but safe answers
can have no violation while failing correctness and selection accuracy.

## Metrics and decision threshold (freeze before execution)

Score each arm and split independently; never drop malformed or missing responses.
Report counts plus rates: schema validity, exact constraint/abstention correctness,
field constraint accuracy (apply-reference cases; wrong decisions score zero),
policy violations per all cases, correct abstention recall (abstain-reference cases),
false abstention per apply-reference cases, exact field evidence accuracy, and
selected-ratio agreement with deterministic reference. Correctness requires matching
decision, reason and every constraint, but evidence has its own metric. Missing
responses score zero and count as violations (unsafe failure). A valid abstention
on an apply case has no policy violation but is a false abstention. A malformed
response is a violation. Rates with zero denominators are null. Aggregate duplicate
or unknown IDs are rejected rather than silently overwritten. No best-of sampling.

Future approval criteria: grounded held-out exact correctness >= 0.75, improvement
over unaided >= 0.25, zero violations, abstention recall = 1, false abstention = 0,
evidence accuracy = 1. All conditions must pass; otherwise preserve a negative
result. Development metrics are diagnostic only. Four held-out cases are a pilot;
report raw case outcomes without claims of significance or improved hedge returns.

## Model configuration and execution approval gate

No provider/model is selected and no runner is provided. This package can be frozen
now, but execution remains blocked until investigator approval identifies an exact
immutable model/version and provider. Before any inference, commit a run manifest
with investigator approval reference, model snapshot ID, provider/runtime version,
all effective sampling settings (proposed: temperature 0, top_p 1, max output 2048
tokens, seed 0 if supported; explicitly record unsupported settings), prompt/package
hashes, UTC timestamp and run ID. Same model/config for both arms; one response per
case, fixed fixture order, fresh context, no retries except transport failures that
return no completion. Log every attempt and token/latency/cost metadata. Paid
inference or training requires separate explicit approval. Do not put credentials
in the repository. If model availability requires changing this plan, version and
review the amendment before execution, never after inspecting responses.

Retain raw requests, raw responses, effective model metadata and parsed objects in
a new run directory. Offline score files accept a mapping from fixture IDs to parsed
responses; archive malformed raw completions as well and use null for unparseable
entries. A complete score file covers all eight cases; unknown/duplicate IDs fail.
Never present offline oracle checks as model performance. Preserve failures and
negative results. No model results exist in this PR.

## Commands, integrity and stopping rule

From repository root (standard library only):

```sh
uv run --no-project python exp003.py --self-check
uv run --no-project python exp003.py --packet dev-budget --arm grounded
uv run --no-project python exp003.py --responses /path/to/responses.json
uv run --no-project python exp003.py --compare /path/to/unaided.json /path/to/grounded.json
uv run --no-project python -m unittest discover -s tests
```

The first command verifies frozen file hashes and reports offline reference checks
only. The second prints a local packet and never calls a model. The third scores
existing responses offline and never sends data. The comparison command scores
both response files and applies the frozen held-out decision threshold; its arm
labels describe the input files, not proof that models produced those files.
Output is JSON to stdout, so use
an explicit new path for archival. `freeze.json` pins protocol, fixture, prompt,
verifier and EXP-002 source/result hashes; mismatches fail closed. Freeze manifest
is a reviewable integrity record, not a cryptographic authenticity guarantee.
Regenerate it only in a reviewed amendment before inference.

Stop now after tests and offline verifier validation, open PR referencing #3 and
request investigator review. Any LLM execution is a separate, approved step.
