# Phase 2.5 — qualification expiry sensitivity, experiment X1

Protocol: Step 6 of `OPPORTUNITY_EXPERIMENT_SPEC.md`. User approved expiry on/off, with no change to entry eligibility, frozen entry spread parameters, convergence, stop, twenty-session holding limit, data-failure handling or costs. Same original 275 pair-months and full 2001-02-28 to 2026-07-13 calendar. All 17 tests pass; synthetic rollover tests demonstrate retention after expiry, no new unqualified entries and preserved stop handling. Both portfolios pass timing, entry boundary, eligibility, pair cap, no concurrent ticker overlap, transaction cost, and completed-trade P&L reconciliation checks. Expiry-on reproduces five frozen control files byte-for-byte; no terminal positions.

| Metric | Expiry on (control) | Expiry off |
|---|---:|---:|
| Completed trades | 144 | 144 |
| Gross P&L / initial NAV | 7.2933% | 9.4725% |
| Execution costs | 5.8229% | 5.8693% |
| Borrow costs | 1.7650% | 2.2581% |
| Net return | -0.2946% | +1.3451% |
| Annualized return | -0.0117% | +0.0528% |
| Sharpe | -0.0028 | +0.0445 |
| Max drawdown | -4.8527% | -4.9574% |
| Invested days | 14.88% | 18.39% |
| Average gross exposure | 4.50% | 5.74% |
| Median holding sessions | 8 | 14 |
| Win rate | 46.53% | 52.08% |
| Gross P&L / entry gross | 25.36 bps | 32.79 bps |
| Net P&L / entry gross | -1.02 bps | +4.66 bps |

All 144 pair/signal/entry-date identities match across arms. Among the 54 control expiry exits, 31 improve and 23 worsen in normalized net trade returns. Their mean return changes from -56.54 bps to -41.31 bps (+15.24 bps), median change +30.53 bps, with average holding period rising from 11.24 to 18.35 sessions. Of these 54, expiry-off exits 8 by convergence, 39 by holding limit and 7 by stop. For these matched subsets, the mean normalized return change is +147.44 bps for converged, +27.12 bps for holding limit, -202.05 bps for stopped. Matching is descriptive; sizing and compounding differ even with identical entry identities.

| Subperiod | Expiry on | Expiry off |
|---|---:|---:|
| 2001-2007 | -1.06% | -2.22% |
| 2008-2012 | +2.52% | +5.04% |
| 2013-2019 | -2.18% | -2.00% |
| 2020-July 2026 | +0.49% | +0.69% |

Removing expiry offers a modest historical improvement with longer exposure and higher borrow costs; it does not generate more new trades or robust economic profitability. Most expired trades still did not converge within the unchanged maximum holding period. This motivates testing relationship persistence directly, rather than treating expiry as proof of breakdown. Continue to report the original control; expiry-off is a possible predeclared combination candidate, not a confirmed improvement.

Reproduce: `python scripts/run_opportunity_expiry.py`. Detailed ledgers, matched trades, yearly and exit statistics and hashes are under ignored `data/results/opportunity_generation/expiry_v1/`. Compact `expiry_comparison.csv` and `expiry_matched_diagnostic.json` retained here. Earlier formation-run provenance is tied to its exact archived engine version; restore the F1 commit for byte-identical provenance rather than reusing checkpoints after a source change.
