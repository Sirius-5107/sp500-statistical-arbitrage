# Next research brief: find a plausible, executable economic edge

**Status:** proposed acceptance criteria, awaiting the user's direction on idea sources. No new signal selected, data searched, model fitted or return forecast made. The completed pairs/regime investigation is frozen as a separate study.

## 1. Objective

Find a repeatable reason why a tradable price is temporarily wrong, identify who or what creates the opportunity and why it persists long enough to execute, and demonstrate that net incremental returns on committed capital are substantial rather than nominally positive.

The previous best common-date challenger earned 10.10% cumulative in ~19.5 years (0.495% annualized, Sharpe 0.292), and just 1.20% cumulative under doubled costs. That is not a viable target. We seek a hypothesis that can pass economic, execution, statistical and operational tests before increasing model complexity.

An opportunity is a timestamped decision that uses available information, produces a specific order at a realistically attainable price, has measurable gross payoff, known failure conditions, and enough repeated realizations and capacity to matter. A high p-value significance score, a large z-score or a high model accuracy is not sufficient. Neither is merely finding a profitable backtest.

## 2. Proposed gates (agree before looking at idea outcomes)

These are prospective research targets, not market forecasts, optimized thresholds or guarantees. They are deliberately demanding; adapt them **before** inspecting results if the asset class, capital, risk mandate or execution frequency requires different hurdles.

| Criterion | Proposed research hurdle | Why |
|---|---|---|
| Economic magnitude | Target ≥5% annualized net excess return on committed capital above a comparable cash/financing benchmark (not per-trade gross notional). | At $1m illustrative committed capital, $50k annual incremental net value rather than a few hundred dollars over years. |
| Risk-adjusted | Net excess Sharpe ≥1.0, with uncertainty and drawdown reported. | Reward must justify the risks actually taken, not only directional exposure. |
| Drawdown | Target maximum drawdown ≤10–15% at fixed risk and leverage budget; examine tail scenarios separately. | A good average may hide catastrophic losses. |
| Cost resilience | Clearly positive net excess at realistic base costs and 1.5× friction; positive at 2× as a robustness hurdle, and report break-even costs. | Small modeled P&L can vanish with modest friction. |
| Frequency and capacity | Estimate independent opportunity frequency and holding time, available notional, concurrent exposure, turnover, and deployable capital. Aim for hundreds of genuinely informative events where feasible; show effective sample size and power. | Count alone cannot establish profitability; capacity cannot be assumed. |
| Stability | Report by predeclared time blocks, liquidity conditions, and securities; remove top events and audit contribution concentration. No single burst or security should explain the entire economics. | We should not mistake one crisis or outlier for a repeatable edge. |
| Validation | Untouched chronological/prospective evaluation at fixed rules, paired uncertainty and explicit multiplicity accounting. Require positive incremental net expectancy with convincing uncertainty bounds, not just point estimates. | Historical tuning is not fresh evidence. |
| Executability | Document quote/auction/fill assumptions, relevant latency, spread, fees, borrow, financing, impact and participation/size limitations; use timestamped inputs and executable prices. | If we cannot realistically observe and execute, the signal is not a tradable edge. |

Evaluate both unlevered and explicitly risk-budgeted results, never amplify tiny returns by arbitrary leverage. Compare against cash with the same collateral/financing constraints and a risk-matched passive or simple strategy benchmark where relevant; separate market, sector, size or other factor exposure from proposed alpha. Compute excess returns consistently, without double-counting financing or yield. Use annualized statistics only with a defensible calendar and report raw dollars, duration, gross and net P&L too.

### Opportunity-level arithmetic

For each candidate action, estimate out-of-sample net payoff in basis points on executable gross notional:

    Expected net = probability-weighted gross payoff
                 - round-trip spread, commissions, fees and slippage
                 - holding-period borrow and financing
                 - size-dependent market impact

Measure opportunity frequency, overlap, rejected/missed fills and tails. A simple illustration (not a prediction): an expected gross payoff of 35 bp minus 25 bp friction leaves 10 bp per executed notional; a 10 bp cost error consumes it entirely. Even a well-estimated 10 bp net edge is insufficient if capacity, frequency and risk cannot generate meaningful returns on committed capital. Simulate finite capital, realistic position overlap, and compounding rather than multiplying an isolated event average by all hypothetical events.

## 3. Research phases and go/no-go decisions

