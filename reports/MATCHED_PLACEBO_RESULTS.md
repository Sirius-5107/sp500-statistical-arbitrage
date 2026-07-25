# Matched-Placebo Results: Does Cointegration Add Value?

## Technical summary

The pre-specified matched-placebo experiment found that the baseline
cointegration filter changed out-of-sample spread behavior but did **not**
demonstrate incremental economic value beyond same-sector return
correlation.

All 298 cointegration-qualified pair-months were matched one-to-one with
same-month, same-sector candidates that had nearly identical formation
correlation but failed the monthly cointegration false-discovery-rate
threshold. Both samples were processed by the same frozen portfolio
engine.

The qualified portfolio returned **-3.01%**, while the matched placebo
portfolio returned **+2.01%**. Qualified pairs entered more often and
reverted more often, but they also stopped out more often and incurred
greater execution costs. At the matched pair-month level, the 95%
bootstrap confidence intervals for gross and net P&L differences both
included zero. The experiment therefore provides no reliable evidence
that cointegration qualification improved profitability.

This is a negative incremental-information result. It does not establish
that correlation is universally superior to cointegration, and it does
not establish a causal effect of qualification.

## Portfolio results favored the placebo

| Metric | Qualified pairs | Matched placebo | Qualified minus placebo |
|---|---:|---:|---:|
| Pair-month snapshots | 298 | 298 | 0 |
| Completed trades | 165 | 113 | +52 |
| Gross trading P&L | +5.49% | +8.63% | -3.15 pp |
| Execution costs | -6.43% | -4.58% | -1.85 pp |
| Short-borrow costs | -2.06% | -1.93% | -0.14 pp |
| Net total return | **-3.01%** | **+2.01%** | **-5.02 pp** |
| Sharpe ratio | -0.07 | +0.06 | -0.13 |
| Maximum drawdown | -6.50% | -6.74% | +0.24 pp |
| Win rate | 45.45% | 56.64% | -11.18 pp |
| Profit factor | 0.90 | 1.08 | -0.18 |
| Mean-reversion exit rate | 26.67% | 12.39% | +14.28 pp |
| Stop-loss exit rate | 26.06% | 15.04% | +11.02 pp |
| Sessions invested | 15.73% | 15.65% | +0.08 pp |

These portfolio totals are economically meaningful but are not themselves
paired statistical estimates. The portfolio constraints can prevent an
otherwise eligible pair from entering when capacity is full or one of its
securities is already in use. The pair-month analysis below retains every
matched observation and treats no-entry snapshots explicitly as zero
outcomes.

The placebo portfolio finished with one open position at the dataset
boundary. Its final return includes that position marked to the last
available close; no unavailable exit price was invented.

## Cointegration produced more activity, not a stronger economic outcome

The primary unit of inference was the matched pair-month snapshot. All
298 matches were preserved.

| Pair-month outcome | Qualified | Placebo | Difference | 95% paired bootstrap CI |
|---|---:|---:|---:|---:|
| Entry occurred | 51.34% | 36.24% | +15.10 pp | +7.38 to +22.48 pp |
| Mean reversion occurred | 13.09% | 4.70% | +8.39 pp | +4.03 to +13.09 pp |
| Stop loss occurred | 13.42% | 5.37% | +8.05 pp | +3.36 to +12.75 pp |
| Winning snapshot | 23.15% | 20.47% | +2.68 pp | -3.69 to +9.06 pp |
| Gross P&L per snapshot | +0.0184% | +0.0290% | -0.0106% | -0.0720% to +0.0521% |
| Net P&L per snapshot | -0.0101% | +0.0071% | -0.0172% | -0.0781% to +0.0451% |

Qualified pairs were approximately 15 percentage points more likely to
generate an executed entry. Exact paired tests also found more
mean-reversion outcomes (`p = 0.000346`) and more stop-loss outcomes
(`p = 0.001195`). These tests describe paired behavioral differences;
they are not causal evidence.

The central diagnostic is the symmetry between the additional convergence
and breakdown rates. Qualification increased the probability of observing
the intended behavior, but the increase in destructive spread divergence
was almost as large. The winning-snapshot difference was small and its
confidence interval included zero.

Execution cost per snapshot was also higher for qualified pairs by
0.0062% of initial portfolio value, with a 95% bootstrap interval from
0.0029% to 0.0094%. More signals therefore imposed a reliably larger cost
burden without a reliably larger gross payoff.

## Economic differences remain uncertain

The paired bootstrap used 10,000 resamples of the 298 matched snapshots
with the predeclared random seed `5107`.

| Economic outcome | Qualified-minus-placebo estimate | 95% bootstrap CI |
|---|---:|---:|
| Gross P&L per snapshot | -0.0106% | -0.0720% to +0.0521% |
| Execution cost per snapshot | +0.0062% | +0.0029% to +0.0094% |
| Borrow cost per snapshot | +0.0005% | -0.0012% to +0.0021% |
| Net P&L per snapshot | -0.0172% | -0.0781% to +0.0451% |

Both P&L intervals cross zero. The experiment therefore cannot distinguish
the observed economic difference from sampling variation at the chosen
confidence level. It would be incorrect to claim that the placebo
definitively outperforms cointegration based on this sample.

It would also be incorrect to claim that cointegration adds value merely
because mean reversion occurred more frequently. Economic usefulness
requires convergence gains to exceed breakdown losses and implementation
costs; that condition was not met.

## Results varied across market periods

The period results were predeclared as descriptive robustness checks, not
separate hypothesis tests.

