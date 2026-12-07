# Issue #12 offline validation

Prepared from merged PR #11 at `959c5f4` on branch
`codex/issue-12-meta-api-config`. No model inference, smoke call, paid request
or rerun of the consumed pilot occurred. No credential was used for authentication.

## Full test suite

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
............................................................
----------------------------------------------------------------------
Ran 60 tests in 2.562s

OK
```

All 54 original tests remain unchanged and pass; six new tests verify the exact
request delta, documented parameter subset, manifest provenance/integrity, consumed
approval rejection, historical artifact preservation and offline score equivalence.
No dependency or project-metadata changes. `git diff --check` passes.

## Parameter review

The requested create-response reference and linked schemas were read on 2026-12-07.
`parameter-review.md` lists every supplied field, value and documented constraint.
The optional tool_choice supports only auto when supplied; version 2 omits it.
Every request retains tools=[] and all other settings. No additional concrete
incompatibility was found; no other request correction was made. API acceptance
and account entitlement remain untested for this new manifest.

## Recorded mock plan and scores

```text
uv run --no-project python exp003_meta_runner.py --dry-run --output /tmp/treasury-issue-12-meta-v2-mock
mode: mock_dry_run_not_scientific_result
attempts: 24
status: finished_stop_for_review
outcome: negative_or_inconclusive
```

The new versioned mock archive records all 24 requests/returns and attempt metadata.
Its exact request hashes match the new manifest. Re-adding only tool_choice="none"
reconstructs each of the original manifest's 24 request hashes. The packet bytes,
arm order, settings and fresh contexts are therefore unchanged except this field.
All tools arrays are empty; no tool executor or registration was added.

Mock integration tests make network opening and credential loading fail if called.
The old and new mock runs have **identical frozen scientific score objects**,
including each diagnostic/multi-step stratum and pilot outcome. Synthetic failures
are retained without repair/resampling. These are pipeline checks, not scientific
model results. Existing tests verify byte-identical archives under injected clocks.

## Preservation and approval

Every previously tracked file is byte-compared against `959c5f4`, with the sole
intentional exception of `exp003_meta_runner.py`. No original test was edited.
The original Meta manifest and mock archive, OpenAI artifacts, all frozen research,
and complete issue #10 failure archive remain unchanged. Every entry in that
failed run's integrity inventory, including the prior approval and `.used` claim,
still matches its SHA-256.

New manifest SHA-256:
`7a0399d6594ee2ca9e70b59a1401ed1ef93744751ef0d75aeb59c7cc96ff2917`.
Its provenance pins the consumed prior manifest
`74b66f4c50945a801a5c16c4cc692a2f63372dc9217d3c26f0542c0fc997afce`.
The old approval is rejected without changing its claim, creating output, loading
credentials or constructing a transport. The new template is unapproved.

Local dotenv exclusions remain in place and no secret dotenv is tracked. A local
in-memory scan of tracked/proposed files checks credential values without printing
them. Only documentation pages were fetched; no inference endpoint was contacted.
Stop for investigator review in a draft PR. A new execution needs separate approval.
