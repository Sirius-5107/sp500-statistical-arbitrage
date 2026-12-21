# Entry-rule and accounting audit

The timing-corrected reconstructed baseline (275 qualified pair-months,
150 trades) was audited without editing its engine or replacing its results.

## Independent checks

- Replayed all orders using actual open-panel prices, signed quantities,
  10 bp execution costs and 3% annualized daily short borrow. Maximum daily
  equity discrepancy: 4.22e-15. Final equity: 1.0169190082014812. No open
  holdings remained; no incorrect opening fill prices or missing active
  closing prices were found.
- Independently refitted all 275 selected spreads using the 253 closing
  observations ending on each selection date. The saved intercept, hedge
  ratio, residual mean and standard deviation matched exactly.
- No selection/signal timing violations, entry-signal/fill timing violations,
  or entry signal outside the specified 2 <= |z| < 4 region. Every entry
  occurred in the month following selection. Signal z-score maximum
  absolute discrepancy: 6.57e-14.

## Historical bug hypothesis

The committed baseline report explicitly describes a correction preventing
entry at or beyond the stop boundary and preventing repeat entries before
the spread resets. We tested these rules by modifying the engine source
in memory, on the same reconstructed pair and price panels. These variants
are diagnostics, not recovered historical implementations or new baselines.

| Entry rule | Trades | Net return | Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| Current timing-corrected implementation | 150 | +1.6919% | +0.0555 | -4.0411% |
| No upper entry limit | 152 | -0.4489% | -0.0073 | -5.0276% |
| No reset requirement | 178 | -2.8912% | -0.0730 | -4.7986% |
| Both permissive rules | 254 | -6.6220% | -0.1747 | -8.8993% |
| Disarm when stop boundary crossed | 146 | -0.9866% | -0.0241 | -5.3742% |

The permissive rules produce the same pattern as the remembered older 274-
trade, -10.07% result, but cannot establish the exact historical cause.

## Remaining issues

The existing state machine does not disarm when an armed spread jumps
straight beyond the stop threshold. It may then enter when the spread
returns to the interval [2, 4) in absolute value without first resetting
below 2. Six current entries follow a prior close beyond the stop boundary.
One was CCL/NCLH on April 6, 2020 (signal April 3, prior close z=4.837,
signal z=3.848), contributing +2.4287% of initial portfolio capital.
The aggregate net P&L excluding that trade arithmetically is -0.7368%;
this is not a resized portfolio rerun. The separate disarm diagnostic
demonstrates that the first-touch interpretation is economically material.

Three valid close signals opened beyond the stop; 26 opened inside the entry
boundary. The frozen specification uses close signals and next-open market
execution, so these gaps are not automatically implementation errors. Any
open-price cancellation rule must be separately specified.

Missing-price accounting is unsafe in the general case: portfolio_value
omits the value of a pair if either price is invalid, while borrow charges
can propagate NaN. Neither missing active open nor missing active close
observations were found on this reconstructed run. The first qualification
month begins without processing the preceding month-end close; its two
initial signals were inside the entry boundary, so this startup issue did
not affect those entries. Monthly re-arming also needs explicit semantics.

Diagnostic results are in `data/results/entry_rule_audit/`. The original
positive reconstructed result is preserved. A strict first-touch rule
should be selected for its research definition before further model
experiments, not on retrospective performance.
