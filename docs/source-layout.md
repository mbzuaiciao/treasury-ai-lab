# Python source layout and historical reproduction

Issue #17 introduces a small repository-local `src/treasury_ai` namespace. This is
a mechanical, additive migration: **no historical file is moved or rewritten**.
The current baseline is merged PR #22 at
`4b197c80810f47f4c9d5980f8142e5db74cbbdf5`, containing EXP-004 and the constraint
equivalence audit. The original root implementations remain the source of truth.

## Inspected constraints and migration plan

EXP-003 v1/v2 freezes pin the calculator, scenarios, evaluators, existing tests,
README and other historical files. Later runner manifests pin source hashes,
`__file__` paths and imports; EXP-004 also pins its runner and tests. Moving an
implementation into `src` and putting a wrapper at its old path would invalidate
these checks. Neither those hashes nor the integrity checks are changed here.

The minimal safe layout adds these import surfaces for future repository code:

| New path | Existing implementation exposed |
| --- | --- |
| `src/treasury_ai/core.py` | `treasury.py`: exposure, residual, stress_usd |
| `src/treasury_ai/evaluation.py` | `scenarios` as stress; `exp002` as constrained_fx; `exp003` as policy_v1; `exp003_v2` as policy_v2; constraint audit as constraint_audit |
| `src/treasury_ai/inference.py` | `exp003_runner` as original; `exp003_meta_runner` as meta; `exp004` as output_budget |
| `src/treasury_ai/__init__.py` | Namespace documentation only; no eager imports |

These modules import existing objects; they contain no copied calculations,
scoring, configuration, prompt or transport implementations. Original module
identities and `__file__` locations remain intact. Importing runners does not
instantiate a transport, load `.env` or perform inference; all existing approval,
single-use, hash and credential checks remain in the original entry points.

`experiments/` remains the canonical research-artifact store, `tests/` remains
independent, and this change adds no frontend. The root files are retained as
historical implementations and backwards-compatible CLI/import entry points.
Root clutter cannot yet be removed without changing frozen paths; that physical
relocation is deferred, rather than weakening reproducibility. This change
provides a namespace boundary for future code, not a standalone installed package.

## Using the namespace

From the checkout root, explicitly include both the source directory and the
preserved root modules on Python's search path:

```sh
PYTHONPATH="$PWD/src:$PWD" uv run --no-project python -c 'from treasury_ai import core, evaluation; print(core.residual(100, "0.75")); print(evaluation.stress.evaluate())'
```

There is no packaging metadata, lockfile, build backend or new dependency: none is
needed for this repository-local compatibility layer. This avoids shipping a
partial wheel that omits the root modules or frozen data. Keep both directories
on `PYTHONPATH` when using these imports from another working directory. Existing
root commands continue working without `PYTHONPATH`.

## Offline reproduction without changing archives

Run from the repository root:

```sh
uv run --no-project python -m unittest discover -s tests
uv run --no-project python -m unittest discover -s tests -p test_source_layout.py
uv run --no-project python scenarios.py
uv run --no-project python exp003.py --self-check
uv run --no-project python exp003_v2.py --self-check
uv run --no-project python audit_constraint_equivalence.py
```

The focused source-layout tests compare all four EXP-001 report rows, recreate
EXP-002 `results.json` and `report.md` **in memory** and compare their exact bytes,
replay both arms of the archived EXP-003 and EXP-004 pilots against frozen scores,
and reproduce the constraint audit JSON byte-for-byte. They also verify original
module locations and runner manifests. EXP-003 self-checks use authored reference
answers; they are not new model results. The archived strict outcome stays
`negative_or_inconclusive`.

Do not use `exp002.py`'s generating CLI in the canonical checkout merely to inspect
results: it writes archived output paths. The in-memory test above verifies those
same generation functions without writing any artifact. Do not use `--execute`
on any runner for this migration; consumed approvals grant no further permission.

For an exact historical CLI environment, export tracked files from the pinned
baseline into a disposable local directory (no credentials included):

```sh
historical_checkout=$(mktemp -d)
git archive 4b197c80810f47f4c9d5980f8142e5db74cbbdf5 | tar -x -C "$historical_checkout"
(cd "$historical_checkout" && uv run --no-project python scenarios.py)
(cd "$historical_checkout" && uv run --no-project python exp002.py)
(cd "$historical_checkout" && uv run --no-project python exp003.py --self-check)
(cd "$historical_checkout" && uv run --no-project python exp003_v2.py --self-check)
```

This export is for offline reproduction, not the Git-dependent full test suite or
live runners. Use the normal checkout for full tests, which inspect Git history.
For the original pre-correction Meta implementation specifically, use historical
commit `959c5f4` in a separate disposable export; current corrected source does not
silently purport to reproduce the old transport. Failed responses and their
inventories remain archived unchanged. Never copy `.env` into a historical export
or execute any model calls as part of reproduction.

## Validation and review

Validated on 2026-12-07:

- `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python -m
  unittest discover -s tests`: **78 tests passed**, including four new reproduction
  checks (5.634 seconds).
- EXP-003 v1 and v2 authored-reference CLI self-checks passed. The tests replayed
  EXP-003 and EXP-004 archived scores and reproduced the constraint audit exactly.
- The disposable pinned export ran `scenarios.py`, `exp002.py` and both EXP-003
  self-check commands successfully. Regenerating EXP-002 changed no tracked bytes
  even in that disposable copy. Namespace imports also work outside the checkout.
- All **343 pre-existing tracked files** match the starting merge byte-for-byte,
  including every historical source file, manifest, result, EXP-004 archive and
  constraint audit. No hash was rewritten and no integrity check was bypassed.
- `.env` remains ignored and untracked. No credentials were loaded, exported or
  printed, and no approval record or single-use claim was changed.
- `git diff --check` passed. No dependencies or packaging metadata were added.

This issue authorizes no new research result, inference, frontend work or merge.
Stopped at a separate draft PR for investigator review.
