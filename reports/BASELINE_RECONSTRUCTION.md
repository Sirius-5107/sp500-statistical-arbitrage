# Baseline reconstruction and execution timing audit

Original source: `Sirius-5107/sp500-statistical-arbitrage` commit
`401ef163bc17f117e2f03dd6448a480a3b96a69a`. Original reported results are
preserved; this reconstruction uses a new data snapshot.

## Inputs and data quality

The December 2026 constituent download contained 503 securities. Yahoo
Finance returned data for 502 through July 13, 2026. VYLR returned no
valid OHLCV and was added to the index after the cutoff; it was excluded.
Nine other members were added after the cutoff but had historical price
data and remain included to preserve the original retrospective current-
constituent methodology. This is not point-in-time membership. The original
July constituent list and original Yahoo data bytes are unavailable, so
exact reproduction cannot be claimed.

The reference calendar spans 6,670 sessions (2000-01-03 to 2026-07-13).
Raw quality checks found 436 passes, 65 warnings and one structural error
(HUBB's low exceeded its open on 2021-05-05). The original three documented
overrides were applied: HUBB low repair, SW truncation and AMCR truncation.
Raw data are retained without edits. Input hashes, dependency versions,
the universe exclusion and quality summary are saved in
`data/metadata/reconstruction_inputs.json`.

## Results

| Metric | Historical reported baseline | Reconstructed original | Reconstructed corrected |
|---|---:|---:|---:|
| Securities | 503 | 502 | 502 |
| Candidate snapshots | 527,295 | 521,504 | 521,504 |
| Cointegration tests | 135,543 | 133,300 | 133,300 |
| Qualified pair-months, cap 20 | 298 | 275 | 275 |
| Unique qualified pairs | 136 | 128 | 128 |
| Completed trades | 165 | 150 | 150 |
| Net return | -3.0076% | +1.6919% | +1.6919% |
| Annualized return | -0.1206% | +0.0663% | +0.0663% |
| Sharpe | -0.0742 | +0.0555 | +0.0555 |
| Maximum drawdown | -6.5025% | -4.0411% | -4.0411% |
| Gross P&L (initial capital) | +5.4870% | +9.6833% | +9.6833% |
| Execution costs (initial capital) | -6.4314% | -6.1320% | -6.1320% |
| Borrow costs (initial capital) | -2.0632% | -1.8594% | -1.8594% |

The correction uses signal-date eligibility at the next open instead of
the execution day's close-derived eligibility. A synthetic regression test
fails before the correction and passes after it; all three test cases pass.
On these reconstructed data, orders, trades, daily positions, exposures,
equity curves and metrics are byte-for-byte identical between the two
engines. The defect is real but did not affect realized results in this run.
The difference from the original reported result is attributable to changed
inputs and possibly environment differences; this is not a model improvement.

Both runs have finite equity, no concurrent security overlap, at most five
active pairs and all entries/exits strictly after their signal dates.
Completed trade net P&L reconciles to ending equity within 4.7e-16, and no
position remained open. Peak gross exposure is 110.62% due to price drift
under the original entry-time cap; this is not a continuous exposure cap.

## Reproduction

Run the existing processing, panel, candidate, cointegration and baseline
selection scripts on the recorded reconstructed inputs. Then:

```powershell
python scripts/compare_execution_timing.py --original-engine ../sp500-statistical-arbitrage/scripts/run_baseline_backtest.py --results-dir data/results/reconstructed_timing_comparison
python -m pytest -q tests/test_entry_timing.py
```

The comparison command requires a new output directory. Existing results
are in `data/results/reconstructed_timing_comparison/`, including the
paired metric CSV and engine/input hashes and integrity checks. The
historical result remains separate in `reports/BASELINE_RESULTS.md`.

## Next research decision

The reconstructed baseline is nearly flat after costs, with only 150 trades
over 25 years. Do not infer a robust edge. Before comparing regime gates,
freeze the data construction and resolve missing-price accounting and
month-boundary signal semantics; then define the common feature set,
walk-forward windows, state-to-gate mapping and dependence-aware placebo.
Do not choose regime filters from observed test-period outcomes.