| Phase | Work | Deliverables | Stop or advance |
|---|---|---|---|
| A — idea intake | User supplies where to look. Translate each idea into a mechanism, counterparties/constraints, order direction, trading horizon, expected magnitude and why competition has not erased it. | Ranked idea cards and source/evidence log; explicit alternative explanations. | Reject stories with no testable mechanism or executable action. Choose one or a small predeclared family with the user. |
| B — feasibility | Check data coverage, availability timestamps, historical universe, liquidity/borrow needs, achievable orders, fees and capacity; inspect metadata and development-only diagnostics. Estimate cost and minimum effect size. | Data audit, cost model, capital/capacity estimate, leakage checklist, experiment specification and holdout split. | Reject unavailable or unreliable data, non-executable timing, or implausible cost margin. |
| C — event-level falsification | Define eligible events, horizons, actions and outcomes including non-entries. Compare simple rules against matched/neutral alternatives and time-shift or other appropriate nulls. Use training-only estimates; avoid overlapping-label leakage with purging/embargo where relevant. | Event ledger, gross/net payoff distributions, hit/payoff/tail metrics, clustered/block uncertainty, opportunity count, break-even friction, development results. | Reject weak economic effect or uncertainty too large to answer. More model complexity is not a remedy for absent signal. |
| D — portfolio simulation | Implement the simplest economically justified strategy, with finite capital, actual costs at each fill, realistic risk and position constraints. Verify fills, independent ledger and benchmark accounting. | Reproducible simulator, orders/trades/NAV, benchmark and exposure attribution, capital-level economics, tests. | Reject if net capital returns, drawdown, execution or capacity fail agreed gates. |
| E — robustness and frozen test | Freeze strategy and research degrees of freedom; vary costs, reasonable execution assumptions, subperiods and concentration checks. Then evaluate untouched data once or prospectively; disclose every tested variant. | Stress matrix, frozen configuration and code/data hashes, independent test report and final go/no-go. | Reject or classify as unresolved if independent evidence is insufficient; no retuning on the test. Any revision starts a new declared experiment with fresh validation. |
| F — research closeout | Explain mechanism, failures, assumptions and whether observed magnitude survives costs and uncertainty. | Standalone research report, compact evidence, clean reproducible repository, honest CV-ready claim and next-step recommendation. | A failed hypothesis is a valid study; do not present it as alpha. |

## 4. Experiment discipline

- Separate development from evaluation before inspecting outcomes; the 2000–2026 pairs data already studied here cannot be called untouched for closely related hypotheses.
- Log all ideas and parameter trials including failures. Predeclare primary endpoint, thresholds, uncertainty method, multiple-testing family, and what would falsify the mechanism.
- Use an appropriate time-dependent and security-dependent null; do not treat overlapping pair-months or every bar as independent samples. Estimate power for economically useful effect, not the smallest possible significant effect.
- Start with simple baselines and placebo tests. Add a model only when it addresses an identified economic bottleneck and its incremental value can be measured against the simple baseline.
- Use timestamp-safe point-in-time data, historical membership and delisting information when required; reconcile gross, execution, borrow/financing, cash and net returns. Distinguish simulated execution from paper/live orders.
- Track each candidate's status: rejected (why), unresolved (missing data/power), passed development, or independently validated. Never use the same evaluation sample to choose and confirm a winner.
- No new pairs threshold, HMM gate inversion, feature combinations or formation-window optimizations on the exhausted study sample as presumed fixes.

## 5. Expected final deliverables for the new project

1. Mechanism and opportunity research memo (prioritized hypotheses, evidence, counterarguments, clear falsification).
2. Data and execution feasibility report with realistic friction, capacity, benchmark and capital-budget assumptions.
3. Versioned, predeclared experiment protocol and split manifest.
4. Clean reproducible research code, automated leakage and execution tests, audit trail and compact event/portfolio result tables.
5. Economic evaluation showing gross-to-net waterfall, per-event versus portfolio economics, drawdown, risk-adjusted excess, capacity and concentration.
6. Independent evaluation and robustness report, or explicit explanation of why data cannot support one.
7. Final study, GitHub documentation and concise defensible resume/interview summary. No promise of positive alpha.

**Immediate next decision:** the user will identify where to look for ideas and directions. Agree on the research hurdles and select the first mechanism before downloading new data or choosing models. Reuse infrastructure from the closed study only where its assumptions fit the new hypothesis.
