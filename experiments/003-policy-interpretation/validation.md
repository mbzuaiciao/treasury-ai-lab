# EXP-003 preparation validation

Executed 2026-12-07 on branch `codex/issue-3-exp-003`, based on merged EXP-002
commit `1399fd19bb8dde779feab15a1c962cfb24b9babf`. This is offline verifier
validation only. No LLM evaluation, inference, paid calls or training occurred.

```text
uv run --no-project python -m unittest discover -s tests
......................
----------------------------------------------------------------------
Ran 22 tests in 0.007s

OK
```

All 11 pre-existing tests remain unchanged and passing. Eleven new verifier tests
cover the eight authored reference decisions, exact boundary selection, no feasible
candidate, safe overrestriction, unsafe relaxation, false abstention, mandatory
abstention, unsupported/invented evidence, malformed/nonfinite/negative values,
missing/unknown/duplicate response IDs, numeric normalization, deterministic ties,
the decision threshold, packet separation and freeze tampering.

`uv run --no-project python exp003.py --self-check` verified pinned SHA-256
hashes and all eight reference answers. Development and held-out reference checks
each had exact correctness, evidence accuracy and selection agreement of 1, with
zero policy violations. These are authored oracle checks, **not model results**.
Two separate invocations produced byte-identical stdout (checked with `cmp`).

`--packet dev-budget --arm grounded` printed a local evidence packet; unit tests
checked both packet arms for every fixture. Reference answers and split fields are
excluded, and only grounded packets include the EXP-002 candidate table. Raw
policy evidence is identical across arms.

`--responses` and `--compare` were smoke-tested with authored reference objects
and missing-response objects, labeled as offline test inputs. Missing responses
received zero exact correctness and a violation rate of 1; comparison of missing
answers against reference answers passed the frozen numerical threshold. This
only checks the scoring implementation and is not evidence of an arm improvement.

Commands used `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache` to keep uv's cache in a
writable sandbox directory. No dependencies or project metadata were introduced.
`git diff --check` passed. Every file tracked at the starting merge commit is
unchanged, including all EXP-001 and EXP-002 artifacts.

Package hashes are in `freeze.json`. Exact model snapshot/provider remain
unselected, and execution requires the separate investigator approval and run
manifest described in `protocol.md`. Stopped at protocol review for issue #3.
