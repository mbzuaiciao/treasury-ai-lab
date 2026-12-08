# Treasury Lab frontend

A local/static Astro showcase for synthetic FX treasury research. All interaction
selects precomputed research; no server-side API, live inference, financial browser
calculations, bank connection or trading. It is independently reviewable from the
frozen experiments.

## Local use

Requires Node compatible with Astro 7 (at least 22.23.4), npm, Python and uv.
Validated with Node 26.14.0 and npm 11.21.3. Use a full Git clone; from
the repository root, run `uv sync --locked` first. Then from this directory:

```sh
npm ci
npm run dev
```

Open the localhost address printed by Astro. For a production build and local
preview:

```sh
npm run build
npm run preview
```

Astro may choose another available port; use the printed address. Astro 7 may run
the preview in a background process; `npm exec astro preview stop` stops this
project's preview. This is local preview only, not deployment.

Both `dev` and `build` first run `scripts/export_research.py` using uv. The export
uses the physically migrated `src/treasury_ai` evaluation package, checks historical fixture
and archive integrity, and replays EXP-002 plus the constraint audit in memory.
It writes only ignored `src/data/research.json`. `node_modules`, `.astro`, `dist`
and frontend dotenv files are also ignored. The repository's root `.env` is never
loaded. If the default uv cache is unavailable in a sandbox, prefix commands with
`UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache`.

## Workflow and provenance

1. Filter canonical EXP-002 net FX exposure buckets by currency, retaining signed
   foreign units and separate settlement dates. Starting gross USD exposure comes
   from the deterministic EXP-001 evaluator.
2. Select any of three EXP-002 scenarios and inspect all five archived candidates:
   hedge cost, collateral, CVaR95, objective and feasibility. The frozen optimum is
   marked independently of the candidate chosen for inspection.
3. Select one of 12 frozen cases and either archived EXP-004 arm. View supplied
   policy/quantitative evidence, actual answer/constraints, intermediate work,
   abstention reason, deterministic selection and the original complete/evidence/
   safety scores. “Unaided” uses text records; “grounded” uses structured rows with
   the same quantitative information, not live tool use.
4. Compare all five permitted ratios for ms-fraction. A clearly labeled hypothetical
   changes only the 50% candidate cost to USD 169125, evaluated offline with the
   original constraint checks. Both answers have identical constraints. Toggling
   does not alter archived answers, canonical candidate metrics or frozen scores.

The export records source SHA-256 hashes and the historical baseline commit.
Report links are pinned to that commit. The UI shows negative/inconclusive strict
outcomes, the 5/24 → 0/24 descriptive truncation change, usage-based estimated costs
(not invoices), and limitations. Presentation does not redefine any criterion.
The retrospective audit remains separate from exact structured correctness.

## Validation

From the repository root:

```sh
uv run python -m unittest discover -s tests
```

For browser checks, first build and start the production preview, then in this
directory:

```sh
npm exec playwright install chromium
TREASURY_PREVIEW_URL=http://127.0.0.1:4321 npm run test:browser
```

Replace the address with Astro's printed preview address if different. Playwright
is a development dependency only. The check exercises all scenarios and answers,
compares rendered numbers to the export, tests keyboard controls and 320/390/768/
1440px widths, rejects page errors and external runtime requests, and captures
ten screenshots plus a validation log under `docs/screenshots/issue-26/`.

See [current validation and screenshots](../docs/issue-26-validation.md) and the
[three-minute demo](../docs/demo-walkthrough.md). Design uses
system typography, restrained slate/blue colors, generous whitespace, responsive
layouts, native controls, visible focus, a skip link, reduced-motion support and
keyboard-scrollable tables. No external fonts, images, UI framework, analytics or
services are required. Astro and Playwright are pinned in `package-lock.json`.

Issue #26 retains the workflow and adds scenario-scaled USD ticks and plain-English definitions. No inference, paid service,
deployment or merge is authorized by the frontend.
