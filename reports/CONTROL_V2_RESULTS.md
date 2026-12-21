# Phase 1: unconditional control v2

The reconstructed fixed input universe contains 502 securities and 275
qualified pair-months. The control revision follows `CONTROL_SPEC_V2.md`.
It repairs entry state, monthly refresh and missing-data execution/accounting;
no thresholds, formation parameters or cost rates were optimized.

| Metric | Timing-only reconstruction | Control v2 |
|---|---:|---:|
| Completed trades | 150 | 144 |
| Gross P&L (initial capital) | +9.6833% | +7.2933% |
| Execution costs | -6.1320% | -5.8229% |
| Borrow costs | -1.8594% | -1.7650% |
| Net total return | +1.6919% | -0.2946% |
| Annualized return | +0.0663% | -0.0117% |
| Annualized volatility | 1.3611% | 1.2756% |
| Sharpe (zero cash return) | +0.0555 | -0.0028 |
| Max drawdown | -4.0411% | -4.8527% |
| Average gross exposure | 4.6990% | 4.5006% |
| Days invested | 15.0831% | 14.8769% |
| Win rate | 46.00% | 46.53% |
| Positions open at end | 0 | 0 |

The v2 equity calendar includes the initial selection close (2001-02-28),
one session earlier than the former implementation. The final date remains
2026-07-13. Peak gross exposure is 110.62% due to the original entry-time
cap and price drift. The strategy gains on successful convergence but
these are offset by stops, expiry, holding-limit exits and costs.

Eight synthetic tests passed, including the explicit stop-boundary reset,
consecutive-month blocked state, first selection close, consumed missed
opening signal, and a held position with unavailable prices that keeps its
exit request and is marked without fictitious orders. Independent historical
order replay reconciled every daily NAV within 8.89e-15, with actual panel
opening prices, execution and borrow costs, and final realized P&L. There
were no stale marks, overlapping securities, or open positions at the end.
All entries and exits executed after their signal dates.

The earlier timing-only engine remains available in
`scripts/run_timing_only_backtest.py`, byte-identical to the earlier recorded
engine hash. The previous results and diagnostic runs remain intact.
The v2 outputs and input/code/output hashes are in
`data/results/control_v2/manifest.json` and its adjacent CSV/JSON files.

```powershell
python -m pytest -q tests
python scripts/run_baseline_backtest.py --results-dir data/results/control_v2_reproduction --label "UNCONDITIONAL CONTROL V2"
```

The new control is economically almost flat over 25 years and sparsely
invested. It is a defensible comparator, not a profitability claim. The
current-constituent universe and adjusted data limitations remain. The
historical sample was inspected before these rules were revised. Stale
marks are valuation estimates during gaps, not liquidation proceeds; a
permanently unpriceable position would remain explicitly unresolved. A
shortfall in trade/event sample size must be assessed before interpreting
regime comparisons. SPY benchmark and regime-feature data will be addressed
in the experiment design phase.
