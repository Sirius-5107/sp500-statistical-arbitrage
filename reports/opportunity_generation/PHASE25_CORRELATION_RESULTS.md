# Phase 2.5 — K1 correlation-only selection

## Design

User approved both arms in [Step 8](../../OPPORTUNITY_EXPERIMENT_SPEC.md).
Use the same frozen 59,672 candidate-month cap-20 family and calendar as R1.
Bridge ranks R1's non-FDR eligible pool by formation daily log-return
correlation, retaining its original p-chosen spread orientation, half-life
and operational filters and original execution priority. Pure ranks the
same family by correlation without a cointegration or half-life filter
or p-chosen direction: fit alphabetical log-price OLS using formation data
only, retain the original positive hedge ratio bounds and minimum spread
variation/observations. Pure uses 1-correlation in the engine's legacy
priority field, not an adjusted p-value. Both select top three valid pairs
per month, tie by pair ID. No changes to execution, sizing, stops, expiry
or costs. The pure arm changes multiple statistical dependencies jointly;
the bridge isolates selection score relative to R1 (not versus the control).

## Results (2001-02-28 to 2026-07-13)

| Arm | Pair-months | Completed trades | Gross P&L | Net return | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | 275 | 144 | +7.29% | -0.29% | -0.003 | -4.85% |
| Correlation bridge | 918 | 290 | +9.37% | -6.76% | -0.153 | -10.35% |
| Pure correlation | 918 | 301 | +10.87% | -5.86% | -0.137 | -9.43% |

P&L is normalized to initial equity, including all execution/borrow charges
for net return. No terminal open positions. Median selection return
correlations: 0.8261, 0.9091, 0.9110 respectively. Both alternatives select
only 6 pair-months passing the original FDR test. Execution/borrow charges
are 5.82%/1.76%, 11.41%/4.72% and 11.76%/4.97% of initial equity,
respectively. High correlation increases turnover and gross gains modestly,
but the added costs dominate. Pure and bridge outperform R1 statistical
and blended ranking in cumulative net terms, not the control or R1 economic
ranking. Original control reference reproduced byte-for-byte in R1 and
reverified against its immutable ledger; K1 does not re-run that reference.
Both new arms reconcile independently. 22 automated tests pass, including
pure ranking's invariance to p-values and appended future prices.

## Decision

Neither alternative replaces the control. Correlation alone is not
sufficient here; this does not prove that cointegration is necessary for
profitable pairs trading. The test is sample-, signal- and cost-dependent,
with current-constituent bias and a repeatedly explored historical sample.
Proceed to direct persistence diagnosis.

Reproduce after R1: python scripts/run_opportunity_correlation.py.
[Compact comparison](correlation_comparison.csv). Full generated arm ledgers
and manifest are in data/results/opportunity_generation/correlation_v1/.
