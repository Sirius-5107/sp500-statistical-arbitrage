# Phase 4 implementation plan — regime models and validation

Status: 4.0 and 4.1 complete; [reference and model results](reports/regime/PHASE4_MODELS_RESULTS.md). User requested preserving the original economic ranking alongside the original control and cap-30/expiry-off challenger. Three common-date ungated references, 20 folds and 4,911 dated causal gates verified. 4.2–4.3 complete: [economic results](reports/regime/PHASE4_ECONOMIC_RESULTS.md); all nine gated arms underperform their references, paired bootstrap and fixed-fill cost attribution complete. 4.4–4.5 retrospective robustness and [final assessment](reports/FINAL_RESEARCH_ASSESSMENT.md) complete: all 12 2x-cost reruns and 597 primary placebos. Independent point-in-time/prospective validation remains unavailable; no further tuning.

## 4.0 Freeze comparisons and audit inputs

Keep exactly three selection/exit definitions; no new opportunity-tuning:

| ID | Pair snapshots | Qualification expiry | Role |
|---|---|---|---|
| C0 | Frozen baseline_pairs.parquet | On | Primary control |
| C30X | cap_v1/cap30/pairs.parquet | Off | Exploratory challenger |
| ER1 | ranking_v1/economic/pairs.parquet | On | Exploratory challenger (original R1, not B1 expiry-off variant) |

All use 2-sigma entry, original mean/stop/20-session exits, next-open
execution, original sizing and costs. Current full-history net returns
-0.29%, +10.33%, +21.07% respectively, not directly comparable to the
future common-date regime runs. The latter two were selected after
historical exploration; their results cannot become confirmatory merely
because the regime protocol is walk-forward. Record exact hashes, source
manifests, requirements/dependency versions and selection/exit switches;
reproduce same-date ungated portfolios independently. The original
full-calendar control and ledgers remain immutable.

## 4.1 Causal regime model implementation

Follow REGIME_EXPERIMENT_SPEC.md without changing selected features,
lookbacks, stress mapping, state count, model seeds or folds. Existing
feature panel has 6,400 complete observations and 4,911 test sessions.
Build exact 20 rolling folds: 5 calendar years training, 1 validation
year for sanity checks only, 1 test year, first test 2007, last partial
2026. Fit train-only volatility thresholds, train-only StandardScaler
and KMeans, and diagonal Gaussian HMM with train-only multi-start
likelihood selection; persist fit status, scaling, state centers/emission
means, transition matrix, training occupancy, stress ordering and dated
test posterior/state/gate. HMM prediction uses sequential forward
filtering, not full-sequence smoothing or Viterbi decoding. Use stable
log-domain calculations. Fail visibly if degenerate or unconverged;
document any necessary protocol repair as new version, never drop a
bad-performance fold. Verify package availability and pin versions.
Existing feature arithmetic and future-price invariance tests remain.

Acceptance: complete dated gates on all common test dates; prefix/future
perturbation invariance; validation and test do not fit transforms,
stress order or parameters; stress IDs mapped independently per fold.
Audit model behavior without using trade P&L.

## 4.2 Entry-gate engine integration

Add optional date-indexed allow-entry input; default always allow must
leave frozen engine behavior unchanged. Consult gate at signal close,
consume blocked first touch, leave existing open positions and pending
exit logic unchanged. Existing strategy-specific expiry flags remain.
Use a common cash start at close before first 2007 test session,
no untimely pre-test order submission, signal-date gate even across year
boundaries, no annual resets or liquidations, marked endpoint. Preserve
order, trade, position, cost, gate and blocked-signal audit. Distinguish
gate-blocked opportunities from counterfactual executed trades.
Synthetic tests: missing gate fails closed with clear error, always
allow exact control, always block no new entries, blocked first-touch
requires rearm; existing exits unaffected; signal/fill year boundary and
terminal marks; cost/eligibility/position constraints and reconciliation.

## 4.3 Frozen evaluation matrix

