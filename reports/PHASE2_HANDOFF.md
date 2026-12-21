> Historical checkpoint: model fitting, portfolio evaluation and robustness are now complete. See the [consolidated study](STATISTICAL_ARBITRAGE_RESEARCH_STUDY.md) and [next-edge plan](NEXT_EDGE_RESEARCH_PLAN.md). The original status below is retained as research history.

# Phase 2 handoff — regime research design

Status: design and input construction complete, December 18, 2026.
No regime models have been fitted and no gated backtests have been run.

## Frozen decisions

The user approved: high-stress risk gate; four features (market return,
volatility, cross-sectional correlation and dispersion); three states;
rolling five-year train, one-year validation, one-year test; block new
entries only; equal-weight standardized stress score; 20/20/60/20-session
feature windows respectively. Full protocol: `REGIME_EXPERIMENT_SPEC.md`.
Model hyperparameters, bootstrap and placebo rules are pre-result
implementation defaults documented there, not user-selected parameters.

## Data and validation

- SPY adjusted-close snapshot supplied by the user's Yahoo Finance download.
  All 6,670 stock-panel dates are present. Source and output hashes saved.
- `scripts/build_regime_features.py` creates
  `data/research/regime_features.parquet` and its JSON provenance manifest.
- 6,400 complete feature observations, January 29, 2001 to July 13, 2026.
  Initial 18 sessions in 2001 are warmup. First training window: 1,238 rows.
  Entire test span: 4,911 sessions, no missing features; all complete values
  finite. At least 298 stocks in each test-date correlation/dispersion
  cross-section.
- All 10 tests pass, including direct correlation calculation and invariance
  to changes in future prices. These check feature arithmetic/causality, not
  whether the features predict pair returns.
- Existing control-v2 history has 144 trades, 137 from 2007 onward (the
  common-date control must be rerun; the latter is not its final trade count).
  115 of the 144 trades occur in 2008–2012 and 2020–July 2026. Sparse,
  concentrated events limit power even with thousands of daily observations.
- Current-constituent retrospective stock universe is not point-in-time;
  historical features and pairs both inherit survivorship/selection bias.

## Next approved-phase candidate (not started)

1. Build the 20 rolling folds with explicit date boundaries.
2. Fit volatility thresholds, KMeans and diagonal Gaussian HMM on training
   features only; fix label mapping, validate occupancy and convergence.
3. Implement causal forward filtering and tests proving prefix invariance.
4. Save out-of-sample dated states and gates; inspect state behavior without
   running the strategy or selecting model parameters from trading profits.
5. Then integrate the gates into the control engine in a separate phase.

Keep the baseline and its original results intact. No commit or push made.
