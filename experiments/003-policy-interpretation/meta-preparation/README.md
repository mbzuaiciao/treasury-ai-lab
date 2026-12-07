# EXP-003 Meta preparation — revised issue #8

Status: **mock validated, no live inference**. The investigator superseded all prior
OpenAI execution authorization. The original OpenAI runner, manifest, mock archive
and approval records remain verbatim as historical artifacts. Do not execute that
pilot. This Meta entry point accepts only a new, provider-specific approval bound
to the exact Meta manifest, including acceptance of the snapshot limitation.

## Provider and Metis provenance

Use `https://api.meta.ai/v1/responses`, model **`muse-spark-1.3`**, Standard mode.
The [Meta Responses documentation](https://dev.meta.ai/docs/protocols/responses)
establishes endpoint, bearer authentication and request/response shape. The
[model documentation](https://dev.meta.ai/docs/muse-spark) establishes the version
identifier and 1,048,576-token context. No dated immutable snapshot was established
by these sources; this is a version identifier with potentially changing server
weights, not an immutable weights claim. Raw returned model metadata is retained
after credential redaction; a different model identifier stops the pilot.

Reference: local `metis/backend/metis/reasoning/harness.py`, commit
`b415b9ce003b9b4f27849333829b626f630f0d3b`, file SHA-256
`ee6a46b626c4784cfda72ccecfa6564fde6695fbf17fc53db307ce25a0793fa1`.
Only integration code and credential **names**, never credential values, were
read out. Metis uses METIS_PROVIDER, METIS_MODEL, METIS_META_BASE_URL and
METIS_META_API_KEY, with bearer authorization and low reasoning. Its endpoint
uses Chat Completions; this pilot keeps the existing Responses packet envelope,
supported by Meta, to preserve request input bytes exactly. No Metis prompts,
schemas, history, financial modules, client dependencies or private logs are copied.
The external Metis checkout is not a runtime dependency.

## Exact proposed settings and limits

`proposed-manifest.json` pins provider/model, settings, all 24 request hashes,
runner source, original OpenAI source, and frozen v2 package/prompt hashes.
Reasoning is **low** (as in Metis); `none` is unsupported by Muse Spark. Temperature
is 0, top_p 1, and max_output_tokens 2048 counts reasoning plus visible output.
No tools, history, background, streaming or stored conversation. Truncation stays
disabled; text output remains unconstrained plain text for the existing JSON
verifier. Meta does not implement verbosity, so that OpenAI setting is omitted;
seed support is not established and no seed is sent. The provider's published
maximum generation length was not established, so it is null in the manifest.
See [reasoning controls](https://dev.meta.ai/docs/reasoning) and the
[compatibility notes](https://dev.meta.ai/docs/protocols/responses).

Meta accepts the chosen sampling settings but recommends its sampling defaults.
This is a reviewed preparation proposal, not tested model quality. Low reasoning
can exhaust the 2048-token budget; incomplete outputs are retained as failures,
never repaired by changing settings after seeing responses. All frozen cases,
packets, order, optimizer, metrics, strata and pilot thresholds remain unchanged.
Both arms have identical settings and exactly their original packet input bytes.

## Local credentials and Git exclusion

The existing root `.env` is local only. **Never upload, print, source in a shell,
or commit it.** Only the four allowlisted Metis names are loaded; unrelated local
credentials are ignored. Existing environment variables take precedence, including
empty values (an empty key fails rather than silently falling back). Literal
single/double quotes, comments and optional `export` are supported; there is no
shell execution, interpolation, expansion or environment mutation. Endpoint/model
values must match the fixed manifest; overrides fail with a generic error.

The original tracked `.gitignore` is pinned by the frozen EXP-003 manifests and
preservation tests. Its original bytes remain unchanged. The user's pre-existing
three dotenv ignore rules were retained in **`.git/info/exclude`** before restoring
that hash-pinned file. This preserves the security intent without altering frozen
files. Local excludes are not transferred to other checkouts: on every new clone,
run the following **before creating credentials or staging files**:

```sh
uv run --no-project python exp003_meta_runner.py --configure-local-ignore
git check-ignore .env .env.local .env.production
```

The helper appends `.env`, `.env.*`, `!.env.example` locally, verifies exclusion,
and never opens dotenv contents. `.env.example` contains public placeholders only.
The loader independently rejects tracked or non-ignored dotenv files **before
opening** them. Mock mode never loads credentials at all. No secrets are transferred
to remote execution environments. The only actual secret load is local and after
the new execution approval gate.

Bearer headers are never archived. Transport errors use application-owned generic
messages, not provider exceptions or tracebacks. Raw provider response text and
request IDs are redacted for exact/JSON-escaped/URL-encoded key echoes and bearer
tokens **before any archive write**, even on HTTP errors. Consequently archived
responses are raw except explicit security redactions; redacted content may fail
parsing and must not trigger a retry. Tests use synthetic keys and injected echo
errors only. No real credential is used to test the adapter.

## Entitlement and cost estimate

[Official pricing](https://dev.meta.ai/docs/pricing-rate-limits), checked 2026-12-07:
Standard pay-as-you-go Muse Spark input USD 1.25/M and output USD 4.25/M; cached
input USD 0.15/M. Standard mode excludes provider training on submitted content;
Contributor mode is not selected. A Muse Code subscription does not establish
this account's Model API entitlement; account access/billing remain unverified.
No entitlement, token-count or smoke inference calls were made.

The plan is 96,458 request bytes: approximately 25,651 input tokens by bytes/4 plus
framing, or 97,994 using a conservative byte-based planning allowance. At most
49,152 output tokens including reasoning yields estimated USD **0.24095975**, or
**0.3313885** using the conservative input estimate. These are not usage measurements
or invoices. Reconfirm prices and access before approval; propose a USD 0.50 review
budget, not a billing-system cap. No cache savings, taxes or regional adjustments
are assumed. No GPU or new dependencies are required. Actual latency/compute is
unknown without inference; the sequential adapter uses 120-second socket timeouts.

## Reproduction, logging and review gate

```sh
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python exp003_meta_runner.py --dry-run --output /tmp/new-meta-mock-run
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
```

Exactly 24 independent packet-only requests, unaided then grounded in frozen
fixture order. A mock-only archive records raw request bytes, redacted responses,
attempt starts/finishes, timestamps, latency, unavailable usage explicitly null,
zero mock cost, parsed objects and frozen scores in all three strata. Its failure
outcome is `negative_or_inconclusive`; it is not scientific model evidence.
`mock-dry-run-archive.json` losslessly bundles these mock files as path/text entries.

Only verified pre-connect failures may retry once; timeout/unknown delivery,
HTTP errors and model mismatch stop without retry. Refusal, malformed JSON,
incomplete output and schema failures are preserved, never repaired or resampled.
Approval-file allowlists prevent unknown fields entering logs. Output directories
and an exclusive `.used` claim prevent overwriting or accidental same-file reuse.

The unapproved Meta approval template requires new explicit model/configuration,
paid-endpoint and single-execution approvals plus snapshot-limitation acceptance.
An OpenAI approval or its manifest hash fails. Following future investigator
approval only, commit the exact manifest/approval reference, load local credentials,
execute the Meta entry point once and stop. This preparation does not authorize
that execution or merging. All original 44 tests and frozen artifacts are retained.
