# Issue #24 — local Astro showcase validation

Validated 2026-12-07 on `codex/issue-24-astro-showcase`, based on merged PR #23 at
`97ef30d124dc275c358c2d75e746e2d2285cc3ec`.

The frontend adds one static Astro page with a coherent exposure → candidate →
archived policy → constraint-audit workflow. System typography, a restrained
palette, whitespace and responsive cards provide an original Apple-inspired
visual hierarchy. No historical file, hash, source implementation or result is
edited. Setup and reproduction commands are in [frontend/README.md](../frontend/README.md).

## Checks and results

- **Python:** `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache uv run --no-project python
  -m unittest discover -s tests` — **82 tests passed** (5.696 seconds). Four new
  tests verify canonical buckets/candidates, all 24 archived answers and scores,
  isolated hypothetical data, preserved negative outcomes and deterministic
  source-hashed export. All earlier tests remain unchanged.
- **Production:** `UV_CACHE_DIR=/tmp/treasury-ai-lab-uv-cache npm run build` —
  passed; one static route. Astro 7.4.14, Playwright 1.65.2, Node 26.14.0 and npm
  11.21.3. Node lockfile committed; generated data/build/dependencies ignored.
- **Browser:** production preview at `http://127.0.0.1:4324`, followed by
  `TREASURY_PREVIEW_URL=http://127.0.0.1:4324 npm run test:browser` — **157 assertions
  passed**, eight screenshots. [Machine-readable results](screenshots/issue-24/validation.json).
  All three candidate scenarios and all 24 case/arm answers were exercised against
  the export, including failures and abstentions. No console/page errors or
  external runtime requests.
- **Keyboard:** first-stop skip link, Enter on candidate buttons, arrow-key arm
  radios, Space on the hypothetical switch and arrow-key horizontal table scroll
  passed. Native labeled select controls, fieldset/legend, visible focus, live
  policy status and reduced-motion handling are included.
- **Responsive:** no page-level horizontal overflow at widths 1440, 768, 390 and
  320px. Mobile tables scroll within labeled, focusable regions, with guidance and
  sticky audit row labels. Desktop and mobile captures were visually inspected.
- **Scientific display:** $22.55M starting gross exposure; economic 25% optimum
  (cost $112750, collateral $281875, CVaR95 $1636500, objective $988860); original
  case-specific answers, evidence and selection; 7/8 exact vs 8/8 grid-equivalent
  apply cases per arm; abstentions N/A; hypothetical 50% cost $169125 admits 50%
  only under the reference. These values are read/exported from canonical sources
  or computed by the original deterministic evaluator at build time. Browser code
  only changes visibility/selection, never financial values or policy checks.
- **Research summary:** EXP-003/004 strict outcomes remain negative/inconclusive;
  complete multi-step scores U/G remain 2/4 vs 3/4 and 3/4 vs 3/4 respectively.
  Observed truncations are 5/24 vs 0/24. Rounded cache-adjusted cost estimates are
  $0.1783 and $0.1813, labeled not invoices. No causal or superiority claim.
- **Preservation:** all **349 pre-existing tracked files** match the starting merge
  byte-for-byte, including EXP-001–004, failed-run archives, manifests, frozen
  source/tests and the constraint audit. `.env` remains ignored and untracked;
  credentials were never loaded or printed. No historical approval claim changed.
  Root README, AGENTS.md and .gitignore are untouched. `git diff --check` passed.

Only local offline calculations, mock-based existing tests, dependency installation,
static build and localhost browser requests were used. No model inference, paid
service, deployment, backend, new financial module or merge. Stop for investigator
review in a draft PR.

## Screenshots

### Desktop overview

![Desktop overview](screenshots/issue-24/desktop-overview.png)

### Candidate comparison

![Desktop candidate comparison with the 25% optimum](screenshots/issue-24/desktop-comparison.png)

### Archived policy and frozen failure

![Archived grounded response with correct selection and failed exact criterion](screenshots/issue-24/desktop-policy.png)

### Labeled hypothetical counterexample

![Reference and model feasible sets diverge in the hypothetical](screenshots/issue-24/desktop-hypothetical.png)

### Negative and inconclusive findings

![Original research outcomes and limitations](screenshots/issue-24/desktop-findings.png)

### Mobile overview

![Mobile overview](screenshots/issue-24/mobile-overview.png)

### Mobile abstention

![Archived infeasibility abstention on mobile](screenshots/issue-24/mobile-abstention.png)

### Mobile audit and keyboard focus

![Scrollable audit table with visible keyboard focus on mobile](screenshots/issue-24/mobile-audit.png)
