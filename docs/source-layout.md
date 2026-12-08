# Python source and historical reproduction

Issue #26 physically moves all nine root implementations into `src/treasury_ai`.
The package uses only the Python standard library at runtime. `uv_build` is the
build backend; `uv.lock` locks the dependency-free project. Use a **full Git clone**
with Python 3.11+ and uv. Offline provenance needs the original Git objects and
repository research files; a wheel alone or a shallow/source ZIP is insufficient.

| Source | Responsibility |
| --- | --- |
| `treasury.py`, `scenarios.py`, `exp002.py` | Decimal FX arithmetic, stress cases and constrained candidate evaluation |
| `exp003.py`, `exp003_v2.py` | Frozen policy interpretation, packet parity and deterministic scoring |
| `audit_constraint_equivalence.py` | Retrospective five-point feasible-set audit |
| `exp003_runner.py`, `exp003_meta_runner.py`, `exp004.py` | Relocated historical runner implementations; execution disabled |
| `core.py`, `evaluation.py`, `inference.py` | Small public import surfaces over the implementations above |
| `provenance.py` | Explicit checks of original source hashes against pinned Git objects and current artifact bytes |

All source paths in this table are relative to `src/treasury_ai/`. No root Python
implementation or compatibility wrapper remains. Calculations, financial
objectives, prompts and scoring rules are unchanged. The root lookup and imports
are adjusted for the package. Runner `main`, approval and manifest entry points,
and live transport constructors reject execution before loading credentials or
consuming approvals. Their old source hashes deliberately do **not** describe the
new files. Existing execution authorizations confer no permission on this package.

## Two independent verification boundaries

The exact pre-migration tree is merged PR #25:
`2921b851e431b4738185cd1c69b986d3b6e1a8ae`.
[Original README](https://github.com/mbzuaiciao/treasury-ai-lab/blob/2921b851e431b4738185cd1c69b986d3b6e1a8ae/README.md)
and historical commands remain available there. Frozen manifests, approvals,
responses, failures, results and every tracked `experiments/` byte remain unchanged.

1. **Historical integrity:** `tools/check_historical.py` makes a disposable local
   Git clone, checks out that exact commit and runs all 82 original tests plus both
   authored-reference self-checks unchanged. This includes original runner manifest,
   source hash, archive replay and mock transport contracts. No live runner is invoked.
   The four old runner test files are replaced in the current suite by this full
   original-suite invocation; their original bytes remain at the pinned commit.
2. **Current package:** current financial, policy, parity and audit tests import
   only the relocated implementations. EXP-001 report rows, EXP-002 result/report
   bytes, EXP-003/004 archived scores and constraint-audit result bytes must still
   agree. The frontend export also replays EXP-002 and the audit in memory.
   Frozen source inventories are explicitly checked against the **original Git
   objects**, while paths under `experiments/` must additionally match present
   file bytes. This is historical provenance, not a claim that migrated source
   satisfies an original source hash. No hash is regenerated or check suppressed.

Run from the root (no model, network service or credentials required):

```sh
uv sync --locked
uv run python -m unittest discover -s tests
uv run python tools/check_historical.py
uv run python -m treasury_ai.scenarios
uv run python -m treasury_ai.exp003 --self-check
uv run python -m treasury_ai.exp003_v2 --self-check
uv run python -m treasury_ai.audit_constraint_equivalence
```

The full suite already includes the historical check; the standalone command is
useful for investigating that boundary. Self-checks use authored reference answers,
not new experimental observations. Do not run the EXP-002 output-writing CLI in
the canonical checkout: tests compare its outputs in memory.

## Exact historical commands

For manual investigation in a disposable checkout, starting from a full clone:

```sh
historical_checkout=$(mktemp -d)/repo
git clone --shared --no-checkout . "$historical_checkout"
git -C "$historical_checkout" checkout --detach 2921b851e431b4738185cd1c69b986d3b6e1a8ae
cd "$historical_checkout"
uv run --no-project python -c 'import exp003_meta_runner as m; m.configure_local_ignore()'
uv run --no-project python -m unittest discover -s tests
uv run --no-project python scenarios.py
uv run --no-project python exp002.py
uv run --no-project python exp003.py --self-check
uv run --no-project python exp003_v2.py --self-check
uv run --no-project python audit_constraint_equivalence.py
git diff --exit-code
```

`configure_local_ignore` prepares only the disposable clone's secret-ignore
configuration; no dotenv file is copied or read. EXP-002 regenerates canonical
bytes only in this disposable tree. Never pass `--execute` or copy credentials.
For the original pre-correction Meta transport, the historical commit is
`959c5f4`; its failed archive remains preserved. Use that tree's own source and
checks when investigating it, never compare its source hash to the corrected runner.

The project intentionally requires repository context. It is an offline research
showcase, not a portable inference SDK. See [issue validation](issue-26-validation.md)
for executed checks and caveats.
