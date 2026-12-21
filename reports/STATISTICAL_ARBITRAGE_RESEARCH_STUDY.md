# From statistical qualification to economic tradability
## A retrospective study of S&P 500 pairs and market-regime gating

**Research closeout | 21 December 2026 | Negative economic result**

### Abstract

We investigated whether daily, same-sector equity pairs with historically cointegrated prices generate net mean-reversion profits, and whether market-state information improves entry timing. We rebuilt the historical control, audited execution, tested alternative qualification and opportunity-generation rules, measured forward spread persistence, matched qualified and rejected opportunities, and evaluated three frozen portfolios against three causal market-stress gates. Statistical qualification dramatically reduced the opportunity set but did not establish economically superior trades. Relaxing it increased turnover and losses. The most promising exploratory portfolios earned less than 0.5% annualized on the common 2007–2026 calendar before doubling costs; all nine gated variants underperformed their own ungated references. No robust, executable alpha is demonstrated. The contribution is a transparent, falsifiable investigation and an audited research pipeline, not a profitable trading system.

## 1. Hypothesis, scope and data

A pair trade buys one stock and shorts another against an estimated hedge. The thesis is that a temporary deviation of the hedged spread may reverse. Return correlation is not sufficient for price-level cointegration; cointegration in formation is not a guarantee of future stationarity, and stationarity itself is not a guarantee of net profit. Our original hypothesis required statistical qualification, followed by entry on a sufficiently large spread deviation. The second hypothesis used market stress to avoid poor entries.

Two historical baselines must not be mixed:

| Sample / engine | Qualified pair-months | Completed trades | Cumulative net |
|---|---:|---:|---:|
| Original upstream, 503-stock snapshot | 298 | 165 | -3.01% |
| Reconstructed 502-stock sample, Control V2 | 275 | 144 | -0.29% |

The original upstream matched-placebo analysis compared 298 qualified and 298 rejected snapshots: 165 versus 113 completed trades and -3.01% versus +2.01% net. Its matched interval spans zero; it is separate historical evidence, not an exact reconstruction. See [original baseline](BASELINE_RESULTS.md) and [placebo](MATCHED_PLACEBO_RESULTS.md).

The reconstructed constituent file contained 503 symbols; 502 yielded usable price data. VYLR was excluded because no valid OHLCV was available and it was added after the research cutoff. Nine other post-cutoff additions remain in the fixed constituent universe. We retained 6,670 sessions from 3 January 2000 through 13 July 2026. Raw checks returned 436 passes, 65 warnings and one structural failure (HUBB low above open); HUBB correction and SW/AMCR history truncations are documented, without overwriting raw inputs. Input hashes and exclusions are recorded in [reconstruction](BASELINE_RECONSTRUCTION.md). This is a retrospective fixed-current-membership universe, not historical S&P membership.

## 2. Engine validation and benchmark

We first addressed whether performance reflected a valid execution simulation. The timing-only reconstruction yielded 150 trades and +1.69%; the original snapshot was different, so that change cannot be assigned to strategy improvement. We traced signal eligibility at observation time versus fill time, first-touch arming and consumption, reset after returning inside the entry boundary, gap jumps past stop, qualification expiry, next-valid-open fills, stale marks, and terminal positions. We tested permissive alternatives rather than silently adopting a better-looking engine. Entry audit variants (no upper entry limit, no reset requirement, both permissive rules, disarm at stop boundary) produced 152 trades/-0.45%, 178/-2.89%, 254/-6.62% and 146/-0.99%; the corrected control was frozen at 144 trades. An independent daily ledger replay agreed to within 8.89e-15 in normalized NAV.

The control uses monthly formation, a 252-session formation window, same-sector candidates, directional Engle–Granger qualification and monthly Benjamini–Hochberg FDR at 10%, a capped candidate family, an estimated hedge and frozen spread statistics. Entry at 2 standard deviations, mean-reversion/stop/20-session max-hold/expiry exits, up to five positions of 20% initial gross allocation each, execution at the next valid open, 10 bp per traded leg notional each way and 3% annual short borrow. Position weights can drift with prices. Idle cash earns zero in this simulation. See [frozen control specification](../CONTROL_SPEC_V2.md) and [entry audit](ENTRY_RULE_AUDIT.md).

