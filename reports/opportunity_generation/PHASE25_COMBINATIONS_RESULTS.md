# Phase 2.5 — B1 limited combinations

## Fixed comparisons

User approved exactly three combinations in [Step 11](../../OPPORTUNITY_EXPERIMENT_SPEC.md):
cap 30 + expiry off, 126-session formation + expiry off, economic ranking
+ expiry off. The pair snapshots and calendar are saved exact inputs from C1,
F1 and R1. Removing qualification expiry only prevents administrative exits
of existing positions; new entries still require current-month selection.
Stop, convergence, 20-session maximum, costs and constraints unchanged.
No further combinations were searched. Original 252-session control is
-0.29%, Sharpe -0.003, MDD -4.85%; expiry-off control +1.35%, Sharpe 0.045,
MDD -4.96%. Both use full calendar; 126-session formation starts 2002-01-31.

## Results

| Selection | Expiry | Completed trades | Net return | Sharpe | Max drawdown |
|---|---|---:|---:|---:|---:|
| Cap 30 | On | 157 | +5.00% | 0.141 | -5.80% |
| Cap 30 | Off | 156 | +10.33% | 0.259 | -4.15% |
| 126 sessions | On | 104 | +0.51% | 0.025 | -5.40% |
| 126 sessions | Off | 104 | +0.05% | 0.007 | -6.87% |
| Economic ranking | On | 210 | +21.07% | 0.185 | -17.05% |
| Economic ranking | Off | 201 | +6.45% | 0.074 | -17.09% |

Economic on/off have one/two open positions at endpoint, respectively;
marked net P&L includes them, no liquidation assumed. Others have none.
All new arms pass ledger timing, position/notional accounting and
non-expiry checks; original control's previously exact R1 ledger reverified.
25 synthetic automated tests passed after H-E additions.

| Selection | Expiry-off annualized return | Gross marked P&L (% initial equity) | Top 5 completed trade P&L (% initial equity) |
|---|---:|---:|---:|
| Cap 30 | +0.389% | +19.77% | +6.96% |
| 126 sessions | +0.002% | +5.47% | +5.95% |
| Economic ranking | +0.247% | +20.01% | +26.92% |

Economic expiry-off net terminal contribution +2.12% initial equity.
Its five best completed trades exceed its entire net return, as with
the original economic arm. Removing the five contributions is attribution,
not a hypothetical re-run. Cap 30 expiry-off's five best account for
~67% of its total gain; removing their realized contribution leaves +3.37%
initial-equity P&L, but the period concentration is still severe.

## Subperiods and expiry matches

| Combined arm | 2001–07 | 2008–12 | 2013–19 | 2020–26 |
|---|---:|---:|---:|---:|
| Cap 30 + expiry off | -0.33% | +13.05% | -1.86% | -0.23% |
| 126 + expiry off | -0.43% | +3.95% | -0.80% | -2.56% |
| Economic + expiry off | +0.29% | +13.32% | -2.69% | -3.75% |

Subperiods are compounded marked returns; partial first and last years.
Cap 30 combined improves over its base primarily in 2008–12 (+8.27%
with expiry on). None of the combinations has positive return in all
subperiods. Matched completed entries: cap30 154, formation126 101,
economic 198. Of base expiry exits matched in off-arm (51/30/103),
8/8/13 later converged, 8/11/8 stopped, 35/11/82 hit max hold.
Mean matched expiry net-return changes +40.78/-26.71/-9.88 bp,
respectively (matches descriptive, not causal; path-dependent overlap).

## Decision

Cap30 + expiry off is an exploratory secondary comparator worth freezing
for future evaluation, not a validated control: cumulative +10.33%
over 25 years translates to +0.389% annualized, Sharpe only 0.259,
strong temporal and trade concentration, current-constituent bias and
repeated historical exploration. The two other combinations deteriorated.
Expiry removal is selection-dependent, not universally beneficial.
Do not optimize more combinations against this same sample. Keep the
original control for planned causal regime filters; consider a secondary
frozen challenger only as explicitly exploratory, then independent
evaluation and validation if data permit. No regime fitted yet.

Reproduce: python scripts/run_opportunity_combinations.py (requires saved
C1/F1/R1 outputs). [Comparison](combination_comparison.csv),
[subperiods](combination_subperiods.csv), [matched entries](combination_matched_entries.csv).
Full new ledgers and manifest in data/results/opportunity_generation/combinations_v1/.
