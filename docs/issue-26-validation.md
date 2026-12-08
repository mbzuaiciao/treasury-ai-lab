# Issue #26 validation

Executed locally on 2026-12-07 (America/Los_Angeles). No new experiment, model call,
paid inference, deployment or merge was performed. Existing artifacts and negative
or inconclusive outcomes remain intact.

## Source migration and scientific verification

Baseline: `2921b851e431b4738185cd1c69b986d3b6e1a8ae` (merged PR #25).
All nine root implementations physically moved into `src/treasury_ai`, with
package imports and repository-root lookup adjusted. `pyproject.toml` and `uv.lock`
define the installable, dependency-free runtime package. No root implementation or
wrapper remains. The frontend export now uses that package through the uv project.

Historical runner entry points and transport constructors reject current execution.
No execution authorization was renewed, consumed or copied into a new approval.
The original authorization records remain historical research artifacts unchanged.

Executed from the repository root:

```sh
uv sync --locked
uv run python -m unittest discover -s tests
uv run python -m treasury_ai.exp003_v2 --self-check
uv run python tools/check_migration.py
git diff --check
git diff --exit-code 2921b851e431b4738185cd1c69b986d3b6e1a8ae -- experiments docs/screenshots/issue-24
```

- **49 current tests passed**, including the subprocess that runs all **82 original
  tests unchanged** at the pinned commit in a disposable Git checkout. Both
  historical authored-reference self-checks passed, and the historical checkout's
  tracked files remained clean. Tests use fake transports and archived responses.
- Current-package checks reproduced all EXP-001 report rows; EXP-002 result JSON
  and report bytes; archived EXP-003/004 arm scores; and constraint-audit JSON bytes.
  Current quantitative parity, independent rational oracles, abstention, safety and
  evidence checks passed. No historical manifest, hash or strict score changed.
- `tools/check_migration.py` independently found **72 unchanged function/method
  ASTs**, excluding only the explicitly changed historical verification boundaries
  and disabled runner entry points/constructors. Financial and scoring functions
  are unchanged. It compared all **320 historical research files** against their
  original Git objects byte-for-byte, successfully.
- The migrated package's v2 CLI self-check passed. This uses authored oracle
  answers and is not a model result. Imports and archive replay do not load dotenv
  files or initiate inference.

See [source layout](source-layout.md) for exact pinned-checkout commands, the
original runner-test boundary, and provenance caveats. Old runner contract tests
now run in their original tree rather than incorrectly applying old source hashes
to migrated files. Current manifest verification explicitly reads original Git
objects and additionally checks current research artifact bytes. A full Git clone
is required; a shallow clone or installed wheel alone is insufficient.

## Frontend build and browser verification

Executed from `frontend/`:

```sh
npm run build
npm run preview
TREASURY_PREVIEW_URL=http://127.0.0.1:4324 npm run test:browser
```

The printed preview address was port 4324 because other ports were occupied.
The Astro production build passed. The browser suite passed **165 assertions** at
1440, 768, 390 and 320px widths, with no horizontal page overflow, browser/page
errors or external runtime requests. It exercised every scenario, candidate, case
and archived arm, keyboard candidate/radio/toggle controls, skip navigation and
keyboard table scrolling. It checked displayed values against verified exports.

The chart scale is generated with Decimal arithmetic in the export, solely for
presentation. Economic/constrained tick bounds are **$800k–$1.8M**; the certain,
costless control uses **$0–$1.2M**. Every archived objective is inside its scenario's
bounds, and ticks and points use the same transform. The exact accessible table
remains available. No financial calculation moved into the browser.

All ten new captures were visually inspected: desktop/mobile overview, economic
chart with USD labels, desktop control with its zero-based scale, archived policy,
hypothetical audit, findings, mobile abstention and mobile scrollable audit.
Original issue #24 captures are unchanged. Browser checks cover Chromium only;
this is not a cross-browser or formal accessibility audit.

- [Desktop overview](screenshots/issue-26/desktop-overview.png)
- [Economic chart](screenshots/issue-26/desktop-comparison.png)
- [Control chart](screenshots/issue-26/desktop-control-scale.png)
- [Mobile overview](screenshots/issue-26/mobile-overview.png)
- [Mobile chart](screenshots/issue-26/mobile-comparison.png)
- [All recorded assertions and screenshot inventory](screenshots/issue-26/validation.json)

## Clean-clone startup

A disposable local full clone at frontend commit `fccd879` contained no existing
virtual environment, `node_modules`, generated export or credentials. Executed:

```sh
uv sync --locked
cd frontend
npm ci
npm run build
npm run dev -- --port 4330
npm run preview -- --port 4331
```

All succeeded. Both dev and production URLs returned HTTP 200 and the new treasury
headline. Node 26.14.0, npm 11.21.3, Python 3.14.2 and uv 0.13.13 were used. npm
installed 188 packages from the existing lockfile and reported zero vulnerabilities.
The optional macOS `fsevents` install script was left unapproved by npm; startup,
build and serving still passed. No Node dependency or lockfile changed. Temporary
servers were stopped after validation.

Sandbox execution used `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache` and a temporary
npm cache. Local server/Chromium launches needed sandbox escalation; no automatic
approval was rejected. These are environment constraints, not product prerequisites.

## Review scope and stopping rule

The branch separates physical migration, focused UI changes, and current README /
demo / validation documentation into logical commits. The landing content now
states corporate treasury decision support and archived synthetic status. It
explains CVaR95, equal financial information in both arms, and complete correctness
in plain English while preserving separate evidence and safety measures.

The README links original evidence, limits, screenshots, source layout and exact
clean-clone commands. The [three-minute demo](demo-walkthrough.md) walks through
canonical exposure, comparisons, policy failure, grid equivalence and negative
findings. No redesign, new module, backend or live inference is introduced.

Stop at a draft pull request for independent investigator review. No merge or
follow-on experiment is authorized.
