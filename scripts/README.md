# Script guide

Run from the repository root. Scripts are retained when they support an active stage or reproducible historical audit; generated artifacts are ignored.

## Active pipeline (in order)

`download_constituents.py` -> `download_prices.py` -> `validate_data.py` -> `inspect_anomalies.py` -> `build_processed_data.py` -> `build_panels.py` -> `generate_candidates.py` -> `test_cointegration.py` -> `build_baseline_pairs.py` -> `run_baseline_backtest.py`.

Use the recorded reconstruction date cutoff and constituent snapshot, where available; default downloads reflect current membership and dates. See the reconstruction report for the documented exclusions and provenance.

## Current experiments

- `run_opportunity_qualification.py`: FDR/raw-p ablation, with control reproduction.
- `run_opportunity_entry.py`: entry threshold ablation, with control reproduction.
- `run_opportunity_cap.py`: candidate-cap ablation with monthly FDR recomputed per cap.
- `run_opportunity_formation.py`, `analyze_formation_signals.py`: formation-window rebuild and first-touch signal audit.
- `run_opportunity_direction.py`: maximum, fixed, and adjusted-min direction ablation.
- `run_opportunity_expiry.py`: expiry exit ablation and matched entry diagnostic.
- `run_opportunity_ranking.py`, `analyze_ranking_outcomes.py`: three fixed-capacity ranking arms and terminal-mark/concentration audit.
- `run_opportunity_correlation.py`: correlation bridge and pure correlation selection, same execution (requires R1 control reference).
- `analyze_spread_persistence.py`: matched frozen-spread forward analysis.
- `run_economic_tradability.py`: matched portfolios and independent first-touch outcomes across R1 eligible pool.
- `run_opportunity_combinations.py`: exactly three fixed expiry-off combinations, using saved C1/F1/R1 snapshots.
- `freeze_phase4_strategies.py`, `train_regime_models.py`: exact frozen-selection verification, common-date ungated references, train-only regime models and causal gates.
- `run_regime_evaluation.py`, `analyze_regime_evaluation.py`: 12 frozen strategies/gates, exact always-allow, paired bootstrap and descriptive signal/cost attribution.
- `run_regime_robustness.py`, `analyze_regime_robustness.py`: 12 actual doubled-cost runs, 597 predeclared shifted-gate C0 placebos with checkpoints and offset verification.
- `download_market_benchmark.py`, `build_regime_features.py`: SPY and causal regime-feature construction.

## Historical and diagnostic tools (retained, not part of the primary pipeline)

- `run_timing_only_backtest.py`, `compare_execution_timing.py`: preserve and compare the timing-only engine.
- `analyze_cointegration_sensitivity.py`, `run_spread_event.py`, `analyze_backtest.py`: original qualification, event and portfolio diagnostics.
- `build_matched_placebo_pairs.py`, `run_matched_placebo_backtests.py`, `analyze_matched_placebo_outcomes.py`: upstream placebo study. Its original results use the upstream engine/data, not the corrected V2 engine; use the historical commit for exact upstream code.

Run `python -m pytest -q tests` before changing engine behavior. No script is considered obsolete merely because it is not part of the current research phase.