| Control V2, 28 Feb 2001–13 Jul 2026 | Value |
|---|---:|
| Gross P&L / initial capital | +7.2933% |
| Execution costs | -5.8229% |
| Borrow costs | -1.7650% |
| Net cumulative return | -0.2946% |
| Sharpe | -0.0028 |
| Maximum drawdown | -4.85% |
| Average gross exposure | 4.50% |
| Invested days | 14.88% |
| Completed trades | 144 |

Small rounding differences are possible. [Full ledger and results](CONTROL_V2_RESULTS.md).

## 3. Why opportunities were scarce

The funnel is not 55,000 independent potential trades: these are repeated monthly observations of pairs. It starts with 521,504 candidate-month snapshots, 133,300 tests, 59,672 cap-20 candidate snapshots and 55,373 non-FDR-eligible observations. Only 275 qualified pair-months survived (128 unique pairs, 103 of 306 months), yielding 144 completed trades after entry and portfolio constraints. The marginal filter audit found FDR was the binding restriction: dropping it alone admitted 55,098 more snapshots; other individual filters had zero marginal additions conditional on the remaining filters. This does not mean those other restrictions are universally irrelevant.

FDR controls the expected false-discovery proportion under statistical assumptions. It does not rank expected executable P&L. We therefore isolated hypotheses, used the same cost and execution model, and retained negative results.

## 4. Opportunity-generation ablations

Unless stated otherwise, the following use the full reconstructed control calendar, cumulative net return on initial portfolio capital (not annualized), and completed trades. Each block compares a fixed rule to its own baseline; the later common formation-window calendar is separate.

| Test and motivation | Variants (completed trades; cumulative net) | Finding |
|---|---|---|
| [Q1: qualification](opportunity_generation/PHASE25_QUALIFICATION_RESULTS.md) — was FDR excessively selective? | 10%: 144; -0.29%. 20%: 257; -5.57%. Raw p ≤ .05: 1,321; -43.63%. | 275/644/3,577 qualified snapshots respectively. Raw-p gross +7.79% versus +7.29% control despite much higher turnover. More trades did not pay. Raw p is diagnostic, not multiplicity-controlled evidence. |
| [E1: entry threshold](opportunity_generation/PHASE25_ENTRY_RESULTS.md) — were we waiting too long? | 1.5σ: 183; -3.74%. 2σ: 144; -0.29%. 2.5σ: 102; -1.80%. | Lower threshold increased trades without increasing economics; higher threshold did not rescue returns. |
| [C1: candidate cap](opportunity_generation/PHASE25_CAP_RESULTS.md) — was prescreening too narrow? | 10: 95; -2.11%. 20: 144; -0.29%. 30: 157; +5.00%. 50: 159; -8.04%. | Monthly FDR recomputed within each family. Qualified counts 178/275/326/356. Cap 30 interesting but nonmonotonic and exploratory. |
| [F1: formation horizon](opportunity_generation/PHASE25_FORMATION_RESULTS.md) — are relationships transient? | 126 sessions: 104; +0.51%. 252: 142; -1.10%. 504: 141; -6.07%. | Common calendar from Jan 2002, not the full control. Qualified 150/270/487; first-touch fractions 64%/53.3%/31.6%. Shorter formation not proof of durable edge. |
| [D1: regression direction](opportunity_generation/PHASE25_DIRECTION_RESULTS.md) — did demanding both directions reject opportunities? | Original max p: 144; -0.29%. Alphabetical fixed direction: 209; -9.13%. Multiplicity-adjusted minimum p: 153; -3.16%. | Neither alternative justified replacement. |
| [X1: expiry](opportunity_generation/PHASE25_EXPIRY_RESULTS.md) — was monthly requalification closing good trades? | On: 144; -0.29%. Off: 144; +1.35%. | Identical entry identities; no new entry in unqualified pairs. Of 54 original expiry exits, off produced 8 convergences, 39 max holds, 7 stops. |
| [R1: ranking](opportunity_generation/PHASE25_RANKING_RESULTS.md) — should we rank economic potential rather than significance? | Statistical: 433; -26.64%. Economic: 210; +21.07%. Equal blend: 300; -23.11%. | Top three monthly, 918 snapshots each. Economic Sharpe 0.185, drawdown -17.05%; five best completed trades contributed +29.47% initial equity, exceeding total gain. One marked terminal position. |
| [K1: correlation](opportunity_generation/PHASE25_CORRELATION_RESULTS.md) — were we demanding the wrong statistical properties? | Rank eligible family by correlation: 290; -6.76%. Pure correlation, fixed alphabetical fit, no cointegration/half-life screen: 301; -5.86%. | Both choose 918 snapshots, only six original FDR passes per arm. Neither generated net profit. |

