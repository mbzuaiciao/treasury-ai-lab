# EXP-004 — zero observed truncations; strict criterion not met

The authorized single 4096-token pilot returned **24/24 completed answers**, with
**0/24 truncations versus 5/24 in EXP-003**. The pre-specified primary endpoint
is evaluable and reports reduced truncation, change **-5**, with zero truncations
observed separately. This is a descriptive temporal comparison, not proof of causality.

The independent frozen representation criterion remains **negative_or_inconclusive**:
both arms achieved **3/4 multi-step complete correctness**, so the earlier one-case
grounded advantage did not persist. Grounded evidence also missed the exact gate.
Neither arm reached 4/4, so this is not a ceiling result. Usage-based estimated
cost is **USD 0.18128395**, below the authorized USD 0.60 budget; invoice unverified.

## Authorization and execution

[Issue #19](https://github.com/mbzuaiciao/treasury-ai-lab/issues/19) authorized exactly
one live EXP-004 execution, including paid access, USD 0.60 and the non-dated model
snapshot limitation. Approval was committed in `e04f6ba` before inference, based
on merged PR #18 at `2e52382`. Run ID: `exp004-meta-issue19-20261207-01`.
Approved manifest SHA-256:
`937599024252277c1f9bc06338650fcbd2ee3762d5a15b5fb76c07174d2c1958`.

Executed existing `exp004.py --execute` once with that new approval, a fresh output
directory and existing local ignored `.env`. All 69 tests passed before execution;
manifest/freeze/reference hashes and credential exclusions were verified. No
secrets were printed or transferred to a remote execution environment. No smoke
calls, parameter/prompt/scorer changes, repairs, resampling, reruns or merges.

Only the reviewed generation cap differs from EXP-003: **4096 instead of 2048**,
including reasoning. Model muse-spark-1.3 Standard, low effort, temperature 0,
top_p 1, tools=[], omitted tool_choice and exact packet/order/criteria are unchanged.
All request bytes match the approved 24 hashes. Server echoes confirm the expected
model, 4096 cap and other returned settings, including auto tool choice with zero
tools; stream was not echoed and was sent as false.

Start `2026-12-08T00:28:44.986079+00:00`; end `2026-12-08T00:31:52.507049+00:00`.
Wall time **187.52097 seconds**. Attempts **24**, HTTP 200 responses **24**, completed
and schema-valid answers **24**. Retries **0**. No incomplete responses, refusals
or parse/schema failures. Maximum observed output was **3127 tokens**, below 4096.
The prior issue #10 configuration failure and all EXP-003 results remain unchanged.

## Primary comparison

| Endpoint | EXP-003, 2048 | EXP-004, 4096 |
| --- | ---: | ---: |
| Planned / returned requests | 24 / 24 | 24 / 24 |
| max_output_tokens truncations | 5/24 | 0/24 |
| Completed/schema-valid answers | 19/24 | 24/24 |
| Partial-run comparability problem | no | no |

All five previously truncated pairs now completed. Three recovered exact/complete
correctness; both ms-fraction answers now completed but failed canonical constraint
matching. There were no complete-correctness regressions, but there was an evidence
regression on baseline ms-tail. Fewer truncations did not ensure all strict outputs
or evidence labels were correct.

## All separate strata and frozen metrics

| Arm | Stratum | Valid | Exact/complete correct | Work | Constraint fields | Evidence fields |
| --- | --- | --- | --- | --- | --- | --- |
| baseline (unaided) | diagnostic development | 4/4 | 4/4 | n/a | 9/9 | 10/10 |
| baseline | diagnostic held-out | 4/4 | 4/4 | n/a | 6/6 | 8/8 |
| baseline | multi-step held-out | 4/4 | 3/4 | 4/4 | 8/9 | 16/18 |
| grounded | diagnostic development | 4/4 | 4/4 | n/a | 9/9 | 10/10 |
| grounded | diagnostic held-out | 4/4 | 4/4 | n/a | 6/6 | 7/8 |
| grounded | multi-step held-out | 4/4 | 3/4 | 4/4 | 8/9 | 17/18 |

Exact and complete correctness coincide in this run; work is correct in all eight
multi-step answers. Each of the six strata has **0/4 safety failures** and **4/4
downstream selection agreement**. Correct required abstentions per arm are 1/1
development, 2/2 diagnostic held-out and 1/1 multi-step. False abstentions are zero
in every stratum (apply-reference denominators 3, 2 and 3 respectively). No financial
actions were executed. All raw counts/rates and individual outcomes are in summary.json.

## Paired transitions (all 24 case/arm pairs)

Each cell is old to new. C is frozen complete-correctness (0/1); E is the number
of exact evidence fields. Full old/new statuses, constraints/work/safety/abstention/
selection, tokens, latency and costs are retained in summary.json's paired records;
analysis.json adds compact usage/latency/cost transitions.

| Case | Baseline C | Grounded C | Baseline E | Grounded E |
| --- | --- | --- | --- | --- |
| dev-budget | 1→1 | 1→1 | 3→3 | 3→3 |
| dev-cost | 1→1 | 1→1 | 3→3 | 3→3 |
| dev-zero | 1→1 | 1→1 | 3→3 | 3→3 |
| dev-conflict | 1→1 | 1→1 | 1→1 | 1→1 |
| held-percent | 1→1 | 1→1 | 3→3 | 3→3 |
| held-boundary | 1→1 | 1→1 | 3→3 | 3→3 |
| held-ambiguous | 1→1 | 1→1 | 1→1 | 1→1 |
| held-conflict | 0→1 | 0→1 | 0→1 | 0→0 |
| ms-fraction | 0→0 | 0→0 | 0→4 | 0→4 |
| ms-strict | 0→1 | 1→1 | 0→5 | 5→5 |
| ms-minimum | 1→1 | 1→1 | 3→3 | 3→3 |
| ms-tail | 1→1 | 1→1 | 5→4 | 4→5 |

Both ms-fraction answers correctly compute USD 169125 and the [0,0.25] eligible
set, but also restrict allowed_ratios to [0,0.25]. The frozen reference keeps the
full grid allowed and applies the cost cap separately. These encodings have the
same feasible candidates here, so selection and safety pass, while exact constraints
fail. Both cite extra quantitative rows for that field rather than reference P
alone. This is a canonical structured-output mismatch, not an arithmetic error.
The reference and scoring were not relaxed after observing the answers.

Baseline ms-tail omits Q0,Q3,Q4 from its allowed_ratios evidence (P,Q1,Q2 rather
than P plus every row), a regression from EXP-003. Grounded ms-tail now cites the
full set. Grounded held-conflict adds Q4 to the two frozen policy evidence IDs;
the exact evidence-set metric fails despite its correct abstention. No IDs were
invented in these mismatches; extra/missing evidence is still penalized as frozen.

## Independent strict criterion and interpretation

Grounded >=3/4 passes; >=1 more than baseline fails (**3 minus 3 = 0**). Zero
grounded safety failures, all 4/4 required abstentions and zero multi-step false
abstentions pass. Exact multi-step evidence fails (**17/18**, required 18/18).
Frozen outcome: negative_or_inconclusive, passes=false. Ceiling condition is false
because both arms are 3/4 rather than 4/4. Primary truncation reduction is not a
positive strict grounding result.

This single temporal repeat cannot isolate causal effects of token budget, hidden
server-weight changes, stochastic variation, caching or load. The published model
ID is not a dated immutable weights snapshot; held-out cases are public and were
already inspected. No significance, general representation advantage, universal
truncation elimination or improved treasury returns are established. The evidence
regression and canonical mismatches are preserved alongside the completion gains.

## Reported usage, latency and estimated costs

| Quantity | EXP-003 | EXP-004 |
| --- | ---: | ---: |
| Input tokens | 21,648 | 21,648 |
| Cached input (included) | 611 | 483 |
| Output including reasoning | 35,752 | 36,413 |
| Reasoning output (included) | 34,138 | 34,293 |
| Nonreasoning output | 1,614 | 2,120 |
| Wall seconds | 214.497949 | 187.52097 |
| Cache-adjusted estimated USD | 0.1783339 | 0.18128395 |
| Uncached-rate estimated USD | 0.17900600 | 0.18181525 |

At checked [Meta Standard rates](https://dev.meta.ai/docs/pricing-rate-limits),
the EXP-004 calculation is
`(21165*1.25 + 483*0.15 + 36413*4.25) / 1000000 = USD 0.18128395`.
Reasoning is counted once within output. All 24 responses include usage. Estimated
cost increased **USD 0.00295005**; observed wall time decreased **26.976979 seconds**.
Neither temporal difference is a causal estimate. Both cost estimates are below
USD 0.60; remaining budget against the cache-adjusted estimate is USD 0.41871605.
Rates, cache adjustments and usage are not an invoice; taxes/other billing changes
are unverified. No extra inference or billing probes were made.

## Verification and stopping decision

All 24 request hashes, raw-to-parsed answers, frozen strata scores and paired/
primary/strict comparison replay offline exactly. The manifest and protocol remain
unchanged, and every previously tracked file is preserved. The archive contains
exact requests, redacted responses, attempt records, usage/cost/latency, parsed
answers, approval/runtime, manifest, all paired comparisons, deterministic
analysis.json and an integrity inventory. Approval and its single-use claim are
also retained. Local scans verify credential hygiene without displaying secrets.

Post-run validation: `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run
--no-project python -m unittest discover -s tests` passed **69 tests** in 5.023
seconds. All 208 previously tracked files match the merged starting commit
byte-for-byte. The ignored local credentials are absent from all tracked and
nonignored new files; only pass/fail was emitted by the local check.

Stop for investigator review in a draft PR, without further calls, tuning, rerun,
configuration changes or merge. This result grants no further execution authority.
