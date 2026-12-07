# EXP-003 first-run proposal — issue #6

Status: **mock validated; no model inference authorized or executed**. PR #5 is
merged at `be65db8228c3363e04bc64165e331a54afc6dcce`. All original artifacts and
the frozen v2 protocol/packets/prompts/scoring/optimizer remain unchanged.

## Model and effective configuration

Recommend **OpenAI `gpt-5.4-mini-2026-03-17`**, an exact dated snapshot rather than
a moving alias. It is a small instruction model with a published snapshot and
Responses API support, suitable for a cheap, focused text/JSON pilot. This is a
design recommendation, not measured model performance. Its documented limits are
400,000 context, 272,000 input and 128,000 output tokens; this pilot uses much less.
See the [official model page](https://developers.openai.com/api/docs/models/gpt-5.4-mini?site_locale=en).

`proposed-manifest.json` pins settings, 24-request order and hashes, the runner
source, frozen v2 package manifest and prompt. Proposed settings: reasoning none,
temperature 0, top_p 1, max_output_tokens 2048, text output with medium verbosity,
default service tier, no tools, no streaming/background, store false, truncation
disabled. Seed is **unsupported by the Responses request schema and omitted**.
No reasoning sampling/seed is silently substituted. The [model-specific parameter
guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.4)
permits sampling settings at reasoning none. If the account rejects any setting,
stop and review rather than altering the configuration during the pilot.

Use the fixed endpoint `https://api.openai.com/v1/responses`. Account/model access
and billing authorization are **unverified**; no model-list, tokenizer, smoke or
inference endpoint was contacted. This proposal requests separate approval for
paid API access, exact model/configuration and the single execution. It does not
claim an existing API entitlement or local model installation. CPython >=3.11 with
standard-library urllib is sufficient: no SDK, new dependencies or local GPU.
Exact Python/platform and the returned model/usage are archived when running.

## Requests, isolation and retries

Fixed order: frozen fixture order, unaided then grounded for each case. Exactly
one completion per case per arm, 24 normal requests. Every request contains only
one fresh user input: canonical JSON serialization of the existing v2 packet.
There is no added prompt text or response schema enforcement. Both arms receive
identical API settings; only the frozen quantitative evidence representation
differs. No conversation, previous_response_id, tools, uploaded files, retrieval
or repository mounts are supplied. The evaluated remote model sees packets only;
local fixture/reference access is used to prepare packets and score responses.

The transport accepts only a request body and holds credentials privately. The
key is read from OPENAI_API_KEY **only after the execution approval gate** and is
never included in request archives. No configurable URL or redirect is followed.
`store=false` avoids stored-response state; it does not promise zero provider
retention. See the [Responses API reference](https://developers.openai.com/api/reference/resources/responses/methods/create).

The runner verifies frozen v1/v2 hashes, source/config/plan equality to the proposed
manifest and packet information parity before creating an output directory.
Each directory must be new. It writes exact request bytes, an attempt-start record,
raw response text, parsed result and final attempt metadata. Timestamps are UTC;
latency uses a monotonic clock. Raw provider usage/request ID/model and estimated
cost are retained where available. Mocks have no token usage; cost is explicitly
zero mock cost. They do not fabricate model token measurements.

Only a verified **pre-connect DNS failure or connection refusal**, which cannot
have produced a completion, may retry once with the identical request after one
second. Timeouts/disconnects with unknown outcomes, HTTP errors and snapshot
mismatch abort without retry. Refusals, incomplete output, schema failures and
malformed completion JSON are archived and scored without repair/resampling.
Any abort preserves raw files and scores unattempted cases as missing. No automatic
resume or fallback model exists. A crash leaves request/attempt-start records;
never resume an ambiguous in-flight request without investigator review.

## Resource estimate

The plan contains 97,202 UTF-8 request bytes. Bytes/4 plus 64 framing tokens per
request gives approximately 25,837 input tokens; this is a planning heuristic,
not a tokenizer measurement. At 24×2048 output tokens and documented standard
rates of USD 0.75/M input and 4.50/M output, estimated cost is **USD 0.24056175**.
A conservative one-token-per-request-byte planning calculation plus framing gives
USD **0.2952375**. Request bytes are bounded at 24,000 each, below model context
limits. Ask the investigator to authorize a USD 0.50 pilot budget; this is a review
budget, not a billing-system spend cap. Reconfirm prices/access before approval.
No cache discounts, regional surcharges or taxes are assumed. Actual usage-based
cost in logs is an uncached-rate estimate, not an invoice.

Rate/limit sources checked 2026-12-07: [official model/pricing page](https://developers.openai.com/api/docs/models/gpt-5.4-mini?site_locale=en).
Provider GPU compute and real latency are unknown without inference. Local work
is tiny JSON/scoring I/O; no accelerator is needed. Sequential requests use a
120-second socket timeout. The nominal 5,784-second timeout/retry budget (~96
minutes) is conservative planning, **not a hard total wall-clock deadline** or
a measured duration. Socket read timeouts do not bound a slowly arriving body.

## Mock validation and reproduction

```sh
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python exp003_runner.py --dry-run --output /tmp/new-exp003-mock-run
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
```

MockTransport uses only packet inputs, fabricated abstentions and deliberately
malformed/refused/incomplete responses. It never reads reference answers. The
recorded dry run made exactly 24 attempts/HTTP-shaped mock returns, with no retry
or real network. `mock-dry-run-archive.json` losslessly bundles the 125 raw request,
response, attempt-start/finish, parsed, runtime, manifest and summary files as
relative-path-to-file-text entries. Tests verify exact request hashes and replay
both parsed-response maps through the unchanged verifier. A decoder can restore
those entries into a new local directory; none are scientific model results.

The mock run preserves failures and reports all three strata for each arm. Its
frozen pilot outcome is `negative_or_inconclusive`. This demonstrates pipeline
behavior only; fabricated replies provide **no evidence** for the representation
hypothesis. Tests also cover permitted retries, unknown delivery outcomes,
refusals, truncation, malformed/duplicate JSON, metadata mismatch, rejected approval,
no overwrite, exact 24-request settings/parity, deterministic archives under an
injected test clock, and preservation of all merged research artifacts.

## Investigator gate and single execution

Stop at a draft PR. `--execute` requires an approval JSON file with the exact
committed manifest's SHA-256, explicit true flags for model/configuration, paid
endpoint and execution, a nonempty run_id and investigator GitHub approval link.
`approval-template.json` is intentionally unapproved. An approval file is a
procedural record, **not independent evidence of authority**; the investigator
must approve before it is filled in or used. The runner makes an exclusive `.used`
claim next to it before any possible API call, preventing accidental reuse of that
same approval file. Output directories are exclusive too. Do not copy approval
files to bypass single-use control. Claims are not automatically reset on failure.

Following separate approval only, record that approval and exact manifest in git
before execution; supply the key securely, run `--execute --approval ... --output
...` once, archive the results, and stop regardless of ceiling or negative outcome.
No further tuning, model swap or retry of a completed pilot is permitted by this
proposal. This PR performs no such execution and does not authorize merging.