Economic ranking used a formation-time proxy for expected spread reversion over the capped holding horizon, normalized by hedge gross notional and less modeled cost. It ranked economic promise, not a calibrated forecast of realized return. Only one of the 918 economic-ranked snapshots passed original FDR. The historical positive result is worth recording, but it is concentrated and selected retrospectively.

### 4.1 Persistence: formation stationarity vs forward behavior

[P1](opportunity_generation/PHASE25_PERSISTENCE_RESULTS.md) froze formation hedge and mean, matched all 275 qualified observations to rejected ones by month, sector and nearest correlation, and examined first passage and normalized spread drift over multiple horizons (5, 10, 20, 60, 126 sessions). At 20 sessions, 73.4% of qualified versus 62.4% of rejected paths visited the mean band. Paradoxically, 29.5% versus 21.8% ended outside 2σ at 20 sessions; at 126 sessions those figures were 60.1% and 39.9% (271 complete matched paths). Formation spread scales differ (0.0285 vs 0.0450), making normalized drift mechanically sensitive to scale. Forward ADF rejection at 126 sessions was 11.4% vs 12.9%, and at 252 sessions 10.4% vs 11.2%. Only seven qualified versus 26 rejected initially showed dislocations in the relevant diagnostic.

This evidence is consistent with formation properties failing to persist reliably and possibly being more relevant to shorter trade horizons, but it does not establish a universal cointegration decay law, prove overfitting by itself, or settle market efficiency. Mean visits, probability of an executable entry, magnitude, timing, adverse excursion and after-cost return are different quantities.

### 4.2 Economic matching: does FDR add tradable value?

[H-E](opportunity_generation/PHASE25_ECONOMIC_TRADABILITY_RESULTS.md) paired qualified and rejected observations by month, sector, and similar formation-time economic proxy (ratio 0.8–1.25). We matched 212 of 275; equal-capacity portfolio comparisons and separate first-touch events distinguish trade quality from crowding.

| Metric | Qualified | Matched rejected |
|---|---:|---:|
| Portfolio completed trades | 111 | 84 |
| Portfolio net return | -4.20% | -0.49% |
| Independent first-touch events | 110 | 85 |
| Mean net bps per candidate, including valid non-entries | -4.73 | -11.53 |

The rejected-minus-qualified event difference was -6.80 bp, paired interval [-40.75, +19.60] bp. Qualified candidates entered more often and had less-negative event economics, but their portfolios did worse. No clear incremental economic advantage is established. Across the 55,373-candidate diagnostic, 380 paths were unavailable, 32,876 valid paths never entered and 22,117 entered. These events are NOT simultaneous deployable trades. Feature quartiles are descriptive, dependent, and not a recipe for a new optimized filter.

### 4.3 Limited combinations

[B1](opportunity_generation/PHASE25_COMBINATIONS_RESULTS.md) tested exactly three fixed expiry-off combinations against their own expiry-on bases, without searching more combinations.

| Selection | Expiry on (trades; net) | Expiry off (trades; net) |
|---|---|---|
| Cap 30 | 157; +5.00% | 156; +10.33% |
| 126 sessions (later common start) | 104; +0.51% | 104; +0.05% |
| Economic ranking | 210; +21.07% | 201; +6.45% |

Cap30/expiry-off Sharpe 0.259 versus 0.141, maximum drawdown -4.15% versus -5.80%. The gain concentrates in 2008–12 (+13.05% in that period, losses over other broad periods); full-history annualized return about 0.389%. The economic ranking variants have one/two marked open positions. We preserved control C0, cap30/expiry-off C30X and original economic ranking ER1 (expiry on). No winner was promoted to validated strategy.