| Selection period | Matched snapshots | Net P&L difference per snapshot | Gross P&L difference | Entry difference |
|---|---:|---:|---:|---:|
| 2001-2007 | 17 | -0.0020% | +0.0195% | +35.29 pp |
| 2008-2012 | 119 | -0.0296% | -0.0250% | +10.08 pp |
| 2013-2019 | 34 | -0.0889% | -0.0828% | +14.71 pp |
| 2020-2026 | 128 | +0.0113% | +0.0181% | +17.19 pp |

The qualified sample underperformed economically from 2008 through 2019
but modestly outperformed after 2020. The early period contains only 17
matches, and the 2013-2019 period contains 34. These unequal and sometimes
small samples prevent strong regime conclusions.

The variation is nevertheless important: the aggregate result is not a
stable, universal ranking of the two methods. A market-stress experiment
is justified as a separately specified robustness test because both the
baseline diagnostics and the period comparison suggest relationship
instability. It must not be selected or tuned to remove only the observed
losing episodes.

## Scope and definitions

The **qualified** or **treated** sample contains the 298 pair-months from
the locked cap-20 baseline that passed:

- the monthly Benjamini-Hochberg FDR threshold of 10%;
- the hedge-ratio and spread-variation requirements;
- the estimated half-life requirement; and
- the same-issuer exclusion.

The **placebo** sample contains candidates from the same cap-20 testing
pool that:

- shared the treated observation's selection month and GICS sector;
- had a successful Engle-Granger regression and usable spread parameters;
- passed the hedge-ratio and spread-variation requirements;
- failed the monthly FDR cointegration threshold; and
- were not another share class of the same issuer.

Entry, exit, stop, cost, sizing, and portfolio rules were identical to the
frozen baseline. Net P&L includes modeled execution and short-borrow costs.
A winning snapshot has aggregate net P&L above zero across any completed
trades originating from that pair-month. No-entry snapshots remain in the
denominator with zero P&L.

## Matching and experimental design

Matching was performed independently within each selection-month and
sector group using minimum-cost one-to-one assignment without replacement.
The distance function used formation return correlation, formation
observation count, and same-sub-industry status.

| Balance diagnostic | Result |
|---|---:|
| Treated snapshots | 298 |
| Usable placebo pool | 56,309 |
| Matched snapshots per group | 298 |
| Matching rate | 100.0% |
| Median absolute correlation gap | 0.0021 |
| 95th-percentile correlation gap | 0.0187 |
| Mean correlation, qualified | 0.810360 |
| Mean correlation, placebo | 0.809572 |
| Standardized correlation difference | 0.0072 |
| Median observation gap | 0 sessions |
| Same-sub-industry match rate | 99.3% |

The full method and interpretation rule were frozen before portfolio
evaluation in [`PLACEBO_SPEC.md`](../PLACEBO_SPEC.md).

The matched qualified portfolio exactly reproduced every frozen baseline
metric, with a maximum numerical difference of `0.000e+00`. This confirms
that matching preserved full baseline support and that both portfolios
used the same execution engine.

## Limitations and uncertainty

- **Realized portfolio interference:** capacity and security-overlap
  constraints can affect whether a matched snapshot receives an entry.
  They remain part of the economic experiment.
- **Limited matched sample:** 298 pair-months and 199 distinct matches
  with at least one entry across either group provide limited power for
  noisy P&L outcomes.
- **Current-constituent universe:** survivorship bias from the underlying
  S&P 500 universe remains unchanged.
- **Research-grade data:** Yahoo Finance adjusted data may be revised and
  is not an institutional point-in-time source.
- **Simplified costs and borrow:** fixed execution and borrow assumptions
  do not capture security-specific spreads, impact, locate availability,
  or hard-to-borrow fees.
- **Residual matching differences:** matching closely balanced observed
  correlation and industry characteristics, but it cannot balance every
  unobserved feature.
- **Composite treatment:** qualified pairs differ from controls through
  the FDR decision and, potentially, the half-life condition. The
  experiment evaluates the practical qualification pipeline, not a pure
  isolated causal effect of one test statistic.
- **No causal interpretation:** exact paired tests and bootstrap intervals
  quantify association and sampling uncertainty within this construction.

## Research conclusion

Under the frozen walk-forward specification:

> Rolling cointegration qualification identified pairs that entered and
> mean-reverted more frequently than closely matched correlated controls,
> but it also identified substantially more stop-outs and generated higher
> costs. The experiment found no statistically reliable improvement in
> gross or net economic outcomes.

The baseline's failure is therefore not explained solely by transaction
costs. The qualification process generated observable spread dynamics,
but it did not separate profitable convergence from structural breakdown
well enough to create incremental value over correlation.

## Recommended next steps

1. Run the full predeclared cost and trading-rule sensitivity grid and
   publish every cell.
2. Test the predeclared expanding-history market-stress filter without
   changing existing-position management.
3. Keep the frozen baseline and matched-placebo result unchanged.
4. Delay machine learning until the non-ML sensitivity work is complete
   and the effective event sample is judged sufficient.
5. If ML proceeds, frame it as breakdown-risk classification rather than
   as an unrestricted return predictor.

## Further questions

- Does the economic conclusion change under more favorable or stressed
  execution and borrow assumptions?
- Can an expanding-history volatility filter reduce stop-outs without
  discarding profitable convergence events?
- Are repeated exposures to the same pair or sector driving the matched
  differences?
- Would point-in-time index membership materially change the matched
  sample?
- Does an independent pair-level event engine reproduce the portfolio-
  realized behavioral differences without capacity interference?
