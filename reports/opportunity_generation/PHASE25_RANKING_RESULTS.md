# Phase 2.5 — R1 continuous pair ranking

## Question and design

Can selecting pairs on relative statistical strength or economically meaningful convergence potential, instead of an absolute FDR gate, improve opportunity quality? Predeclared protocol in [Step 7](../../OPPORTUNITY_EXPERIMENT_SPEC.md). The original 20-candidate-per-sector test family has 59,672 observations; 55,373 survive the remaining non-FDR filters. Each alternative selects precisely three pairs per month across sectors (918 pair-months, 306 months), without a minimum FDR or proxy gate. The same frozen spread direction, engine, costs, 2-sigma entry, expiry and exits are used. Statistical score ranks monthly BH-adjusted p-values, economic score ranks estimated 20-session convergence in gross-exposure units minus estimated costs, and the blend averages both monthly percentile scores. The relative statistical score is not an absolute significance test. The original control retains its FDR gate and variable capacity, so comparisons against it conflate ranking and capacity; comparisons among the three alternatives isolate ranking at fixed capacity. Original signal-priority rule also remains in force.

## Results (2001-02-28 to 2026-07-13)

| Arm | Pair-months | Completed trades | Net cumulative return | Sharpe | Max drawdown | FDR passes |
|---|---:|---:|---:|---:|---:|---:|
| Control | 275 | 144 | -0.29% | -0.003 | -4.85% | 275 |
| Statistical only | 918 | 433 | -26.64% | -0.547 | -28.05% | 184 |
| Economic only | 918 | 210 | +21.07% | +0.185 | -17.05% | 1 |
| Equal blend | 918 | 300 | -23.11% | -0.239 | -32.20% | 21 |

Economic and blend each have one additional open position at the endpoint, marked to market, not liquidated. Their entry counts are 211 and 301. All 19 synthetic tests passed; the five original control files reproduce byte-for-byte. All arm ledgers pass timing, exposure/position, cost, qualification and accounting checks, including independent terminal-mark reconciliation to within 1e-10 of initial equity.

## Diagnostics

| Arm | Median adjusted p | Median fitted half-life (sessions) | Median log-spread SD | Gross marked P&L (% initial equity) |
|---|---:|---:|---:|---:|
| Control | 0.0478 | 4.18 | 0.0279 | +7.29% |
| Statistical | 0.4405 | 5.88 | 0.0259 | -7.51% |
| Economic | 0.9853 | 15.87 | 0.0912 | +34.79% |
| Blend | 0.8389 | 9.92 | 0.0636 | -10.52% |

All eligible candidate proxies were positive; this proxy is not a profitability test. It favors spread variation and estimated convergence potential, not evidence of stationarity. The economic arm's selected half-lives are actually longer than the control. Its 0.76% annualized return, 0.185 Sharpe, and 17.05% drawdown offer weak risk-adjusted evidence despite its cumulative gain. Five best completed trade P&Ls sum to +29.47% of initial equity, while the entire portfolio gain is +21.07%; subtracting their realized contribution leaves -8.40% (an attribution, not a counterfactual backtest). The economic arm's completed net P&L is concentrated in Information Technology (+17.68% of initial equity) and Financials (+8.86%). Its terminal open net contribution is +1.01%.

| Arm | 2001–07 | 2008–12 | 2013–19 | 2020–26 |
|---|---:|---:|---:|---:|
| Control | -1.06% | +2.52% | -2.18% | +0.49% |
| Statistical | -13.04% | +0.64% | -8.50% | -8.39% |
| Economic | +13.71% | +8.49% | -4.71% | +2.99% |
| Blend | -13.14% | -12.30% | -0.64% | +1.58% |

Subperiod returns compound within each period; first and last years are partial.

## Decision

No control replacement. Statistical-only and equal-blend rankings fail economically. Economic-only is an exploratory lead, not a validated strategy: just 1/918 passes FDR, strong concentration, low Sharpe, higher exposure (37.11% of days invested vs 14.88% control), survivorship bias, simplified costs, and repeated exploration on the same historical sample. It cannot confirm that cointegration decays; that requires a direct forward persistence study. Next: correlation-based comparison, then direct persistence measurements, then limited predeclared combinations. No regime fitting yet.

Reproduce via:
- python scripts/run_opportunity_ranking.py
- python scripts/analyze_ranking_outcomes.py

Compact evidence: [comparison](ranking_comparison.csv), [selection audit](ranking_selection_audit.csv), [marked diagnostics](ranking_marked_diagnostic.csv). Full generated outputs, including scored pools, yearly results, manifests and ledgers, remain in data/results/opportunity_generation/ranking_v1/ (ignored by Git).
