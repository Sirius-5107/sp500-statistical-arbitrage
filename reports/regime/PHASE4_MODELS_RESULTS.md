# Phase 4.0–4.1: frozen references and causal regime-model training

Status: completed, Dec 21, 2026. No gate has been connected to the
trading engine and no gated portfolio has been evaluated.

## Frozen strategy verification

User requested C0 (original control, expiry on), C30X (cap 30, expiry
off) and ER1 (original economic ranking, expiry on). Verified SHA-256
against R1 and regime feature manifests; independently rebuilt C30X and
ER1 pair selections from original test rows and verified exact stored
column equality. Frozen 275/326/918 pair-months, hashes and prior ledger
hashes in [frozen strategies](frozen_strategies.json). Added optional
first_signal_date to the baseline engine, default None; full-calendar
C0 rerun matches five immutable control files byte-for-byte. For common
test dates, preceding cash close is 2006-12-29, first permitted new
signal 2007-01-03, final close 2026-07-13; no pre-test entry. Independent
ledger checks (timing, exposure, costs and terminal equity) pass.

| Strategy | Completed trades | Net return | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| C0 | 137 | -0.25% | -0.002 | -4.85% |
| C30X | 151 | +10.10% | +0.292 | -4.15% |
| ER1 | 176 | +9.50% | +0.126 | -17.05% |

ER1 has one terminal marked position; other arms none. Common-date
cash restart and removal of pre-2007 period mean these are not the
full-calendar headlines. Prior explored outcomes are not independent
validation. [Complete metrics](ungated_comparison.csv).

## Regime pipeline

Exactly 20 rolling five-year training, one-year validation, one-year
test folds according to REGIME_EXPERIMENT_SPEC.md. 6,400 complete
features; first training fold 1,238 observations. Train quantiles for
volatility, StandardScaler/KMeans and diagonal Gaussian HMM train-only;
validation is diagnostic only. No strategy returns used in the fit
or stress mapping. All three models share 4,911 test signal closes.
Three states per model and fixed highest-stress blocking, same dates
for all three selection strategies.

HMM: five predetermined seeds per fold, 500 max EM steps, 0.001
convergence tolerance, 0.001 diagonal variance floor. Installed
hmmlearn 0.3.3 applies min_covar at initialization; subclass enforces
floor after each M-step. Installed scikit-learn 1.7.2 and hmmlearn
0.3.3 pinned; other installed versions recorded. The library convergence
flag can indicate hitting the iteration cap or a likelihood decrease;
require absolute last monitored likelihood change <= 0.001, valid finite
likelihood, variance floor and >=1% hard filtered training occupancy.
Tiny decreases within tolerance are accepted; do not interpret iteration
cap alone as convergence. Recompute independent forward log likelihood
against native score. Choose maximum training likelihood among accepted
fits, tie by lower seed, never by validation/test result. Of 100 fits,
90 valid, 10 rejected due to <1% state occupancy (all seed 5111).
Every fold has a selected valid fit; selected minimum state occupancy
5.08%, minimum variance 0.01692, maximum absolute final EM change 0.0009835.

Forward filtering in stable log space carries posterior sequentially
through train, validation, test. Prefix equality, future perturbation
and segmented-carry equality tested in every fold. Posterior sums differ
from one by at most 1.78e-15. 29 automated tests pass, including exhaustive
tiny-HMM state-path probability and pre-test-entry suppression checks.
No smoothing or test-sequence Viterbi.

## Regime gate behavior (not trading results)

| Model | Blocked test sessions | Block rate |
|---|---:|---:|
| Volatility | 1,862 / 4,911 | 37.91% |
| KMeans | 851 / 4,911 | 17.33% |
| HMM | 1,386 / 4,911 | 28.22% |

Examples: 2009 HMM blocks 100% of sessions; all models block zero days
in 2012–14 and 2017. In 2022 volatility blocks 98.01%, KMeans 0% and
HMM 13.55%. These are meaningful differences in mappings and train
distributions, not evidence of relative profitability or proof that
all blocked days are truly stressful. KMeans and HMM's stress states
rank multiple features; volatile markets do not automatically rank
highest composite stress. Do not tune thresholds or discard folds in
response. Measure actual blocked entry signals, exposure and placebo
frequency effects once integrated.

[Gate summary](gate_summary.csv), [fold summary](fold_summary.csv),
[HMM fit attempts](hmm_fit_attempts.csv). Full fitted parameters (including
transition matrices), dated states, posterior probabilities, gates, occupancy
and provenance are locally generated under data/results/phase4_v1/models/.
References under data/results/phase4_v1/ungated/. No generated market data
or trading ledgers committed.

## Reproduction and next step

From repository root, after prior C1, R1 and B1 generated outputs:
python scripts/freeze_phase4_strategies.py
python scripts/train_regime_models.py
python -m pytest -q tests

Next 4.2: optional entry gate, always-allow identity, always-block checks,
first-touch consumption, existing exits and fold-boundary timing checks.
Only after these pass, run nine gated portfolios (three fixed strategies
x three models). Then cost, exposure, placebo and uncertainty. C0 remains
primary; C30X and ER1 exploratory. Current-constituent bias and lack of
independent holdout remain unresolved.
