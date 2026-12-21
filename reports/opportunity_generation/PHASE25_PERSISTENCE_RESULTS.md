# Phase 2.5 — P1 forward persistence

## Question

Do statistically qualified formation spreads continue to behave similarly
after formation, or do their deviations grow with time? This diagnostic does
not simulate trades. [Step 9](../../OPPORTUNITY_EXPERIMENT_SPEC.md) freezes
the original hedge ratio, intercept, mean and standard deviation as of each
formation close. No rolling refit or later qualification is used.

All 275 control pair-months matched one distinct non-FDR candidate from
the R1 eligible pool, same calendar month and sector, nearest formation
return correlation (median absolute difference 0.00237). Greedy matching
in pair-ID order without replacement within the candidate-month pool;
same underlying ticker may recur across time and pairs. 271 matched
pairs have complete price paths through 126 sessions and form the common
cohort at every horizon; 4 matched sets excluded. 274 have data through
20 sessions. Median formation correlation qualified/rejected was
0.8262/0.8245 in the common cohort. Median fitted half-life 4.18/11.93
sessions, formation log-spread SD 0.0285/0.0450, and initial absolute z
0.691/0.847. Thus groups are similar in correlation, not necessarily
initial z, half-life or volatility scale. Both use the original lower-p
spread orientation.

## Forward deviation from the frozen formation mean

| Sessions | Qualified median absolute z | Rejected median absolute z | Qualified outside 2 sigma | Rejected outside 2 sigma | Qualified visited mean band | Rejected visited mean band |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.969 | 0.950 | 18.8% | 17.7% | 56.5% | 44.3% |
| 10 | 1.096 | 1.042 | 26.6% | 19.9% | 66.1% | 52.4% |
| 20 | 1.317 | 1.144 | 29.5% | 21.8% | 73.4% | 62.4% |
| 60 | 1.858 | 1.282 | 47.6% | 30.3% | 86.7% | 74.5% |
| 126 | 2.510 | 1.515 | 60.1% | 39.9% | 90.0% | 82.7% |

Mean-band visit is any future close within +/-0.5 formation SD, regardless
of initial position (not equivalent to a profitable trade). Outside 2 sigma
is measured at the terminal session, not an absorbing event. At 126 sessions
29.5% of qualified and 14.0% of rejected snapshots were outside 4 sigma.
Median forward residual SD relative to formation SD at 20 sessions was
0.644/0.433 and at 126 was 1.286/0.905. Narrower qualified formation SD
mechanically amplifies normalized deviations; in-sample selection and
regression to the mean can generate this pattern even without a changing
true relationship.

## Directional first passage from an initial dislocation

Only 7 qualified and 26 rejected spreads were initially between 2 and 4
sigma in the common cohort; these are not the actual trade entries.

| Group | Horizon | Converged first | Stop first | Neither |
|---|---:|---:|---:|---:|
| Qualified | 20 | 2 | 4 | 1 |
| Rejected | 20 | 5 | 6 | 15 |
| Qualified | 126 | 3 | 4 | 0 |
| Rejected | 126 | 12 | 12 | 2 |

Close-based first passage, with no execution assumption. Small denominators
and unequal initial dislocation frequencies prohibit strong comparisons.

## Forward-only frozen residual ADF diagnostic

| Forward sessions | Matched observations per group | Qualified p < 0.05 | Rejected p < 0.05 |
|---:|---:|---:|---:|
| 126 | 271 | 11.4% | 12.9% |
| 252 | 269 | 10.4% | 11.2% |

ADF uses a constant and fixed lag 1 on forward residuals without refitting
the cointegration regression. Short-sample ADF has limited power; dependent
tests and repeated snapshots mean these are descriptive rejection
frequencies, not calibrated family-level inference or evidence that all
other spreads have unit roots.

## Interpretation

Qualified spreads visit their formation mean more often over short horizons,
yet they exhibit larger later deviations in formation-volatility units
and little apparent forward stationarity advantage in this matched sample.
The data support investigating limited economic persistence and a possible
formation-to-forward calibration gap. They do not establish a universal
cointegration expiry or market efficiency/inefficiency, and cannot
separate genuine beta/mean shifts from selection effects, different volatility
scales and stationary but persistent excursions. Common complete-path
conditioning and overlapping windows, current-constituent bias and
no independent holdout further limit inference.

Next: H-E (incremental predictive value of qualification for executable
cost-adjusted convergence), not a new trading control. Specify its matching
and forward economic outcomes before testing. No new regime fit.

Reproduce: python scripts/analyze_spread_persistence.py.
[Horizon summary](persistence_horizon_summary.csv),
[first passage](persistence_first_passage.csv),
[ADF summary](persistence_adf_summary.csv),
[availability](persistence_availability.csv),
[match audit](persistence_match_audit.json).
Full individual paths' summary measurements, matched identities and
manifest remain in data/results/opportunity_generation/persistence_v1/.
