# Phase 4.2–4.3 — causal entry gates and economic evaluation

## Design and correctness

Executed the frozen 3 x 4 matrix from [Phase 4 plan](../../PHASE4_PLAN.md),
with C0 primary and C30X/ER1 exploratory. Cash start 2006-12-29, first
signal 2007-01-03, final mark 2026-07-13; same 4,911 test sessions. Each
strategy retains its own original selection and expiry switch. Uses the
shared walk-forward gate files, never fitting to returns.

Optional boolean signal-date entry gate requires validated date coverage
and consumes the existing first touch when blocked. No exit modifications,
no new signal on the initial cash close, no year resets. Gated signals
are logged after existing eligibility/occupied-pair checks and before
next-open submission; allowed signals may not fill. Their counts depend
on holdings/occupancy and consumed touches, so they are not an identical
counterfactual population across arms. Verified actual order entries
against allowed signal-date audit; none fill from a blocked signal.
All three actual always-allow portfolios reproduce five reference ledger
files byte-for-byte; C0 always-block stays in cash throughout. 34
automated tests pass, including cross-year signal/fill timing, rearming,
missing gate fail-closed, existing exits, bootstrap pairing. Portfolio
timing, position and marked terminal reconciliation checks pass.

## All 12 portfolios (net cumulative return after actual modeled costs)

| Strategy | Gate | Completed trades | Net return | Sharpe | Max drawdown | Days invested |
|---|---|---:|---:|---:|---:|---:|
| C0 | None | 137 | -0.25% | -0.002 | -4.85% | 17.24% |
| C0 | Volatility | 60 | -1.59% | -0.126 | -4.10% | 9.89% |
| C0 | KMeans | 85 | -5.21% | -0.324 | -6.94% | 12.93% |
| C0 | HMM | 61 | -3.14% | -0.264 | -5.04% | 9.61% |
| C30X | None | 151 | +10.10% | +0.292 | -4.15% | 21.76% |
| C30X | Volatility | 64 | -0.88% | -0.053 | -5.77% | 12.42% |
| C30X | KMeans | 97 | +0.03% | +0.007 | -7.96% | 16.25% |
| C30X | HMM | 70 | -0.15% | -0.006 | -4.48% | 12.72% |
| ER1 | None | 176 | +9.50% | +0.126 | -17.05% | 40.15% |
| ER1 | Volatility | 105 | -9.30% | -0.171 | -15.78% | 24.86% |
| ER1 | KMeans | 149 | +0.56% | +0.026 | -14.64% | 34.51% |
| ER1 | HMM | 127 | -10.60% | -0.157 | -18.76% | 29.17% |

ER1 ungated/KMeans/HMM each has one marked terminal position (net
contributions +0.91%, +0.84%, +0.75% of initial equity); all other arms
none. Comparison file includes actual cumulative execution/borrow
charges including terminal positions separately from legacy
completed-only cost fields. Per-entry-gross diagnostic uses completed
trade ledgers only. No fictitious liquidation.

All nine gates reduce their own base's cumulative net return and Sharpe.
All reduce average gross exposure; despite reduced investment, some
increase drawdown. No HMM portfolio outperforms its ungated reference.
C0 volatility and ER1 volatility/KMeans modestly reduce MDD but reduce
returns and Sharpe too. KMeans' small positive challenger returns are
economically negligible, not an edge.

## Signal incidence and why gates hurt

| Strategy | Gate | Blocked candidate signals | Allowed submissions | Actual entries incl. terminal |
|---|---|---:|---:|---:|
| C0 | Volatility | 144 | 60 | 60 |
| C0 | KMeans | 97 | 85 | 85 |
| C0 | HMM | 134 | 61 | 61 |
| C30X | Volatility | 170 | 65 | 64 |
| C30X | KMeans | 113 | 98 | 97 |
| C30X | HMM | 154 | 71 | 70 |
| ER1 | Volatility | 135 | 107 | 105 |
| ER1 | KMeans | 56 | 154 | 150 |
| ER1 | HMM | 95 | 132 | 128 |

Actual ungated completed trades whose *original* signal occurred on a
blocked date generated positive net P&L for every strategy/model:

| Strategy | Volatility blocked attribution | KMeans blocked attribution | HMM blocked attribution |
|---|---:|---:|---:|
| C0 | +1.39% | +4.88% | +2.95% |
| C30X | +10.78% | +8.03% | +10.95% |
| ER1 | +17.76% | +7.51% | +20.14% |

These sums are in initial-equity units on the original ungated path,
completed trades only, not causal counterfactual profits; enforcing a
gate changes holdings, fill competition and NAV. They explain why a
generic risk-off interpretation may be unsuitable: stress may also
supply valuable dislocations. In 2008–12 C30X earned +13.05% ungated
versus +3.62% volatility, +6.98% KMeans and +2.89% HMM. It lost or was
flat over other broad periods even without gating. Do not flip the
gate to trade solely in stress after observing these test returns:
that would be a new post-hoc hypothesis requiring independent data.

## Paired uncertainty

Using aligned daily net returns, circular moving block bootstrap, 10,000
draws seed 5107, 20/60-session block lengths. Exact sample size with
truncated last sampled block. Primary C0 mean daily gated-minus-ungated
differences (basis points/day), 20-session block 98.33% two-sided intervals:

| Gate | Mean daily difference | 98.33% interval |
|---|---:|---:|
| Volatility | -0.031 | [-0.237, +0.150] |
| KMeans | -0.106 | [-0.308, +0.063] |
| HMM | -0.063 | [-0.268, +0.114] |

All primary intervals span zero at either block length; no evidence of
a positive mean improvement and insufficient evidence to claim each
primary gate is conclusively harmful. All exploratory challenger
point estimates negative; C30X's three 95% 20/60-block intervals exclude
zero on the negative side, but these comparisons are post-exploration
and not confirmatory. Full mean/Sharpe intervals in paired_bootstrap.csv.
Shared tickers, sparse trades, nonstationarity and repeated exploration
still limit interpretation.

## Cost headroom and blunt economic assessment

Fixed-fill attribution only (shares, timing and marks unchanged):
doubling all actual charges yields C0 ungated -7.42%, C30X +0.95%,
ER1 -1.14% cumulative. All nine gated arms negative on this attribution.
Actual double-cost engine reruns are still pending; this is NOT a
compounded backtest or substitute for those reruns.

C30X's common-date +10.10% over ~19.5 years annualizes to +0.495% under
zero cash return, 0.292 Sharpe; gains concentrated in 2008–12 and its
top five completed trades contribute +6.94% initial equity. ER1's
+9.50% annualizes to +0.467%, 0.126 Sharpe, 17.05% MDD; five best
completed trades contribute +17.58%, exceeding total return. Neither
is compelling evidence of a deployable economic edge. Low investment
exposure complicates comparisons with fully invested benchmarks but
does not establish robust per-opportunity profitability. The models
classify market conditions yet their proposed high-stress entry filter
fails the economic objective. Model complexity has not paid off.

Complete the predeclared actual 2x-cost and 597 primary placebo runs
as a finite diagnostic, then close this branch of hypothesis testing.
Do not iteratively tune gate direction, feature weights, state counts
or selection parameters on the same results. Credible improvement
would require genuinely independent, preferably point-in-time data
and a separately motivated economic hypothesis. Current constituents
projected backward, simplified borrow/execution and repeatedly explored
historical sample remain major limitations. No deployment claim.

## Reproduction and compact evidence

python scripts/run_regime_evaluation.py
python scripts/analyze_regime_evaluation.py
python -m pytest -q tests

[Comparison](regime_comparison.csv), [paired bootstrap](paired_bootstrap.csv),
[subperiods](regime_subperiods.csv), [original trade attribution](ungated_signal_attribution.csv),
[fixed-fill cost attribution](fixed_fill_cost_attribution.csv),
[exit breakdown](regime_exits.csv). Full generated ledgers, yearly/sector/
pair metrics and gate-signal audit in data/results/phase4_v1/evaluation/.
No generated market data or trading ledger committed. Placebos and
actual doubled-cost reruns not yet run.

**Later closeout:** [Actual doubled-cost reruns and all 597 placebos](PHASE4_ROBUSTNESS_RESULTS.md) completed after this report. Earlier fixed-fill attribution and pending statements describe the prior checkpoint.
