# Matched-Placebo Experiment Specification

## Status

**Pre-result specification -- version 1.0**

This document fixes the matched-placebo design before either matched
portfolio is evaluated. Results from this experiment must not replace the
frozen baseline.

## Research question

Does the cointegration qualification process add out-of-sample information
beyond same-sector return correlation?

## Treated observations

The treated sample consists of pair-month snapshots from the locked
cap-20 baseline universe that:

- passed the monthly Benjamini-Hochberg FDR threshold of 10%;
- passed the baseline hedge-ratio, spread-variation, and half-life filters;
- excluded same-issuer share classes; and
- were eligible for the frozen baseline backtest.

## Placebo candidate pool

A placebo candidate must:

- come from the same cap-20 candidate pool as the treated observations;
- have the same selection month and GICS sector as its treated match;
- have a successful Engle-Granger regression with finite spread parameters;
- have a positive hedge ratio between 0.10 and 10.0;
- have sufficient spread variation for z-score construction;
- exclude same-issuer share classes; and
- fail the monthly FDR cointegration threshold.

Placebos are allowed to fail the half-life requirement. Half-life is an
outcome of the spread model and matching on it would condition the control
sample on part of the qualification signal being tested.

## Matching procedure

Matching is performed independently within each selection-date and sector
group.

1. Construct a cost matrix between treated and placebo snapshots.
2. Use minimum-cost bipartite assignment without replacement.
3. Match on:
   - absolute return-correlation difference;
   - absolute formation-observation difference; and
   - whether both snapshots share the same sub-industry status.
4. The matching cost is:

```text
cost =
    correlation_gap / 0.05
    + observation_gap / 52
    + 0.50 * sub_industry_mismatch
```

5. Reject assignments with:
   - correlation gap greater than 0.10; or
   - formation-observation gap greater than 126 sessions.
6. Break exact cost ties deterministically using pair identifiers.

If a treated snapshot has no acceptable control, remove it from the
matched comparison and report it as unmatched. Save both the matched
treated sample and the matched placebo sample.

## Portfolio comparison

Run the matched treated and matched placebo samples through the same frozen
portfolio engine:

- identical signal, entry, exit, stop, and reset rules;
- identical next-open execution;
- identical position sizing and portfolio constraints;
- identical execution and borrow costs; and
- identical evaluation calendar.

The original full baseline remains the primary baseline result. The matched
treated rerun is used only to ensure that treated and placebo portfolios
have identical matching support if any treated observations are unmatched.

## Primary comparison metrics

- Gross trading P&L
- Net total return
- Sharpe ratio
- Maximum drawdown
- Trade count
- Win rate
- Profit factor
- Stop-loss rate
- Mean-reversion exit rate
- Execution costs
- Short-borrow costs
- Fraction of sessions invested

## Inference

The primary unit is the matched pair-month snapshot, not the individual
daily return.

Report:

- treated-minus-placebo differences for all primary metrics;
- paired differences in whether an entry occurred;
- paired differences in convergence and stop-out outcomes;
- a paired bootstrap confidence interval over matched snapshots; and
- results by broad time period as descriptive robustness checks.

No p-value or confidence interval will be interpreted as causal evidence.
The comparison tests incremental predictive information within the
observed candidate construction process.

## Interpretation rule

Cointegration adds useful incremental information only if the matched
treated sample shows consistently better out-of-sample convergence and
economic outcomes than the placebo sample. A positive difference in one
headline metric without supporting trade and event diagnostics is
insufficient.

