# EXP-003 Meta provider configuration v2 — issue #12

**Preparation only; no live inference authorized or executed.** This is provider
configuration version 2, not a new scientific protocol version. EXP-003 v2's
experimental design, twelve cases per arm, packets, scorer, strata and thresholds
remain frozen and unchanged.

## Minimal API correction

The current `exp003_meta_runner.py` removes **only `tool_choice` from requests**.
It retains `tools=[]` and every other setting, including Meta `muse-spark-1.3`, low
reasoning, temperature 0, top_p 1 and the 2048-token budget including reasoning.
There is no tool registration, dispatcher, retrieval or conversation history.
No replacement `tool_choice="auto"` field is sent. The empty array supplies no
tools to the model.

The [Meta schema](https://dev.meta.ai/docs/api-reference/responses/schemas)
defines tool_choice as optional with auto as its only supplied option. The issue
#10 HTTP 400 confirms that the prior none value was rejected. All remaining fields
were checked against the linked schema and feature guide; see
[parameter-review.md](parameter-review.md). No other concrete incompatibility
was found or acted on. No model, prompt or quality tuning was performed.

The runner now reads this directory's versioned proposed manifest, approval template
and mock archive. The original `meta-preparation/proposed-manifest.json`, mock
archive, approval template and documentation remain verbatim. The old source
version remains available at merge commit `959c5f4`; only the existing runner file
is intentionally amended. No generalized provider/configuration framework was added.

## Provenance, integrity and consumed approval

The new manifest records configuration version 2, issue #12, the original manifest
path and SHA-256 `74b66f4c50945a801a5c16c4cc692a2f63372dc9217d3c26f0542c0fc997afce`,
the exact request change, current runner hash and all 24 new request hashes.
`checked_manifest` verifies original-manifest provenance as well as the existing
OpenAI/frozen experiment checks and exact regenerated v2 configuration.

The complete failed-run directory `runs/exp003-meta-issue10-20261207-01`, its
integrity inventory, committed approval and consumed `.used` claim remain
byte-for-byte unchanged. Tests verify every historical checksum and all previously
tracked files except the intentionally amended runner. All original test files
are unchanged and their 54 tests still pass.

The prior approval does not authorize v2: its old manifest hash is rejected before
credential loading, transport construction or another claim write. The new
`approval-template.json` is explicitly unapproved and binds the new manifest.
Any future execution requires separate investigator approval, an unused run ID/
approval record and new output directory. Do not reuse or resume the failed pilot.

## Offline validation and resources

```sh
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python exp003_meta_runner.py --dry-run --output /tmp/new-meta-config-v2-mock
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
```

The recorded mock run made exactly 24 fresh-context requests. Reintroducing the
single deleted field in each reconstructed request produces **exactly the original
manifest hash for that request**, proving packet/order/other-setting identity.
With no credential loading or network, synthetic failures are retained and scored
by the unchanged verifier. The new and original mock archives produce identical
scientific score objects; neither is a model experiment. Frozen mock outcome is
negative_or_inconclusive. Every request has zero declared tools.

The request plan shrinks by 504 bytes to 95,954 bytes. Retaining the prior standard
rate assumptions, the planning estimates are USD 0.24080225, or USD 0.3307585 with
the conservative byte-based input allowance. No usage or spend occurred. The USD
0.50 review budget, output caps, snapshot limitation, credential safeguards and
retry/abort behavior remain unchanged. The parameter audit is documentary evidence,
not a guarantee that an authorized future request will succeed.

Stop at a draft PR for investigator review and separate single-run authorization.
No live smoke call, model inference, paid request, tuning or merge is included.
