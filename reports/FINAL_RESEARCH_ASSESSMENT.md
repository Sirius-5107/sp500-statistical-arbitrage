# Final research assessment — opportunity generation and regime gating

## Research question

Can statistically qualified same-sector S&P 500 pairs produce executable
net mean-reversion profits, and does a causal market-stress entry gate
improve those profits or risk? This is a retrospective research prototype,
not a validated or deployable trading strategy. Conclusions below apply
to this dataset, universe construction, cost model and prescribed rules.

## What the data actually represent

The cap-20 formation family contains 59,672 candidate pair-month snapshots
(approximately 55,373 eligible for ranking after non-FDR restrictions).
These are repeated observations of pairs across formation months, NOT
independent pairs or guaranteed trades. FDR-qualified control: 275
pair-months across 103 months, 144 completed trades across 2001–2026;
common test calendar 2007–2026 yields 137. Entry threshold, expiry,
portfolio limits, eligibility and costs further constrain results.
Relaxing qualification to raw p<=0.05 produced 1,321 trades and -43.63%
net. Independent first-touch H-E diagnostic counted 22,117 entries,
32,876 valid non-entries and 380 unavailable snapshot paths; these
are noncapital-constrained events, not executable concurrent portfolio
trades. Their weak net economics highlight quality, not just scarcity.

## Evidence map

| Hypothesis | Main observation | Conclusion |
|---|---|---|
| Relax FDR or entry threshold | More trades, worse returns | Volume is not economic edge |
| Enlarge candidate cap | Cap30 + expiry off +10.33% full-history, concentrated in 2008–12 | Exploratory, not robust |
| Shorter formation window | 126 sessions +0.51% on later common calendar, expiry off +0.05% | No durable improvement |
| Alternative direction | Fixed direction and adjusted min worse than original | No replacement |
| Remove expiry | Helps original and cap30, worsens economic ranking and shorter formation | Selection-dependent |
| Rank economic potential | +21.07% full history but five best trades more than total gain | Concentrated, no independent validation |
| Rank correlation only | More trades, negative net | Correlation alone insufficient here |
| Persistence | Qualified spreads visit frozen mean more often short-term yet drift further in normalized units over longer windows | Scale/selection confounding; not proof of universal cointegration decay |
| Match on economic proxy | Qualified independent events less negative but qualified portfolio -4.20% vs rejected -0.49%; paired interval spans zero | No clear incremental economic superiority |
| Market stress gate | All nine gates lower own net return and Sharpe | Proposed risk-off rule fails on this sample |

All analysis reports and exact experiment specifications are linked in
the [report index](README.md). Do not aggregate different date calendars
as though directly comparable.

## Final economic position

Primary C0 and exploratory C30X/ER1 are locked. Common cash start
2006-12-29, first signal 2007-01-03, last mark 2026-07-13:

| Strategy | Completed trades | Net return | Annualized return | Sharpe | Drawdown |
|---|---:|---:|---:|---:|---:|
| C0 | 137 | -0.25% | -0.013% | -0.002 | -4.85% |
| C30X | 151 | +10.10% | +0.495% | +0.292 | -4.15% |
| ER1 | 176 | +9.50% | +0.467% | +0.126 | -17.05% |

ER1 one terminal marked position; other arms no open positions. Idle cash
return assumed zero. Exposure is low and varies; comparing these returns
to an always-invested equity index without adjustment is not equivalent.
The nominal capital-level economics are still weak, and no statistically
robust per-opportunity economic advantage has been demonstrated.

The actual 2x-cost rerun leaves only ungated C30X positive (+1.20%
cumulative, 0.044 Sharpe over almost 20 years). C0 -7.15%, ER1 -0.81%.
Every gated portfolio loses under doubled costs. No new strategy selected.

## Placebo conclusion

All 597 predeclared within-year shifted gate reruns completed. C0 actual volatility/KMeans/HMM mean-daily-return ranks were 49.25th/0.50th/29.65th percentile among their own 199 placebos; corresponding descriptive upper-tail p-values 0.510/0.995/0.705. No evidence that actual timing adds positive economic value. All nine gates underperform their own references. See [actual costs and placebo results](regime/PHASE4_ROBUSTNESS_RESULTS.md).

## What can and cannot be concluded

- The conventional filters identify more statistically plausible
  formation relationships but have not produced durable cost-adjusted
  returns here. FDR is not a profitability filter.
- The specified high-stress entry gate does not add observed economic
  improvement. C0 mean-difference intervals span zero; this does not
  prove all HMM or regime approaches fail in every market.
- The entire historic history has been examined repeatedly; retrospective
  walk-forward controls training leakage but does not undo research-level
  multiple testing or post-hoc selection. C30X and ER1 remain explicitly
  exploratory.
- Current constituents projected backward lack point-in-time membership;
  delisted stocks may be absent. Adjusted daily Yahoo Finance, simplified
  slippage/borrow and short availability, shared securities, small trade
  sample and nonstationarity are substantial limitations. There is no
  genuinely untouched or prospective validation in this phase. No claim
  of survivorship-free data, deployability or profitable alpha.
- Stress-only inversion, new thresholds, further score combinations or
  alternate regimes chosen after this result would be new data-mined
  hypotheses, not confirmatory repairs.

## Closeout and new direction

The predeclared retrospective investigation is now closed after completing cost and placebo tests. Preserve
all strategies and negative results; no further parameter search on this
historical sample. The practical research asset is the audited data-to-
execution pipeline and systematic ablation methodology, not a production
trading signal. A new direction needs a distinct economic mechanism,
tradeable opportunity definition, realistic cost and capacity model,
point-in-time and/or genuinely untouched data, and predeclared falsification
conditions. Decide that direction with the user before training or tuning
anything further. Independent evaluation remains explicitly unresolved
and should be pursued only with verified additional data.
