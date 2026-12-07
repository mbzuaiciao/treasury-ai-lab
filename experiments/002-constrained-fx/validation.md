# EXP-002 validation

Executed on 2026-12-06. Freeze commit: `2e7dc07` (fixture and protocol committed
before implementing or running EXP-002). No fixture tuning after evaluation.

Command: `uv run --no-project python -m unittest discover -s tests`

```text
...........
----------------------------------------------------------------------
Ran 11 tests in 0.002s

OK
```

The four existing tests are unchanged. Seven new tests cover signed exposures
and separate dates, actual-flow settlement and cancellation with binding forwards,
signed gains/payables, fractional weighted CVaR and invalid probability inputs,
gross costs/collateral, inclusive budget boundaries, infeasible exclusion,
deterministic ties, the economically inferior feasible full hedge and the
certain/costless/unconstrained full-hedge control.

Command: `uv run --no-project python exp002.py`

```json
{"partial_hedge_reproduced": true, "selected_ratios": {"constrained": "0.25", "economic": "0.25", "certain_costless_unconstrained": "1"}}
```

Repeated generation was compared byte for byte for `results.json` and `report.md`:

```text
PASS: repeated generation produces identical results.json and report.md bytes
```

The repeat check used `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache` because the
default uv cache was not writable in the sandbox. No dependencies were added.

`git diff --check` passed. A diff against starting commit `2ad19dc` confirmed no
changes to `treasury.py`, `scenarios.py`, either existing test file or EXP-001.
All pre-existing repository files remain unchanged. The synthetic partial-hedge
case is reproduced; stop for investigator review of issue #1 without merging.
