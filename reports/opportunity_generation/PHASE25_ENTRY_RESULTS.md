# Phase 2.5 — entry threshold sensitivity, experiment E1

Approved by user after qualification results. Fixed original 275 pair-months, identical 2001-02-28 to 2026-07-13 evaluation, same costs, stop, exits, expiry, and portfolio constraints. Entry and rearm boundary changed together. All 11 automated tests pass; baseline 2.0 arm reproduced five ledger/results files byte-for-byte. Every arm passed trade timing, signal threshold, no overlapping holdings, portfolio pair cap, execution-cost and completed-trade P&L reconciliation checks. No terminal positions.

| Metric | 1.5 sigma | 2.0 sigma (control) | 2.5 sigma |
|---|---:|---:|---:|
| Completed trades | 183 | 144 | 102 |
| Gross P&L / initial NAV | 5.9534% | 7.2933% | 3.4978% |
| Execution costs | 7.2995% | 5.8229% | 4.1176% |
| Borrow costs | 2.3919% | 1.7650% | 1.1759% |
| Net return | -3.7380% | -0.2946% | -1.7957% |
| Sharpe | -0.0903 | -0.0028 | -0.0587 |
| Maximum drawdown | -7.2751% | -4.8527% | -5.0299% |
| Invested days | 19.03% | 14.88% | 10.61% |
| Win rate | 49.18% | 46.53% | 37.25% |
| Gross P&L / entry gross | 16.49 bps | 25.36 bps | 17.08 bps |
| Net P&L / entry gross | -10.35 bps | -1.02 bps | -8.77 bps |
| Mean-reversion exits | 62 | 39 | 20 |
| Stop exits | 30 | 31 | 31 |
| Expiry exits | 54 | 54 | 41 |
| Holding-limit exits | 37 | 20 | 10 |

A lower threshold improved trade count and win rate but reduced gross P&L per gross dollar traded and worsened costs, drawdown, and net return. The higher threshold traded less but did not improve net profitability. Entry selection changes trade timing, not just inclusion, so the simulated portfolios are not nested. Results are retrospective sensitivity comparisons, not parameter-optimization evidence.

Reproduce: `python scripts/run_opportunity_entry.py`. All arm ledgers and comparison, yearly, exit-reason and manifest files are under `data/results/opportunity_generation/entry_v1/`.

Next: candidate cap ablation with recalculated monthly FDR. Formation-window testing, alternative pair selection and combinations remain pending. Keep the raw-p Q1 arm as a negative diagnostic by user decision.