## 5. Market-regime experiment

We asked whether selectively blocking new entries during high market stress could help each frozen portfolio. Existing positions retain their usual exits. This isolates entry gating; it is not a new exit policy.

[Model protocol](../REGIME_EXPERIMENT_SPEC.md) and [model results](regime/PHASE4_MODELS_RESULTS.md): four features computed from information available at the signal close: 20-session SPY return and volatility, 60-session stock correlation, 20-session cross-sectional dispersion. 6,400 complete feature observations; 20 rolling 5-year train/1-year validation/1-year test folds, 4,911 test sessions. All models specify three states before fitting. Train-only scaling and state interpretation; equal-weight stress score (-zReturn + zVolatility + zCorrelation + zDispersion)/4 for KMeans and diagonal Gaussian HMM. Volatility terciles are the simple benchmark. HMM uses forward probabilities conditioned only on data through the current observation, not smoothed full-sequence labels. Of 100 HMM fits, 90 accepted and 10 rejected for low occupancy; every fold completed. Volatility, KMeans and HMM blocked 37.91%, 17.33% and 28.22% of test dates respectively. Code tests assess causality, not profitability.

### 5.1 Common-date economic results

Cash start 29 Dec 2006; first signal 3 Jan 2007; last mark 13 Jul 2026. [Full economic evaluation](regime/PHASE4_ECONOMIC_RESULTS.md).

| Frozen strategy | Gate | Completed trades | Net cumulative | Sharpe | Max drawdown |
|---|---|---:|---:|---:|---:|
| C0 | None | 137 | -0.25% | -0.002 | -4.85% |
| C0 | Volatility | 60 | -1.59% | -0.126 | -4.10% |
| C0 | KMeans | 85 | -5.21% | -0.324 | -6.94% |
| C0 | HMM | 61 | -3.14% | -0.264 | -5.04% |
| C30X | None | 151 | +10.10% | 0.292 | -4.15% |
| C30X | Volatility | 64 | -0.88% | -0.053 | -5.77% |
| C30X | KMeans | 97 | +0.03% | 0.007 | -7.96% |
| C30X | HMM | 70 | -0.15% | -0.006 | -4.48% |
| ER1 | None | 176 | +9.50% | 0.126 | -17.05% |
| ER1 | Volatility | 105 | -9.30% | -0.171 | -15.78% |
| ER1 | KMeans | 149 | +0.56% | 0.026 | -14.64% |
| ER1 | HMM | 127 | -10.60% | -0.157 | -18.76% |

ER1 ungated/KMeans/HMM each have one terminal marked position. All nine gates reduced own-reference net return and Sharpe. Ungated annualized returns C0 -0.013%, C30X +0.495%, ER1 +0.467%: even the best are economically weak. On C30X, completed base trades entered on HMM-blocked days contributed +10.95% initial equity, descriptive attribution, not a counterfactual. Some stressed conditions may contain the dislocations a reversal strategy needs; the proposed blanket risk-off gate removed useful opportunities as well as bad ones.

### 5.2 The three final stress tests

1. **Paired uncertainty:** 10,000 block-bootstrap replicates with 20- and 60-session blocks. C0, 20-session blocks, adjusted 98.33% intervals for daily net difference (bp): volatility -0.031 [-0.237,+0.150], KMeans -0.106 [-0.308,+0.063], HMM -0.063 [-0.268,+0.114]. No primary interval excludes zero. Serial dependence and repeated exploration remain limitations.
2. **Actual doubled-cost simulations:** fees/slippage and annual borrow rates doubled and portfolios re-executed, not just a spreadsheet deduction.

| Portfolio | Ungated | Volatility | KMeans | HMM |
|---|---:|---:|---:|---:|
| C0 | -7.15% | -4.70% | -9.34% | -6.22% |
| C30X | +1.20% | -4.46% | -5.28% | -4.06% |
| ER1 | -0.81% | -14.72% | -7.67% | -16.91% |

Only C30X ungated remained nominally positive: +1.20% cumulative over ~19.5 years, annualized +0.061%, Sharpe 0.044 and drawdown -9.12%. That is not meaningful economic value.

