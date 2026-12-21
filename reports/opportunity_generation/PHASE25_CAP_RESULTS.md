# Phase 2.5 — candidate cap sensitivity, experiment C1

Protocol: Step 3 of `OPPORTUNITY_EXPERIMENT_SPEC.md`. Same input and 2001-02-28 to 2026-07-13 calendar as Q1/E1; the monthly BH correction is recomputed over each candidate family independently. Other trading and qualification rules remain unchanged. This is an exploratory sensitivity comparison, not an optimization exercise.

| Metric | Cap 10 | Cap 20 (control) | Cap 30 | Cap 50 |
|---|---:|---:|---:|---:|
| Tested pair-months | 31,274 | 59,672 | 85,727 | 133,300 |
| Qualified pair-months | 178 | 275 | 326 | 356 |
| Selection months with pairs | 78 | 103 | 95 | 99 |
| Completed trades | 95 | 144 | 157 | 159 |
| Gross P&L / initial NAV | 2.7626% | 7.2933% | 13.7446% | -0.1673% |
| Execution costs | 3.7137% | 5.8229% | 6.6835% | 6.1092% |
| Borrow costs | 1.1603% | 1.7650% | 2.0594% | 1.7636% |
| Net return | -2.1114% | -0.2946% | +5.0017% | -8.0402% |
| Annualized return | -0.0843% | -0.0117% | +0.1930% | -0.3306% |
| Sharpe | -0.0766 | -0.0028 | +0.1410 | -0.2298 |
| Max drawdown | -5.3210% | -4.8527% | -5.8048% | -9.1134% |
| Invested days | 10.03% | 14.88% | 14.81% | 14.58% |
| Gross P&L / entry gross | 15.06 bps | 25.36 bps | 41.56 bps | -0.55 bps |
| Net P&L / entry gross | -11.51 bps | -1.02 bps | +15.12 bps | -26.57 bps |

| Subperiod | Cap 10 | Cap 20 | Cap 30 | Cap 50 |
|---|---:|---:|---:|---:|
| 2001-2007 | -2.99% | -1.06% | -0.08% | -1.10% |
| 2008-2012 | +0.28% | +2.52% | +8.27% | -1.80% |
| 2013-2019 | -1.29% | -2.18% | -1.95% | -3.56% |
| 2020-July 2026 | +1.94% | +0.49% | -1.01% | -1.82% |

Cap 30 leads the displayed historical grid but its gains are concentrated in one broad period and its annualized return is only 0.19%. It does not establish a persistent economic edge. Cap 50 more than doubles the test family vs cap 20 but delivers only 15 additional trades, and gross P&L itself is negative. Candidate sets after monthly FDR are not necessarily nested. Retain cap 20 as the fixed comparison control; cap 30 may be examined later as a predeclared combination candidate, with no profitability claim.

Validation: cap 20 reproduced the original five control ledger/result files byte-for-byte. Every arm passed entry/exit timing, z-boundary, no simultaneous ticker overlap, pair-cap, transaction cost and completed P&L reconciliation checks; no terminal positions. Reproduce with `python scripts/run_opportunity_cap.py`. Detailed ledgers and manifest: `data/results/opportunity_generation/cap_v1/`. Compact comparison: `cap_comparison.csv`.
