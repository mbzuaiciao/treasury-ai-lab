# EXP-004 preparation

**No EXP-004 inference has been executed or authorized.** The frozen proposal is
in [protocol.md](protocol.md), with exact settings/request hashes in
[proposed-manifest.json](proposed-manifest.json). This is a separate exploratory
follow-up to the archived EXP-003 2048-token run, not a replacement for its result.

Only max_output_tokens changes, from 2048 to 4096 including reasoning. All model
packet bytes, twenty-four case/arm requests, order, Meta version/settings, fixtures,
scientific scorer and original strict criteria are identical. Replacing 4096 with
2048 in each new request reproduces its exact archived EXP-003 hash. The original
runner and every previously tracked file remain unchanged.

`exp004.py` reuses the existing Meta transport, JSON parsing, credential safeguards,
redaction, request construction and frozen verifier. A run-specific coordinator
archives EXP-004 metadata and paired comparison records without changing the old
runner's manifest or logs. No provider framework, service, dependency or additional
treasury module is introduced. Packets retain their EXP-003 labels intentionally;
changing them would introduce another model-input difference.

The new primary endpoint is truncation count versus **5/24**: reduced if <5,
unchanged if 5, increased if >5; zero truncations is reported separately. Aborted
or partial runs and mocks cannot claim truncation improvement. Original strict
grounding criteria, safety/evidence/abstention/selection measures and ceiling
handling remain a separate outcome. Pair all 24 cases with the old run and report
regressions, actual usage/latency/cost and all three strata, not only recovered cases.
Temporal model/version changes and one sample per pair prevent causal or significance
claims. The public cases were already inspected; they are not fresh hidden validation.

Using [Meta Standard pricing](https://dev.meta.ai/docs/pricing-rate-limits), the cap
estimate is **USD 0.44969825**, or **USD 0.5396545** with conservative input allowance.
Propose **USD 0.60** for investigator review. The previous USD 0.50 authorization
is consumed and insufficient for that conservative cap estimate. Neither this
budget nor the new execution is approved. No cache savings are assumed; taxes or
other invoice adjustments are excluded. No GPU is required.

```sh
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python exp004.py --dry-run --output /tmp/new-exp004-mock
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
```

`mock-dry-run-archive.json` losslessly bundles the offline request/response/attempt/
summary files as relative-path/file-text entries. No credentials or network are
used. Synthetic reply failures are intentional; primary scientific outcome is
not_evaluable and the strict mock outcome is negative_or_inconclusive. These are
pipeline checks only. The summary includes all 24 old/new paired records, keeping
missing members explicit. No positive EXP-004 result exists in this PR.

Manifest SHA-256:
`937599024252277c1f9bc06338650fcbd2ee3762d5a15b5fb76c07174d2c1958`.
`freeze.json` pins protocol, manifest, coordinator, tests and the unapproved template.
The manifest also pins prior manifest/source/protocol and archived-result provenance.
`checked_manifest` verifies both chains and the historical run's checksum inventory.

Future execution requires a separately committed EXP-004 approval bound to this
hash, Meta version/settings and accepted snapshot limitation, paid access, single
run, approved budget >=USD 0.60, unique run ID and fresh output path. Previous
EXP-003 approvals are rejected. The current approval template is explicitly false.
Credential handling and transport retry/abort rules are unchanged. Stop now at
the draft PR for investigator review, without inference, tuning or merge.