3. **Timing placebos:** 199 within-year shifted gates for each C0 gate (597 complete reruns). Ranks of actual mean daily net return amongst their own placebos: volatility 49.25th, KMeans 0.50th, HMM 29.65th percentile. Descriptive upper-tail p-values .510/.995/.705. Actual net returns -1.59%/-5.21%/-3.14%, placebo medians -1.55%/-1.65%/-2.26%. Actual timing did not beat shifted timing. These are retrospective null comparisons, not independent prospective tests.

[Robustness report and evidence](regime/PHASE4_ROBUSTNESS_RESULTS.md).

## 6. Limitations and validity

- **Universe:** fixed present-day constituents projected backward; omissions of delisted securities, historical membership, corporate action history and survival bias. Common arms inherit this bias.
- **Data:** adjusted daily public OHLCV, vendor revisions, imperfect timestamp and price realism; raw data are not redistributed. Daily bars cannot establish intraday executable quotes or queue priority.
- **Trading model:** simplified uniform execution cost and borrow, no locate availability/recalls, realistic liquidity participation, spread/impact curves, financing or cash yield. Low and unequal exposure; returns on total capital are not comparable to per-trade returns or an always-invested equity benchmark without adjustment.
- **Inference:** repeated names, dates, overlapping horizons and regimes mean events are dependent; few concentrated trades, uncertain confidence intervals. Estimated hedge, half-life and fitted spread scales are noisy. Cointegration is not permanent.
- **Selection:** walk-forward protects against certain training-time leakage, not research-level repeated testing. Entire historical timeline has been inspected; challengers selected after exploration. No independently untouched holdout; no credible claim of out-of-sample alpha beyond retrospective temporal splits.
- **Interpretation:** a failed specific pairs/gating framework is not proof of market efficiency or universal absence of statistical arbitrage. Nor is a positive historical arm sufficient evidence of inefficiency.

## 7. What we learned and disposition

1. Statistical significance and economic significance are distinct. FDR was the numerical funnel bottleneck, but removing it dramatically worsened returns. It is not a profitability selector.
2. More signals are not an edge. Entry magnitude, convergence speed, adverse moves, execution cost and available capital must jointly produce net expected value.
3. Time-local formation may matter, yet short formation and forward persistence tests did not yield a robust economic alternative. Our suspicion was worth testing, not a confirmed universal result.
4. Selecting by economic promise is a sensible research question; our proxy yielded a concentrated exploratory result, not reliable profitability.
5. A sophisticated regime model cannot manufacture a missing underlying edge. Blocking stress states reduced already scarce opportunities and harmed net results. We reject the specified gate for these strategies on this sample; we do not reject regime modeling for every future hypothesis.
6. Auditability matters: execution-state tests, ledger replay, controlled ablations, frozen challengers, actual cost reruns and placebos are reusable research assets.

**Decision:** close this retrospective study. Preserve C0, C30X, ER1 and all negative evidence as research artifacts, not deployment candidates. Do not invert gates, alter cutoffs or choose new combinations simply because the old sample suggests a higher return. The next research begins with a distinct economic mechanism and cost-adjusted opportunity definition; see [next-edge research plan](NEXT_EDGE_RESEARCH_PLAN.md).

## 8. Reproducibility and evidence

See [report index](README.md) for all detailed reports and compact machine-readable CSV/JSON comparisons; [script guide](../scripts/README.md) for the pipeline order, dependency and historical audit entry points; [opportunity protocol](../OPPORTUNITY_EXPERIMENT_SPEC.md), [regime protocol](../REGIME_EXPERIMENT_SPEC.md), and [Phase 4 plan](../PHASE4_PLAN.md) for design choices. Install requirements and run python -m pytest -q tests before changing the engine. Rebuild data using recorded reconstruction inputs and hashes before reproducing the frozen control and experiment sequence. Generated raw panels and ledgers are ignored by Git; fresh vendor downloads need not reproduce this recorded snapshot exactly. All 37 automated tests passed in the closeout rerun; this checks implemented invariants, not profitability. The individual reports, protocols and retained compact artifacts are authoritative for precise settings and unrounded numbers.
