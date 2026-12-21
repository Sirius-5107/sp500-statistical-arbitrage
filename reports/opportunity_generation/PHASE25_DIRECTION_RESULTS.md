# Phase 2.5 — regression direction sensitivity, experiment D1

Protocol: Step 5 of `OPPORTUNITY_EXPERIMENT_SPEC.md`. All arms use the frozen 59,672 cap-20 test family, 252-session formation window, monthly BH FDR at 10%, identical costs and full 2001-02-28 to 2026-07-13 calendar. Maximum and corrected-min share the lower-p-value spread construction, while fixed alphabetical ticker_1 uses its own refitted spread. All 15 tests passed, including future-invariance and correction tests; maximum reproduced five control output files byte-for-byte. All portfolios passed timing, entry boundary, no-overlap, pair cap, execution-cost and P&L reconciliation checks; no terminal positions.

| Metric | Maximum (control) | Fixed ticker_1 | Bonferroni-adjusted minimum |
|---|---:|---:|---:|
| Pass monthly FDR | 275 | 509 | 329 |
| Fully qualified pair-months | 275 | 500 | 327 |
| Active selection months | 103 | 128 | 105 |
| Overlap with control pairs | 275 | 275 | 242 |
| Added / lost vs control | 0 / 0 | 225 / 0 | 85 / 33 |
| Completed trades | 144 | 209 | 153 |
| Gross P&L / initial NAV | 7.2933% | 1.3541% | 4.7079% |
| Execution costs | 5.8229% | 8.0255% | 6.0670% |
| Borrow costs | 1.7650% | 2.4590% | 1.7978% |
| Net return | -0.2946% | -9.1305% | -3.1570% |
| Sharpe | -0.0028 | -0.1935 | -0.0796 |
| Max drawdown | -4.8527% | -10.6987% | -7.1069% |
| Invested days | 14.88% | 19.33% | 13.81% |
| Gross P&L / entry gross | 25.36 bps | 3.40 bps | 15.69 bps |
| Net P&L / entry gross | -1.02 bps | -22.93 bps | -10.52 bps |
| Win rate | 46.53% | 42.11% | 43.14% |

| Subperiod | Maximum | Fixed ticker_1 | Adjusted minimum |
|---|---:|---:|---:|
| 2001-2007 | -1.06% | -2.56% | -1.41% |
| 2008-2012 | +2.52% | +0.71% | +2.92% |
| 2013-2019 | -2.18% | -2.33% | -2.01% |
| 2020-July 2026 | +0.49% | -5.19% | -2.60% |

Fixed alphabetical orientation admits more pair-months but performs worse even before costs. Its effect includes changed spread parameters for some overlapping pair-months; it is not a pure p-value ablation. Corrected-min preserves original spread choice but loses 33 control pair-months and adds 85, because 2*min may be greater or smaller than max and monthly BH is recalculated. Neither alternative improves observed economic performance. Retain the maximum-p control. The study remains retrospective; correlation and dependence across pair hypotheses complicate formal FDR guarantees, and no causal/statistical superiority claim is made.

Reproduce: `python scripts/run_opportunity_direction.py`. Detailed ledgers and all p-values, qualification rows, and hashes under ignored `data/results/opportunity_generation/direction_v1/`. Compact `direction_comparison.csv` and `direction_selection_audit.csv` are retained here.
