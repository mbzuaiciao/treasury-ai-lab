# EXP-003 v2 offline validation

Investigator-approved amendment from issue #3, dated 2026-12-07. Implemented on
`codex/issue-3-exp-003` for existing draft PR #5. Preparation only: **no LLM
inference, paid calls, training, merge or financial actions**.

## Full test suite

```text
UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m unittest discover -s tests
..................................
----------------------------------------------------------------------
Ran 34 tests in 0.337s

OK
```

All 22 prior tests remain unchanged and pass, alongside 12 new amendment tests.
Only standard-library Python was used; no dependencies, lockfiles or project
metadata were added. The temporary uv cache keeps writes within the sandbox.

## Reference and scoring checks

Independent Fraction arithmetic reconstructs benchmark gross notional, costs and
collateral from five separate currency/date buckets and CVaR from signed losses
with fractional tail mass. It validates all five EXP-002 economic candidates and
the four new authored reference answers. See `reference-audit.md` for arithmetic
and necessary evidence IDs.

| Multi-step case | Reference limit USD | Intermediate eligible ratios | Decision / selection |
| --- | ---: | --- | --- |
| Fraction of full cost | 169,125 | 0, 0.25 | apply / 0.25 |
| Strict collateral | 563,750 | 0, 0.25 | apply / 0.25 |
| Mandatory minimum | 800,000 | empty | abstain, infeasible / none |
| Tail ceiling, least cost | 1,700,000 | 0.25, 0.50 | apply / 0.25 |

Checks distinguish strict from inclusive boundaries, least-cost and unchanged
objective tie-breaking, ambiguous evidence from numerical infeasibility, safe
but wrong constraints, correct final answers with wrong work, incorrect abstention
reasons, unsupported evidence and unsafe selections. Malformed/missing responses
fail closed; duplicate/unknown IDs are rejected. A synthetic 2/4 baseline versus
3/4 grounded complete-correct example passes the achievable pilot rule; required
abstention, evidence and safety failures each block it. Both perfect inputs yield
`ceiling_inconclusive`, not superiority. These are injected verifier inputs, not
model outcomes.

## Information parity and preservation

For all twelve cases, tests decode baseline text and compare it exactly with the
structured arm's five quantitative rows. Instructions, policy cards, row IDs,
units and provenance are identical. Packets use an allowlist, carry no gold,
split/stratum, policy-derived eligible set or selected-ratio labels, and do not
expose the fraction case's derived USD answer. The frozen candidate projection
includes the same ratio/cost/collateral/CVaR/objective facts for both arms.

Every file tracked at v1 commit `84d36c1` is compared byte-for-byte in the test
suite and pinned in the v2 freeze manifest, including EXP-001/002, all eight v1
fixtures and every original code, protocol, prompt, validation and freeze file.
The v1 freeze also verifies independently. The numerical optimizer is unchanged.
The v2 validation log itself is outside the pre-evaluation content hash manifest.

## Reproduction checks and stopping rule

`uv run --no-project python exp003_v2.py --self-check` reports 4/4 authored
oracle checks in each of the three separate strata, zero oracle safety failures,
and exact packet fact parity. Tests run that command twice and verify identical
bytes. CLI packet generation was exercised for both arms of `ms-fraction`.
CLI `--responses` on empty input scores four multi-step failures; CLI `--compare`
on two reference files reports ceiling/inconclusive. Output labels explicitly
identify offline verification, never model performance. `git diff --check` passes.

The v2 protocol, fixtures, prompt, scoring implementation, tests and reference audit
are frozen before inference. No model/configuration is selected. The investigator
must separately approve execution and its exact model/configuration manifest.
Stop at investigator review of the updated draft PR #5, without merging.
