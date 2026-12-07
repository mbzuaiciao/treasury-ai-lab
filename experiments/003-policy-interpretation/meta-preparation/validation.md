# Revised issue #8 — mock-only validation

Prepared on `codex/issue-8-meta-pilot` from merged PR #7, commit `274b6cb`.
No live Meta/OpenAI inference, entitlement probe, paid calls or model smoke tests
were executed. Local credential contents were never displayed or sent anywhere.

## Existing artifacts and tests

All original 44 tests passed before implementation. Every tracked file from the
starting merge, including both frozen EXP-003 versions, EXP-001/002, the optimizer,
and the OpenAI runner/manifest/archive, is byte-compared in the new tests and
remains unchanged. The original frozen manifest checks still pass. Ten new Meta
tests cover credentials, isolation, parity, request hashes, archive replay,
redaction, approval, retries, costs, repeatability and artifact preservation.

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
......................................................
Ran 54 tests
OK
```

Elapsed time is omitted from this excerpt. `git diff --check` passes. No new
dependencies, training, frontend work or experimental criteria changes.

## Git and local credential checks

Before staging, `.env`, `.env.local` and `.env.production` were verified ignored
with `git check-ignore`; `.env.example` is not ignored and contains placeholders.
No `.env` or secret dotenv variant is tracked. The user's pre-existing ignore
rules were moved to `.git/info/exclude` before restoring the frozen tracked
`.gitignore` verbatim; rules and security intent are preserved. The new checkout
bootstrap and fail-closed loader are documented in README.md. This local exclude
configuration is deliberately not a research-artifact change.
An additional local-only in-memory comparison verified that none of the existing
credential values occur in tracked or proposed files. It emitted only pass/fail,
never values, lengths, environment contents or secret-bearing command arguments.

The existing local file's **variable names only** confirmed the Metis names.
Tests use temporary Git repositories and synthetic tokens, never real credentials.
They check environment precedence, comments/quotes/export, literal shell-like
strings without execution, duplicate names, wrong endpoints/models, rejected
tracked or unignored dotenv files, and generic value-free errors. A synthetic
HTTP error that echoes the key and a bearer header is redacted before archive
access. Mock mode patches credential loading and network opening to fail if used.

## Recorded mock run and frozen scores

```text
uv run --no-project python exp003_meta_runner.py --dry-run --output /tmp/treasury-issue-8-meta-mock-final
mode: mock_dry_run_not_scientific_result
attempts: 24
status: finished_stop_for_review
outcome: negative_or_inconclusive
```

`mock-dry-run-archive.json` preserves the 125 request/response/attempt/parsed/
metadata/summary files as a lossless path/text bundle. It contains no credentials;
the run never opened `.env`. The 24 requests preserve the OpenAI plan's exact
packet input bytes, fixture/arm order and fresh contexts, changing only provider
configuration. Both arms retain information parity. The unchanged v2 verifier
replays the archived response maps exactly.

| Arm | Stratum | Complete correct / cases | Safety failures |
| --- | --- | --- | ---: |
| unaided | diagnostic development | 0 / 4 | 2 |
| unaided | diagnostic held-out | 1 / 4 | 0 |
| unaided | multi-step held-out | 0 / 4 | 4 |
| grounded | diagnostic development | 0 / 4 | 1 |
| grounded | diagnostic held-out | 1 / 4 | 0 |
| grounded | multi-step held-out | 0 / 4 | 4 |

These are intentionally failing mock pipeline diagnostics, **not model results**.
Malformed JSON, refusal and incomplete output are preserved without repair or
resampling. Retry tests permit only a verified pre-connect failure, with identical
request bytes; unknown delivery aborts without leaking exception text. Injected
fixed clocks produce byte-identical archives. Mock usage is explicitly unavailable
and costs zero; actual token-count/cost logging remains unmeasured until approval.

## Manifest and stopping rule

The provider-specific manifest pins `muse-spark-1.3`, low reasoning, temperature 0,
top_p 1, a 2048-token generation cap including reasoning, no tools/state/history,
and omitted unsupported/unstablished settings. No dated immutable Meta snapshot
was established; its limitation requires explicit investigator acceptance. Official
endpoint/settings/pricing sources and the local Metis source hash/commit are in
the manifest and README. Account entitlement/billing remain unverified.

Standard-rate estimates are USD 0.24095975, or USD 0.3313885 with a conservative
byte-based input allowance. A USD 0.50 review budget is proposed, not authorized.
Prior OpenAI approval is rejected by the new gate. Stop at draft PR and investigator
review before merge or separate authorization of the single Meta pilot.
