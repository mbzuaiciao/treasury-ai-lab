# Treasury AI Lab

AI-assisted corporate treasury decision support, evaluated on a synthetic FX
portfolio. Deterministic Python calculates exposure and hedge choices; archived
language-model answers interpret policy and cite evidence. A static Astro showcase
lets a reviewer inspect the workflow and its failures.

**Archived research, synthetic data. No live AI, bank connection, payments or
trading.** Nothing is deployed, and the project does not establish an AI advantage.

![Corporate treasury research workspace](docs/screenshots/issue-26/desktop-overview.png)

## What was measured

| Evidence | Observed result |
| --- | --- |
| [EXP-001: FX stress baseline](experiments/001-fx-stress.md) | $22.55M gross residual exposure; full hedge removes modeled spot sensitivity under certain, costless assumptions. |
| [EXP-002: constrained hedging](experiments/002-constrained-fx/report.md) | 25% additional hedge minimizes the frozen economic objective at $988,860; the certain, costless control selects 100%. This is a grid result, not a market optimum. |
| [EXP-003: corrected policy pilot](experiments/003-policy-interpretation/runs/exp003-meta-issue14-20261207-01/report.md) | Complete multi-step correctness: unaided 2/4, grounded 3/4; 5/24 responses truncated. Strict outcome: negative or inconclusive. |
| [EXP-004: output-budget follow-up](experiments/004-output-budget/runs/exp004-meta-issue19-20261207-01/report.md) | Complete multi-step correctness: 3/4 in each arm; 0/24 truncated. Strict outcome remains negative or inconclusive; a temporal repeat does not establish causality. |
| [Retrospective constraint audit](experiments/004-output-budget/retrospective-constraint-audit/report.md) | Each arm: 7/8 exact constraint matches, 8/8 equivalent feasible sets on the frozen grid. Four abstentions per arm are N/A. Grid equivalence does not replace the original score. |

The unaided baseline gets financial facts as text records; the grounded arm gets
the **same facts** as structured rows. Frozen complete correctness checks the
required constraints or abstention reason and, for multi-step cases, intermediate
work. Evidence attribution and policy safety are separate measures. Failed earlier
runs and [their validation history](experiments/003-policy-interpretation/validation.md)
remain preserved.

## Run the showcase locally

Prerequisites: Git with full repository history, Python 3.11+, **uv**, and Node.js
compatible with Astro 7 (**22.23.4+**) with npm. Validated with Python 3.14.2,
Node 26.14.0 and npm 11.21.3. Dependencies install on first setup; the resulting
showcase runs locally without inference, credentials or remote runtime requests.

From a clean clone:

```sh
git clone https://github.com/mbzuaiciao/treasury-ai-lab.git
cd treasury-ai-lab
uv sync --locked
cd frontend
npm ci
npm run dev
```

Open the localhost URL printed by Astro. For the production build and preview,
run from `frontend/`:

```sh
npm run build
npm run preview
```

Use the printed port; Astro may select another available port. Stop a background
preview with `npm exec astro preview stop`. These commands do not deploy anything.
Both development and build first verify and export the canonical research data.
See [frontend details](frontend/README.md) and the [three-minute demo](docs/demo-walkthrough.md).

## Architecture and verification

```text
src/treasury_ai/   Decimal FX engine, offline evaluators, archived runner source
experiments/      Frozen protocols, synthetic fixtures, manifests and original results
frontend/         Static Astro pages from a verified Python data export
tests/           Current package checks and unchanged historical-suite invocation
tools/           Disposable pinned-checkout verification
```

The browser selects precomputed outputs; it does not recalculate financial results.
Python implementations physically live in `src/treasury_ai`; root wrappers are
removed. Historical runners are disabled in the current package. No runtime Python
dependencies are required. From the repository root:

```sh
uv run python -m unittest discover -s tests
uv run python -m treasury_ai.exp003_v2 --self-check
```

The suite checks current output equivalence and runs the unchanged original suite
in a disposable pinned Git checkout. A full clone is required: provenance uses
original Git objects, not replacement hashes. Historical research files and
experimental results remain byte-for-byte unchanged. Historical commands in old
reports apply to their original tree; see [source layout and exact reproduction](docs/source-layout.md).
The [pre-migration README](https://github.com/mbzuaiciao/treasury-ai-lab/blob/2921b851e431b4738185cd1c69b986d3b6e1a8ae/README.md)
remains available at the pinned original commit.

[Validation and screenshots](docs/issue-26-validation.md) cover the build, browser,
clean-clone startup and archive comparisons. [AGENTS.md](AGENTS.md) defines the
research and contribution rules.

## Limits

One fictional portfolio, a five-point hedge grid, illustrative probabilities and
costs, public fixtures and one completion per case and arm. CVaR95 means average
loss in the worst 5% of modeled outcomes, weighted by probability. Timing of margin
calls, counterparty risk, forward points and discounting are omitted. Non-dated
model snapshots and temporal comparisons limit interpretation. This is a research
showcase requiring human review, not operational treasury software or financial
advice. No new experiments, paid inference, deployment or merge are part of this
portfolio update.
