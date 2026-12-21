# Phase 4.4–4.5 — actual cost robustness, shifted-gate placebo and closeout

## Actual doubled-cost reruns

All 12 frozen strategy/gate combinations re-simulated from the original
common cash start (2006-12-29, first signal 2007-01-03) to 2026-07-13.
One-way execution charge increased from 10 to 20 basis points on
traded leg notional and annual borrow rate from 3% to 6%. NAV, order
sizes, costs and portfolio path recalculated; no fixed-fill subtraction.
No strategy rule, state, threshold or gate changed. All 12 default-cost
compact metrics reproduce original base-cost metrics exactly; C0
full written reference's five ledger files byte-identical. All doubled-
cost ledgers reconcile, including marked terminal positions. Completed
trade counts are unchanged in this run; ER1 ungated/KMeans/HMM each
have one terminal open position, marked, not liquidated.

| Strategy | Gate | Base net return | Double-cost net return | Double-cost Sharpe | Double-cost drawdown |
|---|---|---:|---:|---:|---:|
| C0 | Ungated | -0.25% | -7.15% | -0.267 | -7.83% |
| C0 | Volatility | -1.59% | -4.70% | -0.381 | -6.02% |
| C0 | KMeans | -5.21% | -9.34% | -0.592 | -10.01% |
| C0 | HMM | -3.14% | -6.22% | -0.529 | -6.95% |
| C30X | Ungated | +10.10% | +1.20% | +0.044 | -9.12% |
| C30X | Volatility | -0.88% | -4.46% | -0.288 | -7.94% |
| C30X | KMeans | +0.03% | -5.28% | -0.229 | -11.50% |
| C30X | HMM | -0.15% | -4.06% | -0.258 | -7.14% |
| ER1 | Ungated | +9.50% | -0.81% | +0.013 | -19.93% |
| ER1 | Volatility | -9.30% | -14.72% | -0.287 | -19.51% |
| ER1 | KMeans | +0.56% | -7.67% | -0.089 | -17.19% |
| ER1 | HMM | -10.60% | -16.91% | -0.269 | -23.54% |

Only ungated C30X is positive; its cumulative +1.20% annualizes to a
mere +0.0614%. All gates negative. The originally slightly positive
ER1's double-cost arithmetic mean daily net return/Sharpe can be above
zero while compounded return is negative; they measure different
quantities. See [comparison](double_cost_comparison.csv) and
[subperiods](double_cost_subperiods.csv). Actual results differ modestly
from earlier fixed-fill attribution as expected.

## Primary shifted-gate placebo

Conducted every predeclared run: 199 independent nonzero circular
offsets within each of 20 test-year folds, for each of 3 C0 gate models
(597 full portfolio reruns, seed 5107). For each yearly fold, preserve
the exact allow/block counts and most regime persistence, break
alignment with original signal dates. Constant-gate folds remain
unchanged under shifting. Execute identical baseline portfolio engine,
costs, gate semantics, sizing and first-touch rules. Compact mode omits
filesystem ledgers but uses identical trading simulation and performance
arithmetic; actual default-cost metrics tested for exact equality against
all 12 reference portfolios. Checkpointed deterministically; independently
reconstructed and verified all 597 shifted gate hashes and offsets.
No selecting offsets by returns. Model/trade counts can differ, which is
why these are blocked-day-frequency/persistence placebos, not exact
trade-count-matched controls. These retrospective shifts are not tradable
forecast strategies or independent samples.

| Gate | Actual C0 net | Median placebo net | Placebo net 5th–95th pct | Actual mean-daily-return percentile | Upper-tail empirical p |
|---|---:|---:|---:|---:|---:|
| Volatility | -1.59% | -1.55% | [-4.63%, +1.81%] | 49.25 | 0.510 |
| KMeans | -5.21% | -1.65% | [-4.32%, +1.17%] | 0.50 | 0.995 |
| HMM | -3.14% | -2.26% | [-5.18%, +0.07%] | 29.65 | 0.705 |

Primary endpoint mean daily net portfolio return. Percentile is fraction
of placebo outcomes <= observed; empirical upper-tail rank uses (1 +
number >= observed)/200, descriptive under the restricted shifting
scheme. No gate outperformed its median placebo in mean daily return,
let alone gave evidence of positive timing value. KMeans exceeded only
one of 199 placebo draws by that endpoint. Median placebo completed trade
counts 63/93/66 vs actual 60/85/61 respectively. Percentiles are not
simultaneous guarantees or evidence of general causal harm; shared
market data, nonstationarity, prior exploration and shifts that preserve
only within-fold persistence affect interpretation. Primary earlier
paired 98.33% intervals also span zero for all three gates.

[Placebo summary](placebo_summary.csv),
[compact all 597 outcomes](placebo_distribution.csv). Full detailed
runs/offsets/hashes and actual doubled-cost ledgers under
data/results/phase4_v1/robustness/, ignored by Git. 6 workers on local
machine; 597 simulations completed in about 100 seconds after cost runs
and process startup. This is observed runtime, not a guarantee.
37 automated tests pass, including actual cost application, compact
simulation equality and deterministic fold-preserving placebo offsets.

## Decision

Predeclared robustness tests complete; the proposed high-stress gate is
not supported. No regime model or challenger is a validated replacement
for the original control. Close the experiment rather than reversing the
gate or tuning the states on this history. The project-level conclusion
and outstanding limitations are in the [final assessment](../FINAL_RESEARCH_ASSESSMENT.md).
Genuinely independent, point-in-time evaluation is not complete and not
claimed. No new dataset, trading signal or opportunity combination was
introduced.

Reproduce from saved phase4_v1 model/evaluation artifacts:
python scripts/run_regime_robustness.py --workers 6
python scripts/analyze_regime_robustness.py
python -m pytest -q tests
