# Regime-aware stat-arb — primary experiment specification v1

## Question and study design

Does a market-stress entry gate improve out-of-sample net economic outcomes
or reduce risk relative to the unconditional control v2? Does a multivariate
HMM outperform KMeans or a simple volatility filter? Negative and null
results are acceptable. This specification is fixed before fitting regime
models or viewing their trading outcomes; the earlier unconditional history
was already inspected, so this is a retrospective walk-forward experiment,
not a genuinely untouched historical holdout.

The user selected four market features, equal-weight stress scoring, three
states, rolling five-year training / one-year validation / one-year test,
and entry gating only. Model defaults below are implementation choices
made before evaluating the regime experiment.

## Data and features

Use the frozen reconstructed stock universe and control-v2 pairs/price panels,
including their current-constituent survivorship limitation. SPY adjusted
close is a separate Yahoo Finance snapshot beginning January 1999, ending
July 13, 2026. Never add SPY to the eligible stock universe. All features are
observable at the signal close, when the full day's closing prices and
volume are known. Returns are natural log price differences.

| Feature | Definition | Rationale |
|---|---|---|
| Return | SPY cumulative log return over 20 sessions | Direction of market pressure |
| Volatility | Sample standard deviation of SPY daily log returns over 20 sessions, annualized by sqrt(252) | Magnitude of market turbulence |
| Correlation | Mean off-diagonal Pearson correlation of eligible stocks' daily log returns over 60 sessions | Strength of common market movements |
| Dispersion | Trailing 20-session average of daily sample standard deviation of cross-sectional stock log returns | Strength of variation between stocks |

For correlation, select securities eligible at the observation close with
60 finite returns and nonconstant history; each pair has equal weight. For
dispersion each daily cross-section uses that day's eligible finite returns.
Both require at least 100 securities per observation, and all rolling windows
must be complete. No imputing future prices or filling missing returns. Save
the number of included stocks alongside the features. Scalers are fitted on
training features only. Correlation and dispersion are computed from the
retrospective universe and remain subject to its membership bias; they are
descriptive stress proxies, not established breakdown predictors.

## Models and stress mapping

Four arms use identical control-v2 entry/exits, pair data, sizing, costs and
portfolio constraints. Gate at the close before submitting the next-open
entry; the first touch is consumed even when the gate blocks it. Already
open positions follow the original exit rules. No regime-based liquidation.

- **Control:** entry gate always allows.
- **Volatility:** training 33 1/3 and 66 2/3 percentiles of 20-session
  annualized volatility define three ordered states; block the highest.
  Threshold equality is assigned to the higher state. Freeze thresholds.
- **KMeans:** train-only StandardScaler for the four features; three clusters,
  Euclidean distance, 20 initializations, seed 5107. Freeze scaler and centers;
  nearest-center assignment for later observations.
- **Gaussian HMM:** same four features and train-only scaling, three hidden
  states, diagonal Gaussian covariance (regularization and fewer parameters
  compared with full covariance), fixed five initialization seeds 5107–5111,
  maximum 500 iterations, tolerance 1e-3, minimum covariance floor 1e-3 in
  standardized units. Select highest training log likelihood among converged,
  finite, nondegenerate fits. Log convergence and state occupancy; define a
  degenerate state as less than 1% training occupancy. No test-based tuning.
  For live-like inference use the forward-filtered state posterior, initialized
  at training start and carried sequentially through training, validation and
  test under frozen parameters. Select maximum-posterior state; do not use
  Viterbi decoding or smoothed posteriors over validation/test sequences.

For KMeans and HMM, identify the high-stress state by the largest training
center/emission-mean score in standardized units:

`stress = (-return + volatility + correlation + dispersion) / 4`.

Break exact score ties by higher volatility then numeric state ID. State IDs
may change across refits; rank each fit afresh. This user-selected score
assumes correlation and dispersion both proxy stress; they can reflect
different mechanisms. Equal feature weights are fixed rather than learned
from strategy profits. The volatility arm uses only volatility, so it is a
transparent simpler comparator. The multivariate models may have different
block rates; report them and compare with random gates.

## Walk-forward calendar

