# Phase 2.5 — formation-window sensitivity, experiment F1

Protocol: Step 4 of `OPPORTUNITY_EXPERIMENT_SPEC.md`. User approved 126/252/504-session windows and 100/200/400 minimum pair overlap. Security eligibility remains fixed (252-session history), as do correlation screening, both cap stages, 10% monthly FDR, hedge/half-life restrictions and Control V2 trading/cost rules. Common dates: Jan 31, 2002 to July 13, 2026 (6,150 NAV observations, 294 selection months). The 252-day arm therefore differs from the earlier full-calendar control; it starts in cash after 504-session warmup.

All 588 fresh monthly rebuilds completed; 116,348 new Engle-Granger pair tests (each bidirectional). The 252-day arm uses 58,216 frozen test rows and 270 qualified pair-months on the common calendar. Fresh samples at first and last selection dates reproduced frozen 252-day top-20 keys and numerical estimates within 1e-8 relative tolerance. All qualifying rows pass monthly FDR and same-issuer exclusion, all test families have <=20 pairs per sector/month. All 13 synthetic tests pass, including explicit window/overlap and future perturbation tests. All portfolio arms pass timing, pair cap, no concurrent ticker overlap, entry boundary, cost and completed P&L reconciliation checks; zero stale marks and open terminal positions.

| Metric | 126 sessions | 252 sessions (control) | 504 sessions |
|---|---:|---:|---:|
| Correlation candidates | 519,627 | 517,054 (frozen) | 522,414 |
| Tested pair-months | 58,586 | 58,216 | 57,762 |
| Qualified pair-months | 150 | 270 | 487 |
| Months with qualifying pairs | 55 | 99 | 128 |
| Unique qualifying pairs | 105 | 124 | 165 |
| Completed trades | 104 | 142 | 141 |
| Gross P&L / initial NAV | 5.7017% | 6.2917% | 1.4755% |
| Execution costs | 4.2610% | 5.6953% | 5.5813% |
| Borrow costs | 0.9341% | 1.6977% | 1.9608% |
| Net return | +0.5066% | -1.1012% | -6.0666% |
| Annualized return | +0.0207% | -0.0454% | -0.2562% |
| Sharpe | +0.0249 | -0.0292 | -0.1594 |
| Max drawdown | -5.3976% | -4.8527% | -12.0810% |
| Invested days | 8.31% | 14.81% | 19.24% |
| Win rate | 54.81% | 45.77% | 48.94% |
| Gross P&L / entry gross | 26.84 bps | 22.37 bps | 5.30 bps |
| Net P&L / entry gross | +2.38 bps | -3.92 bps | -21.77 bps |

| Signal diagnostic (before portfolio constraints) | 126 | 252 | 504 |
|---|---:|---:|---:|
| Median formation spread SD (log units) | 0.02275 | 0.02757 | 0.03656 |
| Median estimated half-life (days) | 2.64 | 4.18 | 7.97 |
| Valid first-touch signals | 183 | 259 | 253 |
| Qualified pair-months with >=1 valid first touch | 96 (64.0%) | 144 (53.3%) | 154 (31.6%) |
| Completed trades | 104 | 142 | 141 |

The longer window finds more statistically qualified relationships but a smaller fraction reach the entry boundary. Wider in-sample spread SD and slower estimated reversion accompany that pattern. These descriptive relationships are not a causal decomposition; normalized z-scores, pair composition, repeated qualification and portfolio constraints all differ.

| Subperiod | 126 | 252 | 504 |
|---|---:|---:|---:|
| 2002-2007 | -0.43% | -1.86% | -0.94% |
| 2008-2012 | +3.82% | +2.52% | -0.09% |
| 2013-2019 | -0.0025% | -2.18% | -1.29% |
| 2020-July 2026 | -2.77% | +0.49% | -3.85% |

126 sessions outperforms the two other cells in this sample but only by a small net margin, with gains largely in 2008-2012. It produces fewer trades, not more, and is not evidence of a persistent edge. 504 increases qualification without improving entries or net returns. Keep 252 as the reference control; 126 may be considered in a predeclared combination experiment without claiming superiority.

Reproduce: `python scripts/run_opportunity_formation.py --workers 6`, then `python scripts/analyze_formation_signals.py`. Monthly checkpoints, ledgers, provenance and hashes reside in ignored `data/results/opportunity_generation/formation_v1/`. Compact evidence: `formation_comparison.csv`, `formation_signal_funnel.csv`; 252 candidate count is independently read from frozen candidate history, not re-generated. All results are retrospective and subject to current-constituent survivorship bias.
