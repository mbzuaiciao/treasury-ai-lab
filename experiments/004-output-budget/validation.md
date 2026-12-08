# EXP-004 offline preparation validation

Issue #16, based on merged EXP-003 results at `8881d90` (PR #15).
No live or smoke inference, paid calls, training, credential authentication,
tuning, provider swap or merge occurred.

## Tests and invariants

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
.....................................................................
----------------------------------------------------------------------
Ran 69 tests in 5.173s

OK
```

All 60 existing tests and files are unchanged. Nine additional tests verify:

- Exactly 24 fixed-order requests; resetting only max_output_tokens to 2048
  reproduces each original request and hash, with identical packet input bytes.
- Manifest/freeze/source provenance, known 5/24 reference truncations, exact cap
  cost arithmetic, and explicit rejection of the old USD 0.50 approval.
- Primary reduced/unchanged/increased and zero-truncation distinctions; partial,
  aborted, wrong-status and mock runs cannot claim improvement.
- Separate original strict criterion and ceiling handling, with all 24 paired
  transitions and missing members retained.
- Packet-only mock requests with network opening/credential loading forbidden;
  archived request hashes and frozen scoring replay match the recorded mock run.
- Retry only a verified pre-connect no-completion failure; unknown delivery aborts
  without leaking exception text, and existing output directories cannot be reused.
- Byte-for-byte preservation of **every** previously tracked file against the
  starting merge, including both old runs, source, manifests, approvals and claims.

The completed EXP-003 archive and its integrity inventory are verified before
EXP-004 preparation; it remains the reference rather than being re-scored under
new criteria. All scientific scores still come from the original v2 verifier.

## Recorded dry run

```text
uv run --no-project python exp004.py --dry-run --output /tmp/treasury-issue-16-exp004-mock
mode: mock_only_not_scientific_result
attempts: 24
status: finished_stop_for_review
primary: not_evaluable
original strict mock outcome: negative_or_inconclusive
```

The mock archive records exact requests, fabricated response text, attempt metadata,
parsed failures, old/new paired records and all frozen stratum scores. Usage is
unavailable and mock cost zero; no model measurements are invented. The mock's
observed max_output_tokens truncation count is not an experimental finding and
does not yield a reduction claim, since scientific comparability is explicitly false.

## Budget, secrets and stopping decision

Twenty-four output caps sum to 98,304 tokens. Request bytes remain 95,954 because
the changed limits have equal digit length. At published Standard rates the
estimated cap cost is USD 0.44969825, or USD 0.5396545 using conservative input
allowance. Proposed new budget: USD 0.60, subject to review and separate approval.

Manifest SHA-256:
`937599024252277c1f9bc06338650fcbd2ee3762d5a15b5fb76c07174d2c1958`.
Core content is frozen in `freeze.json`; no approval is granted by this package.
Local dotenv exclusions remain verified. A local in-memory scan of tracked and
proposed files checks credential values without printing them; no secret dotenv
is tracked. `git diff --check` passes. No dependencies or project metadata added.

Stop for investigator review with a draft PR. A future single pilot may proceed
only after exact EXP-004 configuration/budget/execution approval; even a ceiling
or negative future outcome must be archived without tuning or another run.

## PR #18 portability amendment

Replaced the three machine-specific absolute keys in `freeze.json` with
repository-relative paths. All five recorded file digests are unchanged. No
protocol, runner, test source, configuration, approval template, model input or
request hash changed; manifest SHA-256 remains
`937599024252277c1f9bc06338650fcbd2ee3762d5a15b5fb76c07174d2c1958`.

### Portability check

Copied tracked files into a temporary relocated checkout, excluding `.git`, `.env`
and ignored files. From a different working directory, a fresh Python process
validated the complete manifest/freeze/reference chain and all 24 request hashes.
File reads from the original checkout were explicitly forbidden, demonstrating
that verification uses the relocated files. All freeze keys are relative and have
no parent traversal. No persistent infrastructure or dependencies were added.

### Existing tests

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
.....................................................................
----------------------------------------------------------------------
Ran 69 tests in 5.274s

OK
```

`git diff --check` passes. This amendment performs no live inference or merge.
