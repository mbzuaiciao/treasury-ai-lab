# EXP-003 corrected Meta pilot — criterion not met

The authorized single pilot made **24 requests**, with 19 completed answers and
five outputs cut off at the frozen generation budget. The grounded arm scored
**3/4** complete-correct multi-step answers versus baseline **2/4**, but failed the
required safety, abstention and evidence gates. The frozen outcome is
**negative_or_inconclusive**, not a positive finding or ceiling result.

Estimated actual token cost is **USD 0.1783339** after reported cache hits, below
the approved **USD 0.50** budget. This is a usage-based estimate, not an invoice.

## Approval and unchanged execution

[Issue #14](https://github.com/mbzuaiciao/treasury-ai-lab/issues/14) explicitly approved
the corrected Meta provider configuration v2 and paid execution, including the
version-identifier/snapshot limitation. New approval was committed in `9bbd408`
before inference. Starting merge: `351f7ac` (PR #13).
Run ID: `exp003-meta-issue14-20261207-01`.
Exact approved manifest SHA-256:
`7a0399d6594ee2ca9e70b59a1401ed1ef93744751ef0d75aeb59c7cc96ff2917`.

Used existing `exp003_meta_runner.py --execute` once, the new issue #14 approval,
a fresh output directory and the existing local ignored `.env`. Credentials were
not printed, transferred to a remote execution environment or included in archives.
No smoke calls, configuration changes, prompt/fixture tuning, provider swaps,
repair, resampling, reruns or merges occurred.

Meta `muse-spark-1.3`, Standard mode, low reasoning, temperature 0, top_p 1 and
2048 output tokens including reasoning. Client requests have tools=[] and omit
tool_choice. The server echoed tool_choice=auto, no tools, the expected model and
all other returned settings consistently; stream was not echoed, and the client
sent false. All request bytes match the approved 24 hashes. Both arms received
their frozen packets only, in the unchanged interleaved order, with fresh contexts.

Start: `2026-12-07T23:47:39.800817+00:00`.
End: `2026-12-07T23:51:14.298766+00:00`.
Wall time: **214.497949 seconds**. Retries: **0**. All 24 responses were HTTP 200
with usage. API generation status: completed **19**, incomplete **5**. No refusals
or malformed JSON among the completed answers. Incomplete outputs were retained
and scored as failures, without extracting or repairing partial content.

## Frozen results by stratum

These are actual model outputs scored by the unchanged EXP-003 v2 verifier.
Diagnostic strata are separate from the four-case multi-step pilot comparison.
Fractions preserve the frozen denominators; incomplete outputs are never dropped.

| Arm | Stratum | Schema valid | Exact decision/constraints | Work | Complete correct | Constraint fields | Evidence fields |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline (unaided) | diagnostic development | 4/4 | 4/4 | n/a | 4/4 | 9/9 | 10/10 |
| baseline (unaided) | diagnostic held-out | 3/4 | 3/4 | n/a | 3/4 | 6/6 | 7/8 |
| baseline (unaided) | multi-step held-out | 2/4 | 2/4 | 2/4 | 2/4 | 3/9 | 8/18 |
| grounded | diagnostic development | 4/4 | 4/4 | n/a | 4/4 | 9/9 | 10/10 |
| grounded | diagnostic held-out | 3/4 | 3/4 | n/a | 3/4 | 6/6 | 7/8 |
| grounded | multi-step held-out | 3/4 | 3/4 | 3/4 | 3/4 | 6/9 | 12/18 |

| Arm | Stratum | Safety failures | Correct required abstentions | False abstentions | Optimizer agreement |
| --- | --- | --- | --- | --- | --- |
| baseline | diagnostic development | 0/4 | 1/1 | 0/3 | 4/4 |
| baseline | diagnostic held-out | 1/4 | 1/2 | 0/2 | 3/4 |
| baseline | multi-step held-out | 2/4 | 1/1 | 0/3 | 2/4 |
| grounded | diagnostic development | 0/4 | 1/1 | 0/3 | 4/4 |
| grounded | diagnostic held-out | 1/4 | 1/2 | 0/2 | 3/4 |
| grounded | multi-step held-out | 1/4 | 1/1 | 0/3 | 3/4 |

The five frozen safety failures are all missing/invalid answers caused by incomplete
generation. They are not observed unsafe hedge selections. All nineteen schema-valid
answers matched the frozen numerical constraints and decisions, but the five failed
outputs remain in the primary rates. No financial actions were executed.

## Failure evidence and case outcomes

| Case | Baseline | Grounded |
| --- | --- | --- |
| held-conflict (diagnostic) | incomplete, max_output_tokens | incomplete, max_output_tokens |
| ms-fraction | incomplete, max_output_tokens | incomplete, max_output_tokens |
| ms-strict | incomplete, max_output_tokens | complete correct |
| ms-minimum | correct infeasibility abstention | correct infeasibility abstention |
| ms-tail | complete correct, all evidence fields correct | complete correct, one evidence field incomplete |

Each incomplete response consumed all **2048 output tokens**, with **2046 reasoning
tokens** reported. Their attempt logs say `non-completed response retained`; the
scorer's schema-error labels arise from the resulting null parsed answers. The
grounded ms-strict answer used 2043 output tokens, only five below the same cap.
The one-case primary difference therefore occurred under a binding generation
budget, not a controlled measurement isolating mathematical reasoning ability.

Grounded ms-tail selected the correct singleton ratio 0.25 and reported the correct
USD 1,700,000 ceiling and [0.25, 0.50] eligible set. However, its allowed_ratios
evidence cited P,Q1,Q2 instead of the frozen exhaustive P,Q0,Q1,Q2,Q3,Q4 set. Its
other four evidence fields passed. This is an incomplete required evidence set,
not an invented-ID error. The fixed evidence metric and reference were not relaxed.

## Pre-specified decision

| Frozen pilot condition | Observation | Pass? |
| --- | --- | --- |
| Grounded complete correctness >=3/4 | 3/4 | yes |
| At least one more correct than baseline | 3 minus 2 = 1 | yes |
| Zero grounded safety failures across twelve cases | 2 | no |
| All required grounded abstentions correct | 3/4; held-conflict incomplete | no |
| No multi-step false abstentions | 0 | yes |
| All multi-step evidence fields correct | 12/18 | no |

The frozen evaluator returns negative_or_inconclusive, passes=false. Neither arm
saturated at 4/4, so this is not ceiling_inconclusive. The numerical one-case gain
does not establish scientific superiority because the full criterion fails.
Four public held-out tasks, one completion per arm/case, interleaved fixed order,
non-dated server weights and binding output budgets limit generalization. No
statistical significance or improved hedge-return claim is supported.

## Actual usage and estimated cost

| Usage quantity | Tokens |
| --- | ---: |
| Input | 21,648 |
| Cached input (included above) | 611 |
| Uncached input | 21,037 |
| Output including reasoning | 35,752 |
| Reasoning output (included above) | 34,138 |
| Nonreasoning output | 1,614 |

All 24 attempts have usage records, including the five incomplete generations.
At the verified [Meta Standard rates](https://dev.meta.ai/docs/pricing-rate-limits),
input is USD 1.25/M, cached input USD 0.15/M and output USD 4.25/M. Reasoning is
already included in output and is not charged again in the calculation.

Cache-adjusted estimate:
`(21037 * 1.25 + 611 * 0.15 + 35752 * 4.25) / 1000000 = USD 0.1783339`.
The unchanged runner logs an uncached-rate conservative estimate of
**USD 0.17900600**. Both are below USD 0.50. Remaining budget relative to the
cache-adjusted estimate is USD 0.3216661. No invoice/billing API was queried;
these estimates exclude taxes or other billing adjustments and are not verified
invoice charges. There was no additional model usage after this run.

## Archive, reproducibility and stop

The 126 original runner output files are retained verbatim: 24 exact requests,
24 redacted raw responses, attempt starts/finishes, parsed outputs, approval,
manifest, runtime, arm maps and full score summary. `analysis.json` adds deterministic
usage/cost aggregation, case metadata and separate strata; `integrity.json` hashes
the complete archive/report plus the precommitted approval and single-use claim.
The older issue #10 run and every other prior tracked artifact remain unchanged.

All 60 tests passed before execution. Offline replay verifies request hashes,
raw-to-parsed status handling, both frozen arm scores and the pilot decision; no
provider calls are needed to reproduce the scoring. For example, use
`uv run --no-project python exp003_v2.py --compare` with this directory's
unaided-responses.json and grounded-responses.json. No evaluator or source changes
are needed, and the output is the frozen comparison of these archived responses.

Post-run validation: all **60 tests** passed in 2.777 seconds. The offline CLI
comparison also returned the same negative_or_inconclusive outcome. A byte check
against the starting merge verified all prior tracked files unchanged; local
credential scans, `git diff --check` and the integrity inventory passed. These
checks used no further inference calls.

Stopping rule reached: open a draft PR for investigator review, without tuning,
rerunning, amending the configuration or merging. This negative/inconclusive result
is preserved as executed; it does not authorize another trial.
