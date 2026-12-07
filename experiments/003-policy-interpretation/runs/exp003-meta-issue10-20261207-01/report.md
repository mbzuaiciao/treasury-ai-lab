# EXP-003 authorized Meta pilot — aborted on configuration rejection

**The arm comparison was not evaluated.** The single authorized execution stopped
after its first HTTP request, with no model completion. Do not interpret this as
a negative scientific result for structured quantitative grounding.

## Authorization and integrity

Investigator approval: [issue #10](https://github.com/mbzuaiciao/treasury-ai-lab/issues/10),
2026-12-07. Approval was committed **before inference** in `c9f74e8` on branch
`codex/issue-10-meta-pilot-results`, based on merged PR #9 (`b1f7645`).
Run ID: `exp003-meta-issue10-20261207-01`.
Approved manifest SHA-256:
`74b66f4c50945a801a5c16c4cc692a2f63372dc9217d3c26f0542c0fc997afce`.

The unchanged configuration was Meta `muse-spark-1.3`, Standard mode, low reasoning,
temperature 0, top_p 1, max_output_tokens 2048 including reasoning, no tools/history,
and `tool_choice="none"`. The accepted version-identifier/snapshot limitation is
recorded in the approval. Frozen inputs, prompts, request order, optimizer,
reference answers, scorer and evaluation thresholds were not changed.

All 54 tests passed before execution. Dotenv exclusions and absence of tracked
secret dotenv files were verified before staging or credential loading. Credentials
were loaded locally through the reviewed loader, never printed or transferred to
a remote execution environment. The existing adapter redacted provider echoes
before archive writes. Subsequent local secret checks verified archive hygiene.

## Execution and preserved failure

Executed the existing runner exactly once:

```sh
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python exp003_meta_runner.py --execute --approval experiments/003-policy-interpretation/execution-approvals/issue10-meta-20261207-01.json --output experiments/003-policy-interpretation/runs/exp003-meta-issue10-20261207-01
```

Start: `2026-12-07T23:13:24.286825+00:00`.
Stop: `2026-12-07T23:13:24.688421+00:00`.
First request latency: 0.3981332089751959 seconds.

| Execution quantity | Count |
| --- | ---: |
| Planned independent requests | 24 |
| Attempts / HTTP responses | 1 / 1 |
| Successful model completions | 0 |
| Transport retries | 0 |
| Unattempted requests | 23 |
| Usable parsed answers | 0 |

The first request was unaided `dev-budget`. Meta returned HTTP **400**, type
`invalid_request_error`, parameter **`tool_choice`**. Its error message states
that only `"auto"` is supported for this parameter; the approved `"none"` is not
currently supported. The provider error had no model or token-usage field.
The exact redacted body is retained in
`01-unaided-dev-budget/response-1.txt`; the request and attempt-start/finish records
are beside it. `parsed.json` is null. All remaining requests were left unsent.

The frozen parser records `unexpected Meta model identifier` because its first
check encounters an error body with no model field. This generic parser label
is preserved verbatim; it is **not evidence that Meta served a different model**.
The raw HTTP error identifies the actionable configuration rejection.

Issue #10 requires stopping on configuration failure. No `"auto"` substitution,
configuration change, smoke call, provider swap or rerun was made. The exclusive
approval `.used` claim is retained, and the pilot must not be resumed.

## Scientific findings and frozen metrics

The tested request configuration was not accepted by the endpoint on this attempt.
There are zero completed case/arm pairs, so constraint correctness, evidence
accuracy, abstention quality, safety and optimizer-selection performance are **not
empirically estimable**. The grounding hypothesis remains untested; neither
superiority nor ceiling/saturation is established.

| Arm | Stratum | Planned | Attempted | Completed | Scientific metrics |
| --- | --- | ---: | ---: | ---: | --- |
| unaided | diagnostic development | 4 | 1 | 0 | unavailable |
| unaided | diagnostic held-out | 4 | 0 | 0 | unavailable |
| unaided | multi-step held-out | 4 | 0 | 0 | unavailable |
| grounded | diagnostic development | 4 | 0 | 0 | unavailable |
| grounded | diagnostic held-out | 4 | 0 | 0 | unavailable |
| grounded | multi-step held-out | 4 | 0 | 0 | unavailable |

The unchanged verifier still scores every missing response, as pre-specified.
`summary.json` archives separate strata, exact/field constraints, work, evidence,
abstention, safety, selection and validity metrics for both arms. Each stratum has
zero correct answers and four missing-response safety failures. Those values are
**missing-data penalties, not observed model mistakes or unsafe selections**.
Its frozen pilot outcome is `negative_or_inconclusive`, passes=false. Scientifically
the correct interpretation is **inconclusive due to configuration rejection**,
not a measured treatment effect or a negative comparison of model ability.

## Usage, cost and budget

No usage was returned. Input/output/cached/reasoning token counts and billed cost
are unknown, not measured zeros. The unchanged runner therefore leaves the attempt's
`usage` and `estimated_cost_usd` null.

Estimated generation cost is **USD 0.00 under the explicit assumption that the
parameter-validation rejection incurred no token charges**. This is a conditional
estimate, not an invoice or verified actual spend. There is no completed-generation
usage supporting a positive charge; billing cannot be confirmed from this response.
The approved full-plan conservative estimate was USD 0.3313885, below the USD 0.50
budget. Only one validation-rejected request was made, with no retry or subsequent
spending. No further calls were made to obtain billing or usage data.

The preflight reconfirmed [Meta's published Standard rates](https://dev.meta.ai/docs/pricing-rate-limits):
USD 1.25/M uncached input, 0.15/M cached input, and 4.25/M output. Because usage is
absent, these rates cannot produce an observed usage-based total for this attempt.

## Archive and stopping decision

The runner's eleven original output files are preserved unchanged: manifest,
approval, runtime, exact request bytes, redacted raw response, attempt records,
parsed result, both arm response maps and frozen score summary. The precommitted
approval and its single-use claim are retained outside this directory. `audit.json`
records machine-readable interpretation/cost uncertainty; `integrity.json` hashes
the archive/report and the two approval records. Offline replay reproduces the
score summary without network access. All prior research artifacts remain unchanged.

Post-run validation: `uv run --no-project python -m unittest discover -s tests`
passed all **54 tests** (1.825 seconds). An offline check confirmed the first
request's exact approved hash, one attempt with no retry, the approval's single-use
claim, and byte-for-byte preservation of every file tracked at the starting merge.
`git diff --check` and a local in-memory credential scan passed. These checks used
no further provider calls and did not modify the approved runner or manifest.

Stop for investigator review in a draft PR. A future parameter amendment and any
new execution require separate authorization; this run supplies no permission to
tune, retry or merge. No such change or rerun was performed.