Run 3 selection/exit strategies x 4 entry gates (ungated, volatility,
KMeans, Gaussian HMM) = 12 common-date portfolios. Fit a single shared
gate sequence per model, not separate models fit on each strategy's
profits. Compare each gate to its own ungated portfolio. Primary
comparisons remain original C0's three gated-vs-ungated arms; challenger
comparisons are exploratory, report all regardless of sign. No scanning
for the best state, risk score, model threshold, strategy or fold. Report
trade funnel, blocked signals, exposure/invested days, turnover, gross and
net P&L, Sharpe, drawdown, annualized return, state occupancy, fold and
sector/episode results. Less investment can lower risk without improving
return per invested dollar; distinguish both outcomes. HMM superiority
requires more than a good-looking state plot.

## 4.4 Robustness and uncertainty

- Actual reruns at 2x execution and borrow costs, not subtraction from
  final equity: changing costs can change NAV, sizing and future trades.
  Keep base costs default and verify original behavior. Optionally show
  fixed-fill break-even cost calculation as a separate attribution.
- Paired daily-return/Sharpe differences using circular moving blocks
  (20 and 60 sessions, 10,000 replicates, seed 5107); primary three
  comparisons use the specification's 98.33% intervals for a formal
  positive-mean claim (other intervals descriptive). Sparse events/shared
  tickers mean daily count overstates effective sample size.
- Primary C0 placebo: each model's test-year gate shifted within each
  year (199 nonzero-shift replicates per model, 597 total reruns), using
  identical engine and preserving fold block frequency/persistence as
  stated in specification. This is a retrospective null diagnostic, not
  tradable. Verify deterministic caching or parallel runs only if exact
  equivalence can be established. Challenger placebo is optional
  exploratory, not a primary requirement; do not quietly reduce the
  primary repetitions if runtime is prohibitive.
- Regime occupancy, blocked-day rate, invested exposure, per-fold counts
  and performance, concentration by pair/sector/episode, top-trade
  attribution, and fixed exclusions as explicitly separate stress
  diagnostics (not selection of a replacement strategy).
- Audit point-in-time membership, delisted stocks, changing classifications,
  corporate-action-adjusted prices, short availability and cost limitations.
  Current S&P 500 constituents projected backward are a known uncorrected
  survivorship/selection risk. A genuine point-in-time rerun needs reliable
  membership dates, delisting-inclusive adjusted price history and
  compatible metadata. Do not claim survivorship-free without these.
- Freeze all code/config/decision rules before using any fresh after-cutoff
  data. A prospective holdout or untouched external dataset requires
  verification of availability, membership and non-overlap. The existing
  history through 2026-07-13 is explored, not independent; no retroactive
  historical carve-out can fix that. If data unavailable, report limitation
  and start forward logging; no promise of a statistically sufficient
  trade count in a short new sample.

## 4.5 Deliverables and decision gates

1. Frozen strategy manifest and common-date ungated reference ledgers.
2. Reproducible model trainer, fold manifest, model diagnostics and
   causal state/gate files; train-only/causality tests.
3. Optional entry gate and costs in unchanged-default engine, tests and
   audit ledgers; 12-arm results table, model and gate diagnostics.
4. Cost sensitivity, paired uncertainty, placebo, exposure and
   concentration results, limitation audit; all compact artifacts in
   reports, generated market data/ledgers ignored by Git.
5. Final report and updated README/handoff: clearly separate primary,
   exploratory, retrospective walk-forward and truly independent
   results; document negative/null results. No deployability claims.

Proceed sequentially: freeze -> models -> tests -> gate -> economic
evaluation -> validation. Stop and diagnose each acceptance failure before
advancing; no using final test returns to repair a model. For a credible
positive result, net improvement should be robust to costs, not dependent
on a single historical episode, and distinguishable from frequency-
matched placebo with uncertainty accounted for. Otherwise conclude
weak/null evidence. Computational estimate to be benchmarked locally:
core 12 portfolios relatively modest; 597 placebo reruns dominate.
At 10–30 seconds per run, serial placebo takes ~1.7–5 hours plus I/O.
No guarantee of daily ChatGPT allowance; batch long local calculations,
save checkpoints and user-facing handoffs.
