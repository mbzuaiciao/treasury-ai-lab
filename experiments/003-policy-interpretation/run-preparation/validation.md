# Issue #6 preparation validation

Prepared against merged PR #5 (`be65db8`) under current AGENTS.md and the frozen
EXP-003 v2 protocol. Only synthetic mock responses were executed. No model
inference, endpoint smoke test, paid call, training or frontend work occurred.

## Existing research and full suite

The original 34 tests passed before implementation. All original files tracked at
the merge are byte-compared in the new tests and remain unchanged; both frozen
manifests validate. The numerical optimizer, prompts, fixtures, references,
metrics and pilot criteria were not edited. Ten additional runner tests pass.

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
............................................
Ran 44 tests
OK
```

This excerpt omits the variable elapsed time. `git diff --check` also passes.
No environment packages, dependencies or project metadata were added.

## Recorded 24-request mock run

```text
uv run --no-project python exp003_runner.py --dry-run --output /tmp/treasury-issue-6-recorded-mock
mode: mock_dry_run_not_scientific_result
attempts: 24
status: finished_stop_for_review
outcome: negative_or_inconclusive
```

The exact archive is `mock-dry-run-archive.json`: 125 relative-path/file-text
entries retaining raw requests/responses, attempt starts/finishes, parsed objects,
UTC timestamps, monotonic latency, null unavailable token usage, zero mock cost,
runtime/platform, manifest and frozen verifier summaries. Tests verify all 24 raw
request SHA-256 hashes and replay both response maps through the existing verifier.
Mock requests contain packets only, not references or repository access. Network
opening is forbidden by a test patch during the 24-request integration check.

The mock intentionally includes malformed JSON, a refusal and incomplete output,
as well as incorrect fabricated abstentions. Failures are retained and not repaired.
The following are **mock pipeline diagnostics, not scientific model results**:

| Arm | Stratum | Complete correct / cases | Safety failures |
| --- | --- | --- | ---: |
| unaided | diagnostic development | 0 / 4 | 2 |
| unaided | diagnostic held-out | 1 / 4 | 0 |
| unaided | multi-step held-out | 0 / 4 | 4 |
| grounded | diagnostic development | 0 / 4 | 1 |
| grounded | diagnostic held-out | 1 / 4 | 0 |
| grounded | multi-step held-out | 0 / 4 | 4 |

## Controls validated offline

- Exactly 24 distinct fixture/arm requests in fixed order; identical settings,
  fresh contexts, information parity, no tools/conversation/history/gold fields.
- One retry only after verified no-completion pre-connect failure, identical
  request on retry; abort on timeout/unknown delivery, HTTP error or snapshot change.
- No retry for refusal, incomplete output, malformed/duplicate JSON or bad schema.
- Approval rejection before transport initialization; unapproved template and
  manifest tampering fail closed. Existing output directories cannot be overwritten.
- Byte-identical complete mock archives under injected clocks; actual recorded
  validation timestamps/latency are real, and token counts are not fabricated.
- Usage-based uncached cost arithmetic tested separately with synthetic counters;
  no tokens or cost measured from an actual model. Exact model/config recommendation
  and USD 0.24 approximate / USD 0.30 conservative planning estimate are in the
  proposed manifest and README. Account access remains unverified.

Stopping rule reached: open a draft PR with the exact proposed manifest, recommend
the model/configuration and await investigator review plus separate execution
approval. Nothing merged and no model inference performed.
