# Phase 2.5 — qualification sensitivity, experiment Q1

Protocol: OPPORTUNITY_EXPERIMENT_SPEC.md. Historical exploratory comparison, not a fresh holdout. All arms use the frozen 502-stock reconstruction, same cap of 20 per sector, same trading rules/costs, 2001-02-28 through 2026-07-13 (6,379 NAV observations). The 10% arm reproduces the original control orders, trades, daily positions, equity and metrics byte-for-byte. Ten pre-existing automated tests pass.

## Funnel

Of 521,504 candidate pair-months, 133,300 have cointegration tests, 59,672 reach cap-20 screening. All 59,672 tests succeeded. The 10% FDR rule admits 275. Removing FDR alone admits 55,098 additional pair-months; removing half-life, hedge ratio or spread variation individually admits zero additional pairs. 103/306 selection months have qualified observations. Counts describe pair-months, not independent statistical observations.

## Results

| Metric | FDR 10% | FDR 20% | Raw p <= 0.05 |
|---|---:|---:|---:|
| Qualified pair-months (full formation history) | 275 | 644 | 3,577 |
| Qualified pair-months within common start | 275 | 644 | 3,573 |
| Completed trades | 144 | 257 | 1,321 |
| Gross P&L / initial NAV | 7.2933% | 7.3825% | 7.7879% |
| Execution costs / initial NAV | 5.8229% | 9.8234% | 38.8086% |
| Borrow costs / initial NAV | 1.7650% | 3.1271% | 12.6081% |
| Net return | -0.2946% | -5.5680% | -43.6288% |
| Annualized return | -0.0117% | -0.2261% | -2.2394% |
| Sharpe (zero cash rate) | -0.0028 | -0.1064 | -0.5568 |
| Maximum drawdown | -4.8527% | -10.2856% | -46.5647% |
| Average gross exposure | 4.50% | 8.49% | 44.12% |
| Invested days | 14.88% | 22.28% | 84.09% |
| Win rate | 46.53% | 41.63% | 44.89% |
| Net P&L / total entry gross | -1.02 bps | -11.45 bps | -22.54 bps |
| Gross P&L / total entry gross | 25.36 bps | 15.18 bps | 4.02 bps |
| Open positions at end | 0 | 0 | 0 |

| Subperiod | FDR 10% | FDR 20% | Raw p <= 0.05 |
|---|---:|---:|---:|
| 2001-2007 | -1.06% | -3.13% | -18.76% |
| 2008-2012 | +2.52% | -1.53% | -4.96% |
| 2013-2019 | -2.18% | -2.99% | -13.21% |
| 2020-July 2026 | +0.49% | +2.05% | -15.88% |

The broader screen produces many more trades but very little additional aggregate gross P&L; greater costs, weaker gross P&L per dollar entered, and worse risk-adjusted returns overwhelm it. Raw p is an exploratory diagnostic, not a multiple-testing-controlled discovery claim. Portfolio simulations differ in exposure, compounding and competing signals, so this is not an isolated causal estimate of the quality of marginal pairs. No superiority significance claim. Regime model fitting remains postponed.

Reproduce: `python scripts/run_opportunity_qualification.py`. Results under `data/results/opportunity_generation/qualification_v1/` include arm ledgers, comparison, yearly and exit-reason CSVs, audit and input/code hashes. No raw data committed or uploaded. GitHub branch still points at the old upstream snapshot; local branch contains changes only.
