# Phase 2.5 — opportunity generation (exploratory)

Research branch: `research/opportunity-generation`. Frozen local control:
`frozen-control-v2`. GitHub branch starts at original upstream commit
401ef163bc17f117e2f03dd6448a480a3b96a69a, not at the locally reconstructed
control. Publication preserves upstream history; the local frozen snapshot is a separate Git history.

Question: can the pipeline increase opportunities without sacrificing economic
quality? User selected net returns after costs, risk and trades jointly.
This is post-baseline exploratory research, not an untouched historical test.

## Step 1: qualification ablation

Hold the 20 candidates per sector cap, conservative bidirectional p-value,
252-session formation, half-life, hedge ratio, spread variation and all
portfolio/timing/cost rules fixed. Compare three arms only:

1. Monthly BH FDR <= 0.10 (control).
2. Monthly BH FDR <= 0.20.
3. Raw conservative p <= 0.05, no FDR requirement (diagnostic; not a
   multiple-testing-controlled discovery claim).

All begin in cash on the control's first evaluation close (2001-02-28),
end July 13, 2026, and use identical frozen prices/eligibility. Maintain
entry priority by adjusted p-value (monotone in raw p within each month).
Report trade and pair-month counts, active months, net return, Sharpe,
drawdown, exposure, costs, win rate and subperiod outcomes. Record hashes
and confirm control output reproduces the existing ledger exactly.

## Step 2: entry-threshold ablation

Approved after Q1; use only the original 275 FDR-qualified pair-months.
Prespecify 1.5, 2.0 and 2.5 standard deviations; first-touch rearm uses the
same threshold as entry. Keep exit at 0.5, stop at 4.0, time/expiry rules,
portfolio constraints and costs unchanged. Common dates as above and exact
control reproduction required. Report all arms, not the best cell only.
Retain raw-p qualification as a diagnostic, not a candidate for optimization.

## Subsequent steps (not evaluated yet)

Individually test entry threshold 1.5/2.0/2.5, candidate cap, formation
window, regression direction, monthly expiry, and alternative ranking /
correlation-only selection. Define each before inspecting arm returns.
Factor-residual selection is a separate model family. Compare selected
two-way combinations in a predefined limited design; publish all results.


## Step 3: candidate-cap ablation (C1)

Compare 10, 20, 30 and 50 tested candidates per sector/month, using the
existing 133,300 Engle-Granger results. Re-rank by original rules and recompute
monthly BH correction for each cap; use the original 10% FDR and other
qualification checks, 2 sigma entry and all Control V2 portfolio/cost rules.
Use the original common evaluation calendar and require exact cap-20 control
reproduction. Report all arms including risk, gross/net economics, counts and
time coverage; do not equate more candidates with more viable opportunities.

## Step 4: formation-window ablation (F1)

User approved 126/252/504 trading sessions with proportional minimum overlap
100/200/400 respectively (same 200/252 ratio). Security-level 252-session
eligibility history remains fixed; only pair formation window and its
proportional overlap change. Keep ranking, correlation threshold 0.50, top ten
partners, initial 50 candidates per sector, final 20 candidate cap after
price-observation ranking, bidirectional conservative p, monthly FDR 10%,
hedge ratio, half-life, spread variation and trading/cost rules unchanged.
For each month, rank candidate pool using original return-observation criteria,
then rank the top 50 by observed formation-price counts as in the original
pipeline. Test only the eventual top 20, since statistical p-values cannot
influence this selection. Reuse frozen 252-day estimates after verifying
sampled monthly selected keys and estimates against the original results.
Common cash start is the first eligible month-end with at least 504 prior
sessions; all arms end July 13, 2026. No earlier trades. Recompute each arm's
FDR within its monthly test family; do not tune to returns. Preserve full
monthly test records, common-date results, hashes and all variants.

## Step 5: regression-direction ablation (D1)

Approved alphabetical ticker_1 as the fixed dependent variable, determined
before observing directional p-values. Compare (i) original maximum of
p1,p2, (ii) p1 only with ticker_1-on-ticker_2 trading spread, (iii)
min(1,2*min(p1,p2)) with the lower-p-value trading spread. The latter applies
a within-pair Bonferroni correction before monthly BH FDR; these two-stage
procedures do not guarantee realized FDR under arbitrary cross-pair dependence.
Use the original frozen 252-session cap-20 test family, FDR 10%, economic
qualification filters on the actual trading spread, unchanged execution and
costs, common 2001-02-28 to 2026-07-13 dates. Re-estimate the fixed-direction
spread using only the original formation prices. The fixed arm changes both
hypothesis-test normalization and its corresponding spread, not only a p-value;
corrected-min vs maximum isolates p-value rule while preserving spread choice.
No unadjusted minimum p-value arm; no parameter selection from returns.
Require exact baseline reproduction and report all three arms.

