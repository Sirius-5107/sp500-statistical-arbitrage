# Phase 2.5 — H-E: statistical qualification versus economic tradability

## Question and design

Does passing the original FDR gate add information about executable
convergence beyond formation-time economic potential? User approved
[Step 10](../../OPPORTUNITY_EXPERIMENT_SPEC.md). From the R1 eligible pool
(55,373 snapshots), match qualified to non-FDR-passing snapshots in the same
month and sector, greedy nearest log economic proxy in pair-ID order, no
reuse, ratio between 0.8 and 1.25. 212/275 qualified snapshots matched (63
unmatched); median absolute relative proxy gap 4.22%. Equal monthly counts
over 85 selection months. No caliper expansion after observing outcomes.
Match balance (medians):

| Property | Qualified | Rejected |
|---|---:|---:|
| Economic proxy | 0.02278 | 0.02387 |
| BH-adjusted p | 0.0489 | 0.7069 |
| Half-life (sessions) | 4.34 | 9.17 |
| Log-spread SD | 0.03161 | 0.03906 |
| Return correlation | 0.8085 | 0.8421 |
| Hedge ratio | 0.8054 | 0.8584 |

Economic potential is approximately matched, other features are not.
The contrast is descriptive, not a causal effect of FDR.

## Portfolio experiment

Identical capacity, calendar (2001-02-28 to 2026-07-13), engine, costs,
qualification expiry, and first-touch rules. Original full 275-pair-month
control shown for context, not the matched comparison.

| Arm | Pair-months | Completed trades | Gross P&L | Net return | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|---:|
| Original control | 275 | 144 | +7.29% | -0.29% | -0.003 | -4.85% |
| Matched qualified | 212 | 111 | +1.50% | -4.20% | -0.138 | -6.97% |
| Matched rejected | 212 | 84 | +4.13% | -0.49% | -0.010 | -3.67% |

No terminal positions. Execution and borrow charges (initial-equity units)
qualified 4.36%/1.34%, rejected 3.36%/1.26%. Exit counts (qualified/rejected):
26/10 mean reversions, 24/13 stops, 48/40 expiry and 13/21 maximum hold.
Qualified trades triggered more often but net losses were greater; their
portfolio gross P&L was also worse, so costs alone do not explain it.
Matched portfolio is a new subset, not a replication of the full original
control; unmatched candidates are excluded by design.

## Independent first-touch event diagnostic

Across the complete R1 pool: 55,373 candidates, 380 unavailable due to
price-path completeness or insufficient endpoint follow-up, 32,876 valid
non-entries and 22,117 first executable entries. Fixed unit gross per
candidate, zero for valid non-entry, no compounding or concurrency limits,
no qualification expiry, original stop/mean/20-session exit with next-open
execution and actual borrow/leg costs. Thus these are not portfolio returns
or a counterfactual re-run of the matched portfolios. All 212 matched sets
had complete event paths.

| Outcome | Qualified | Rejected |
|---|---:|---:|
| Entries | 110 | 85 |
| Entry incidence | 51.89% | 40.09% |
| Mean gross per candidate | +10.07 bp | +0.58 bp |
| Mean net per candidate | -4.73 bp | -11.53 bp |
| Mean net per entry | -9.12 bp | -28.77 bp |
| Mean net per candidate, 2x costs on fixed fills | -19.53 bp | -23.64 bp |
| Mean reversion / stop / max hold (entries) | 31 / 28 / 51 | 15 / 18 / 52 |

Rejected minus qualified average net per candidate: -6.80 bp; descriptive
95% 12-month moving-block bootstrap interval [-40.75, +19.60] bp (2,000
draws, seed 42, month sums/counts including empty months between observed
match months). Interval spans zero. This uncertainty approximation does
not overcome shared tickers, structural changes, survivorship or prior
sample exploration. Matched event samples concentrate in 2008-12 and
2020-26 (90 of 212 each), and the five best independent completed trades
sum to 0.291/0.337 unit-gross returns across events (not portfolio P&L).
No demonstrated consistent positive economic edge in either group.

## Formation feature diagnostics (full available event pool)

Within-month average percentile ranks define quartiles; ties can make
counts unequal (notably BH-adjusted p). Mean net per candidate is in bp
from lowest to highest feature quartile:

| Formation feature | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| Adjusted p (Q1 strongest evidence) | -6.28 | -7.37 | -4.72 | +5.49 |
| Economic proxy | -5.12 | -6.22 | -5.39 | -1.39 |
| Half-life | -11.55 | -1.11 | -5.92 | +0.36 |
| Spread SD | -9.13 | -3.52 | -3.17 | -2.33 |
| Return correlation | -4.75 | -8.42 | -2.46 | -2.47 |

These are marginal associations, not controlled effects or an out-of-sample
signal rule. They do not authorize promoting the highest-p or longest-half-
life quartile; no weights or thresholds were tuned. Higher proxy and bigger
spread SD have less negative outcomes at the highest rank, but also fewer
entries; no monotonic predictor established.

## Decision

Statistical qualification may identify more opportunities and improve
isolated short-horizon outcomes yet it did not improve matched portfolio
returns. H-E does not demonstrate that rejected pairs are profitable or
that cointegration is harmful; the event outcome and portfolio outcome
answer different questions (expiry, repeated entries, competing signals,
position sizing and compounding). No control replacement, no learned score.
The historical universe and repeated experiments are not independent validation.

Reproduce: python scripts/run_economic_tradability.py.
[Portfolio](economic_tradability_portfolio.csv),
[events](economic_tradability_events.csv),
[match audit](economic_tradability_match_audit.json),
[balance](economic_tradability_balance.csv),
[feature quartiles](economic_tradability_feature_quartiles.csv),
[event subperiods](economic_tradability_event_subperiods.csv),
[portfolio exits](economic_tradability_portfolio_exits.csv).
Full candidate-level events, matches, portfolios and manifest in
data/results/opportunity_generation/economic_tradability_v1/.