First train 2001–2005, validate 2006, test 2007. Then shift all windows by one
calendar year, through partial 2026 (last date July 13). All folds use only
complete features available before each decision date. The first 18 sessions
of 2001 are feature warmup, leaving 1,238 training observations from January
29, 2001 through December 2005. All 4,911 test-period sessions have complete
features. Training alone fits
parameters and the stress-state mapping. Validation checks convergence,
coverage, state occupancy and time alignment, not profit-based tuning. No
refitting on validation or test. Fail explicitly if a model cannot produce
valid states; do not selectively discard poor test years. Any repair to the
protocol receives a new documented experiment version.

The comparable trading portfolios start in cash at the close immediately
before the first test session and accept their first new signal at the first
test close. All arms share that exact start. Carry cash, holdings, position
parameters, pending orders and entry-state history across test-year
boundaries; no artificial year-end liquidation. An order uses the model for
its signal date even if the fill falls in the next calendar year. Existing
monthly pair formation continues using only available close history during
test years according to the fixed control specification. End-of-data open
positions are marked, not fictitiously closed.

## Evaluation and interpretation

Primary endpoint: mean daily net return difference against the common-date
control (after costs). Report annualized Sharpe difference, maximum drawdown,
CAGR, total return, costs, turnover, exposure, number of trades and invested
days separately. Use 252 sessions and zero cash return consistently. Include
gross P&L attribution, stop and expiry outcomes, per-year/fold results,
pair/sector concentration, regime occupancy, blocked signals and actual
entries. Distinguish a risk reduction from a profitability improvement.

Use a paired circular moving-block bootstrap of aligned daily portfolio
returns, 20-session blocks (approximate holding horizon), 10,000 replicates,
fixed seed 5107, plus a 60-session sensitivity. Report 95% intervals for mean
and Sharpe differences; descriptive intervals are not simultaneous guarantees.
For a formal positive-mean claim across the three primary gated-versus-control
comparisons, use Bonferroni-adjusted two-sided 98.33% intervals. Treat HMM vs
the two simpler arms, cost stress and other analyses as secondary,
acknowledging multiplicity and time-series nonstationarity.

Placebo: for each model, circularly shift its allow/block sequence within
each test-year fold by independently sampled nonzero offsets, 199 repetitions,
fixed seed 5107. Re-run the exact same portfolio engine. This preserves
each fold's blocked-day count and most within-fold regime persistence while
breaking the original signal-date association; it does not guarantee matched
executed trade counts and is a retrospective null diagnostic, not a tradable
strategy. Report the placebo distribution, trade counts and observed percentile.
If compute or data makes the placebo infeasible, report why rather than
substitute an independent daily shuffle.

Robustness: compare base costs with double execution and borrow costs; report
separate folds, compare 20- and 60-session uncertainty intervals, inspect
state occupancies and concentration of gains by market episode or pair.
No threshold/state/feature optimization against final test returns. The
position-sizing stretch experiment remains out of primary scope.

## Evidence and acceptance checks

Record input/code hashes, dependency versions, features, fold boundaries,
training-only scaling and models, state mapping, convergence, dated gates,
daily ledgers, all arm outputs and comparison manifests. Test future-data
perturbation invariance, prefix-equivalent filtered HMM inference, fold
boundaries, and entry-only gate behavior. An always-allow gate must reproduce
the same-date control exactly. If the limited event sample prevents strong
inference, report a descriptive exploratory conclusion.

No regime strategy has been fitted or evaluated as of this specification.

## Phase 4 comparison extension (before fitting)

The user requested two additional frozen exploratory selection/exit benchmarks: cap 30 with qualification expiry off (B1), and original R1 economic ranking with qualification expiry on. C0 and its three gated-versus-ungated comparisons remain primary. Fit the same regime states once per fold and apply the identical dated gates to all three strategies. See [Phase 4 plan](PHASE4_PLAN.md) for gates, robustness and deliverables. This extends the comparison matrix without altering the original primary protocol. Phase 4.0–4.1 complete: see [reference and model results](reports/regime/PHASE4_MODELS_RESULTS.md). 4.2–4.3 complete: [economic evaluation](reports/regime/PHASE4_ECONOMIC_RESULTS.md). All nine gated arms underperform their references. Bootstrap, actual 12 doubled-cost reruns and 597 primary placebo runs complete: [robustness results](reports/regime/PHASE4_ROBUSTNESS_RESULTS.md). No positive timing evidence. Retrospective investigation closed; independent validation unresolved.