## Step 6: qualification-expiry ablation (X1)

User selected on vs off expiry only. Original arm closes an open trade at
next open if qualification is lost at a monthly refresh; alternative ignores
that expiry for already-open trades, retaining locked entry-time hedge ratio,
spread estimates and original mean reversion, stop, 20-session holding limit,
data-failure rules and transaction/borrow costs. New entries must still qualify
in their execution month's universe. Fix 275 original pair-months, full common
control calendar. Require exact expiry-on reproduction, test synthetic month
rollovers and stop behavior, report full portfolio metrics and match original
expiry exits to alternative trades by pair and signal/entry dates for diagnosis.
Matching is descriptive and not a causal estimate because paths can diverge.

## Step 7: continuous pair ranking (R1)

Compare the frozen FDR control with three equal-capacity ranking arms (up to
three pair-months per selection month): statistical-only, economic-only and
50/50 percentile-rank blend. Use the existing 59,672 cap-20 bidirectional
252-session test family. All ranking arms retain original non-FDR success,
hedge-ratio, half-life, spread-variation and issuer filters; no hard FDR or
positive-proxy gate. Compute monthly BH adjusted p on the full test family
before non-FDR filtering. Higher statistical score is the within-month
percentile rank of lower adjusted p; higher economic score is the percentile
rank of higher proxy. Average ranks for ties; descending score then ascending
pair_id for deterministic ties. Select top three across sectors, not per sector.
The extra single-score arms isolate each component; no score weights or top-K
search based on trading outcomes.

Economic proxy per dollar of gross exposure: `min(2-0.5, 2*(1-2**(-20/h)))
* sigma/(1+abs(beta)) - 2*0.001 - (0.03*20/252)*max(1,abs(beta))/(1+abs(beta))`.
Here h is fitted half-life, sigma fitted log-spread SD. The first term is a
first-order conversion from spread reversion to gross leg exposure, capped
at the mean-reversion target; the last term assumes the larger short-leg
weight and full holding horizon. This is a conservative cost approximation,
not expected realized P&L: ignores gap, entry probability, stop, model error,
and changing leg value. All quantities known at formation close. Use original
lower-p-value spread direction, 2 sigma entry, original expiry/exit/stop,
portfolio constraints and costs; preserve existing signal-priority rule
(adjusted p as existing tiebreak), compare identical full control calendar.
Exact control reproduction required; record rank distributions and overlap.

## Future direction H-E: statistical qualification vs economic tradability

User's research question: **Have we been rejecting potentially profitable
trading opportunities because we have been demanding the wrong statistical
properties?**

R1 motivates this hypothesis but does not establish it: its economic ranking
earned +21.07% cumulative net, only one of 918 selected pair-months passed FDR,
and its five largest completed trade profits exceeded the portfolio's total
gain. It also retained other statistical filters and the original regression
direction. Distinguish evidence of stationarity from expected executable,
cost-adjusted convergence on the actual holding horizon.

After the correlation-only comparison and the direct forward persistence
study, design H-E before running it. Compare FDR-passing and FDR-rejected
candidates at comparable economic scores, holding horizon and portfolio
capacity; examine how statistical evidence and economic features individually
relate to forward signal incidence, convergence, stop/expiry rates, gross and
net P&L. Include rejected candidates rather than conditioning only on executed
trades. Examine whether any apparent advantage survives cost sensitivity,
subperiods, tail/concentration diagnostics and dependence-aware uncertainty.
Fit or calibrate any learned ranking on past data only, with a frozen
evaluation protocol and genuinely untouched data where available; the already
explored historical sample is not independent validation. No thresholds or
weights selected by maximizing full-sample return.

Decision criterion: identify whether the original statistical requirement adds
incremental predictive value for economically tradable convergence, rather
than declaring cointegration irrelevant or simply removing FDR. Final design
and candidate comparability must be agreed before any additional backtest.
This is a separate hypothesis, not a replacement control or a deployed rule.

## Step 8: correlation selection (K1)

