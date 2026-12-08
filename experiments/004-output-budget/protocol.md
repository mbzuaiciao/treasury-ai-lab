# EXP-004 frozen protocol — output-budget sensitivity

Prepared under issue #16 for investigator review only. **No EXP-004 model
inference is authorized or executed.** EXP-004 is a separate exploratory follow-up,
not a repair, replacement or retrospective re-score of EXP-003.

## Fixed foundation and sole request change

Use the completed issue #14 archive `exp003-meta-issue14-20261207-01`, merged in
PR #15 at `8881d905682aab24e7bee117e72e53a7fb0c915a`. Its baseline is 24 requests,
19 completed and five incomplete due to max_output_tokens. Multi-step complete
correctness was 2/4 unaided and 3/4 grounded; the strict outcome was
negative_or_inconclusive. Its outputs, failures and conclusions remain unchanged.

Change **only** max_output_tokens from 2048 to **4096**, counting reasoning plus
visible output. Retain Meta muse-spark-1.3 Standard, low reasoning, temperature 0,
top_p 1, tools=[], omitted tool_choice, endpoint, text format and every other
request parameter. Keep the exact 12 frozen cases and packets per arm, references,
prompts, fixed interleaved order, scoring code, evidence requirements, abstention,
safety and optimizer. Packets deliberately retain their original EXP-003 labels:
the new experiment ID is host-side metadata, not a change to model input.

One fresh-context completion per case per arm: **24** requests. No extra samples,
smoke calls, tuning, repair, resampling or provider/model swaps. Requests must
reconstruct the exact EXP-003 request hashes when only their token cap is reset
to 2048. Both arms retain identical facts with their frozen representation difference.

## Primary endpoint (pre-specified)

Let T be the count, across all 24 requests, of provider responses whose status is
incomplete and incomplete_details.reason is max_output_tokens. Report **T/24**,
T minus 5, and five minus T (reductions), against archived EXP-003's **5/24**.
Improvement means **T < 5**; unchanged means T=5; worsening means T>5. Report
**T=0 (zero observed truncations)** separately from merely reducing truncation.
This is a descriptive count, not a significance test or proof of causality.

A primary conclusion requires the single pilot to return all 24 HTTP 200 responses
with known completed/incomplete status and the expected model ID. If execution
aborts or responses are missing/unrecognized, primary comparability is false:
report partial counts and operational failure, never call missing cases reduced
truncation. Other incomplete reasons, refusals, schema/JSON failures and successful
completion counts are reported separately; fewer truncations alone is not better
answer quality. Mock checks have no evaluable scientific primary outcome.

## Secondary endpoints and paired comparison

Use the unchanged EXP-003 v2 verifier for exact decision/constraints, constraint
field accuracy, work/complete correctness, exact evidence fields, safety failures,
required/false abstention and downstream optimizer agreement. Keep diagnostic
development (4), diagnostic held-out (4) and multi-step held-out (4) separate per
arm; do not pool strata to establish representation superiority. Missing, invalid
or incomplete outputs remain failures under the original rules.

Report the **original strict pilot criterion independently** of the truncation
endpoint: grounded >=3/4 multi-step complete-correct and >=1 more than baseline;
zero grounded safety failures across twelve tasks; all required grounded
abstentions correct; zero multi-step false abstentions; all multi-step evidence
fields correct. Keep all exact thresholds and frozen comparison code unchanged.
If both arms reach 4/4 multi-step complete correctness, report ceiling_inconclusive
for the representation comparison, never superiority. Primary truncation reduction
may coexist with a strict negative result or ceiling.

Pair old/new results by (arm, fixture_id), retaining all 24 pairs. For every pair
report provider status/truncation/parse error, exact/complete correctness, evidence
field counts, safety/abstention/selection, actual input/cached/output/reasoning
tokens, latency and usage-based cost; missing new members stay explicitly missing.
Report regressions as well as recovered cases. Preserve raw outputs and no post-hoc
exclusions or relaxed evidence labels. Aggregate actual usage/cost and wall time
are secondary observations, not a new objective for the hedge optimizer.

## Resources and authorization

The manifest pins the unchanged Meta model version, both original source/hash
chains, original run integrity inventory, all 24 new hashes, this protocol and the
EXP-004 entry point. Its new manifest is not covered by any prior execution
approval; previous approvals are consumed. The transport, parser, secret loader,
redactor and scientific verifier are reused from the existing runner without edits.
The small EXP-004 coordinator gives the new run its own manifest and metadata.
No new provider framework, dependencies, infrastructure or treasury modules.

At 24*4096=98,304 output tokens and the existing text-input estimate, Standard
pricing gives approximately **USD 0.44969825**; a conservative byte-based input
allowance gives **USD 0.5396545**. Rates: uncached input 1.25/M, cached 0.15/M,
output including reasoning 4.25/M, checked 2026-12-07 at
[Meta pricing](https://dev.meta.ai/docs/pricing-rate-limits). No cache discounts,
taxes or billing adjustments assumed in cap estimates. These are planning
calculations, not measured EXP-004 usage or a hard billing cap. Propose a **new
USD 0.60 review budget**, requiring separate approval; the old USD 0.50 authorization
does not cover this experiment. Actual cost must include incomplete generations
and count reasoning once, within total output. No GPU is needed; latency is unknown.

After protocol review only, obtain and commit separate approval for EXP-004's exact
manifest/model/configuration, snapshot limitation, paid endpoint and single run
with a budget >=USD 0.60, a unique run ID and new output directory. Use the same
local ignored dotenv credentials only after approval; never expose them. Retain
UTC times, runtime, exact requests, redacted responses, attempts, usage and costs.
Only the existing verified pre-connect no-completion failure may retry once;
HTTP/config/access failure or ambiguous delivery stops without another trial.
Refusals/incomplete/bad outputs are retained and never repaired. No automatic resume.

## Limits, freeze and stopping rule

This repeat occurs at a different time against a version ID without a dated
immutable weights snapshot. Provider changes, stochastic variation, order/cache
effects and only one sample per pair preclude causal isolation of token budget
or a general representation advantage. The same public four held-out cases were
already inspected in EXP-003; this is an exploratory follow-up, not fresh hidden
validation. A reduction in truncation does not establish improved numerical ability,
safety or treasury returns. Do not claim significance from this one repeat.

Freeze manifest, protocol and verification before any inference. Offline commands:

```sh
uv run --no-project python exp004.py --dry-run --output /tmp/new-exp004-mock
uv run --no-project python -m unittest discover -s tests
```

Stop now after offline validation and a draft PR for investigator review. After
separate future approval, execute the one pilot, archive all results and paired
transitions, and stop even if both arms saturate or the result is negative. No
further tuning, rerun or merge is authorized by this preparation.
