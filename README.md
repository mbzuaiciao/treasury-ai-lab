# Treasury AI Lab

Research-oriented prototype for reliable AI-assisted corporate treasury decisions.

## Initial scope

Start with a synthetic multinational company's foreign-currency receipts, payments and existing forwards. Calculate net exposures by currency and maturity bucket; compare candidate hedge ratios under deterministic FX shocks. Keep calculations outside the language model. Recommendations require human review; no trading or payments are executed.

## Research question

Can a tool-grounded language model produce more accurate, policy-compliant and evidence-supported hedge recommendations than an unaided model or a deterministic policy?

Compare three approaches on the same frozen scenarios:
1. Deterministic rule-based baseline.
2. LLM without numerical tools.
3. LLM with risk-engine outputs and evidence references.

Measure numerical accuracy, policy violations, evidence correctness and stressed residual exposure. Report failures as well as successes. Do not claim improved hedge performance without measured evidence.

## First milestone

Implement a small reproducible FX calculator and unit tests, then build a synthetic evaluation set before integrating any model. Include existing hedge direction, currency units and maturity; avoid mixing exposures across maturity buckets. Simplify forward valuation to undiscounted settlement cash flows with explicit assumptions. Liquidity forecasting, investments, compute procurement, accounting and UI are later extensions.

## Status

Initial project setup. No experimental results, live financial data or model integration yet. This is research software, not financial advice.
