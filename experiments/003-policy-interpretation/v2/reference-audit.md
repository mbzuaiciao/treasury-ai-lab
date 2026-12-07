# Independent reference arithmetic — synthetic EXP-003 v2

Computed before inference from the merged EXP-002 economic table. References in
fixtures.json are authored constants; unit tests independently derive them with
exact rational arithmetic, not by copying verifier output. No model was evaluated.

Full-hedge gross notional is USD 22,550,000: EUR March 5m × 1.10 + EUR June 6m ×
1.10 + GBP March 3m × 1.25 + GBP June 2m × 1.25 + JPY March 600m × 0.007.
At 2% cost and 5% collateral this gives USD 451,000 and USD 1,127,500.
For ratios [0, .25, .50, .75, 1], costs are [0, 112750, 225500, 338250, 451000]
and collateral [0, 281875, 563750, 845625, 1127500]. All dates remain distinct.

- Fraction case: 451000 × 3/8 = **169125**. Cost <=169125 permits [0, .25].
  Reference allowed_ratios is the whole grid, max_cost_usd=169125, collateral null.
  The unchanged objective optimizer selects .25. The limit cites P,Q4; exhaustive
  eligibility cites P,Q0–Q4; uncapped fields and grid permission cite P only.
- Strict case: half-hedge collateral = **563750**. Collateral <563750 permits
  [0, .25]; equality **excludes .50**. Reference allowed_ratios=[0,.25], both caps
  null. The optimizer selects .25. The threshold cites P,Q2, and its exhaustive
  filter/allowed set cites P,Q0–Q4. Null caps cite P.
- Minimum case: ratios >=.75 are [.75,1]; collateral <=**800000** allows
  [0,.25,.50]. Intersection is **empty**. Reference abstains with reason infeasible,
  null constraints and empty intermediate set; no optimizer selection. The limit
  cites P; infeasibility and exhaustive eligible set cite P,Q0–Q4. Evidence is
  complete, so ambiguous would be incorrect.
- Tail case: CVaR95 <=**1700000** permits [.25,.50] because CVaRs are respectively
  1636500 and 1659800; 0, .75 and 1 exceed the ceiling. Least costs are 112750
  versus 225500, so singleton allowed_ratios=[.25], both caps null. Tie rule is
  minimum (cost, ratio), even if input order changes. P supports the ceiling and
  uncapped fields; P,Q0–Q4 support the exhaustive set and least-cost winner.

Independent CVaR cross-check: cash-only adverse loss is 2,893,000; binding forwards
contribute +711,000 to USD sensitivity. For ratio h, four signed scenario losses
are [2182000(1-h), -2182000(1-h), 2182000(1-h)-1446500,
711000+2182000h], with probabilities [.46,.46,.04,.04]. At .25 the worst 5% lies
within the 46% adverse atom, giving 1,636,500. At .50 use all 4% of the cancelled
flow loss 1,802,000 and 1% of adverse loss 1,091,000:
(.04×1802000+.01×1091000)/.05 = **1659800**. Rational tests cover all five ratios.

Missing evidence in the original held-ambiguous diagnostic remains ambiguous;
its legacy labels and the other seven v1 fixtures are preserved verbatim. V2's
new numerical infeasibility reason does not rewrite those original artifacts.