User approved two top-three monthly arms on the frozen cap-20 test family.
Bridge: rank the R1 eligible pool by descending formation return correlation,
then pair ID; retain its lower-p-value spread direction, non-FDR filters
and original FDR tiebreak in the execution engine. Pure: rank the same
59,672 candidate rows by return correlation (then pair ID) without reading
p-values or test-derived fits. Refit alphabetical ticker_1-on-ticker_2 OLS
on the same formation log prices, retain the original operational hedge
ratio [0.1,10], spread SD >=0.001 and minimum valid observations, but no
cointegration or half-life filter. Take the top three valid fits each month.
Use correlation-derived entry tiebreak (1-correlation in the engine's
legacy priority field, not a p-value). Other execution rules unchanged.
The bridge isolates ranking relative to R1; pure jointly removes statistical
dependencies and changes direction/priority, so its contrast is not an
isolated test of the FDR gate. Exact control reference from R1 and compare
same calendar, capacity and costs. Record FDR overlap only after pure
selection, never for its decision.

## Step 9: forward spread persistence (P1)

User approved 5, 10, 20, 60 and 126 future trading-session horizons.
Freeze formation hedge, intercept, mean and SD. Observe close-based z path
from formation close through each horizon without refits, trades or exits.
Compare all original 275 pair-months to deterministic 1:1 nearest
formation-return-correlation, same-month and same-sector non-FDR candidates
from R1 eligible pool, without replacement. Match in pair-ID order, break
ties by pair ID, and report unmatched and matching balance. This is descriptive,
not causal; the fitted direction is still chosen by lower p for both groups.
Measure terminal absolute z, change from formation, fraction outside 2 and 4,
any visit to mean band (|z| <=0.5) and forward spread SD relative to formation.
For initially 2 <= |z| < 4, compare first passage into the directional
exit band or beyond same-side stop (crossing to the opposite side counts
as convergence). Do not infer elapsed time to deterioration from holding
period alone. Use paired complete 126-session paths for common-cohort curves;
report exclusions and available-pair counts. Also report fixed-lag (1)
ADF rejection at 5% on forward-only 126- and 252-session frozen residuals
as a secondary descriptive diagnostic, not a new Engle-Granger fit or proof
of cointegration decay. No trading returns from this diagnostic, no threshold
optimization; overlapping observations and current constituent bias remain.

## Step 10: H-E matched economic tradability

User approved matched portfolios plus independent first-touch event outcomes.
Start from R1's 55,373 eligible snapshots. Match FDR-qualified to rejected
(non-FDR-passing) snapshots within formation month and sector, without
replacement, in qualified pair-ID order. Choose closest absolute log ratio
of positive economic proxies, caliper |log(proxy_rejected/proxy_qualified)|
<= log(1.25); tie by pair ID. No widening after results. Report balance
and unmatched. The portfolios use exactly the matched counts per month
with existing next-open execution, FDR tiebreak, sizing, costs and expiry.
Neither portfolio is a causal estimate; other properties can differ.
Reverify previously exact control reference.

Independent first-touch diagnostic: for every R1-eligible snapshot, start
armed at formation close; seek first executable 2<=|z|<4 touch for entry
next open in following calendar month, signal-date daily eligibility,
same rearm rule and no later entries after one fill. Hold at fixed unit
gross with frozen formation parameters; original close-based |z|<=0.5,
|z|>=4 or 20-session exit, next-open fill; no qualification expiry because
each snapshot is evaluated independently. Charge actual leg entry/exit
notionals and daily short borrow. No concurrency/compounding/no shared-leg
constraints; this is opportunity-level attribution, not portfolio return.
Require data through last potential entry plus 20 sessions for this
diagnostic; incomplete or nonpositive price paths flagged unavailable
rather than zero; valid no-entry rows get zero. Compare paired complete
matches, both per candidate and conditional on entry; report gross/net,
signal incidence, stops, mean reversion, holding limit, 2x-cost counterfactual
on fixed fills. Report within-month percentile quartiles by each formation
feature (adjusted p, proxy, half-life, spread SD, return correlation)
on full complete pool as marginal descriptive associations only.
Calendar-year/subperiod and concentration checks; 12-month moving-block
bootstrap of paired per-candidate net differences (2,000 draws, seed 42,
resample full monthly sums/counts including empty months), descriptive
uncertainty only given shared stocks, repeated exploration and nonstationarity.
No learning, parameter search or independent holdout claim.

## Step 11: limited combinations (B1)

User approved exactly three combinations based on earlier hypotheses:
cap 30 + expiry off, 126-session formation + expiry off, economic ranking
+ expiry off. Use previously saved exact pair snapshots (cap_v1/cap30,
formation_v1/w126, ranking_v1/economic) and same engine/costs; change only
expiry for each. Compare to each exact expiry-on base with identical
calendar (126 uses its later 2002-01-31 common start), control and
expiry-off control as context. Check timing, costs, marked terminal P&L,
matched entries where possible, concentration/top-five and calendar
subperiods. No search over additional combinations, no claim that the
best historical arm is validated. Retain frozen control unless genuinely
independent evaluation supports replacement.
