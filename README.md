# S&P 500 Statistical Arbitrage Research

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Research Status](https://img.shields.io/badge/status-placebo%20test%20complete-2563EB)](reports/MATCHED_PLACEBO_RESULTS.md)

A reproducible walk-forward study of whether same-sector S&P 500 pairs selected with correlation and cointegration exhibit economically meaningful out-of-sample mean reversion.

The project deliberately preserves negative results. The frozen cointegration baseline produced positive gross trading P&L but did not survive realistic costs. A pre-specified matched-placebo experiment then found no reliable evidence that cointegration qualification improved economic outcomes beyond same-sector correlation.

## Result at a glance

| Metric | Frozen baseline |
|---|---:|
| Evaluation period | March 2001 to July 2026 |
| Securities | 503 current S&P 500 constituents |
| Completed trades | 165 |
| Gross trading P&L | +5.49% |
| Execution costs | -6.43% |
| Short-borrow costs | -2.06% |
| Net return | **-3.01%** |
| Annualized return | -0.12% |
| Sharpe ratio | -0.07 |
| Maximum drawdown | -6.50% |
| Win rate | 45.45% |
| Days invested | 15.73% |

![Baseline P&L attribution](reports/figures/03_pnl_attribution.png)

The central result is not that mean reversion was absent. Forty-four trades exited through the mean-reversion rule and contributed +21.16% net P&L. However, stop-loss exits contributed -18.65%, qualification expiry contributed -5.27%, and implementation costs erased the remaining gross edge.

Read the full [baseline results report](reports/BASELINE_RESULTS.md) or the pre-result [backtest specification](BACKTEST_SPEC.md).

### Incremental-information test

Every one of the 298 qualified pair-months was matched to a same-month,
same-sector candidate with nearly identical formation correlation that
failed cointegration qualification.

| Matched-placebo result | Qualified | Placebo |
|---|---:|---:|
| Pair-month snapshots | 298 | 298 |
| Completed trades | 165 | 113 |
| Gross trading P&L | +5.49% | +8.63% |
| Net portfolio return | **-3.01%** | **+2.01%** |
| Entry occurred | 51.34% | 36.24% |
| Mean reversion occurred | 13.09% | 4.70% |
| Stop loss occurred | 13.42% | 5.37% |

Cointegration produced more entries and more mean reversions, but also more
stop-outs and higher execution costs. Paired 95% bootstrap intervals for
both gross and net P&L differences included zero. The experiment therefore
found **no demonstrated incremental economic value**, rather than proving
that either method is universally superior.

Read the [matched-placebo results report](reports/MATCHED_PLACEBO_RESULTS.md)
or its pre-result [experimental specification](PLACEBO_SPEC.md).

## Research question

> Does rolling cointegration add out-of-sample information beyond same-sector return correlation, and is that information strong enough to survive realistic implementation costs?

The baseline answers the economic part of that question negatively under the frozen portfolio rules and modeled costs. The matched-placebo experiment also found no statistically reliable improvement in gross or net pair-month P&L from cointegration qualification.

## Research design

```mermaid
flowchart TD
    A["Current S&P 500 constituents"] --> B["Adjusted daily OHLCV"]
    B --> C["Validation and documented cleaning"]
    C --> D["Aligned price and eligibility panels"]
    D --> E["Same-sector correlation candidates"]
    E --> F["Bidirectional Engle-Granger tests"]
    F --> G["Monthly FDR correction"]
    G --> H["Frozen walk-forward portfolio"]
    H --> I["Costs, diagnostics, and reporting"]
    G --> J["Correlation-matched failed-FDR placebo"]
    J --> K["Paired outcome and bootstrap comparison"]
```

### Pair selection

- Same GICS sector
- 252-session formation window
- At least 200 overlapping return observations
- Minimum return correlation of 0.50
- Maximum 10 partners per security
- Maximum 20 tested candidates per sector and month
- Same-issuer share classes excluded using CIK
- Bidirectional Engle-Granger tests on log prices
- Conservative p-value: the larger p-value from the two regression directions
- Monthly Benjamini-Hochberg false-discovery-rate control at 10%
- Positive hedge ratio from 0.10 to 10.0
- Estimated half-life from 2 to 60 sessions

### Frozen trading rules

- Signal generated at the close; execution at the next available open
- First-touch entry when `2 <= |z| < 4`
- Mean-reversion exit when `|z| <= 0.5`
- Stop when `|z| >= 4`
- Maximum holding period of 20 sessions
- Close when the pair fails the next monthly qualification
- Maximum five simultaneous pairs
- Maximum one active pair per security
- Maximum 20% entry-time gross exposure per pair
- 10 basis points of one-way execution cost per traded leg
- 3% annualized short-borrow cost

All baseline decisions were documented in [BACKTEST_SPEC.md](BACKTEST_SPEC.md) before portfolio results were evaluated.

## What the baseline found

### Historical cointegration was rare

- 527,295 rolling candidate snapshots
- 135,543 bidirectional cointegration tests
- 298 qualified pair-months in the locked baseline
- 136 unique qualified pairs
- Only 105 of 306 selection months contained at least one qualified pair

### Out-of-sample convergence was unstable

The event study recorded 168 entry events:

- 33.3% reached `|z| <= 1.0`
- 23.2% reached `|z| <= 0.5`
- 14.9% crossed the fitted spread mean

### Trading frictions mattered more than the final headline suggests

![Baseline equity curve](reports/figures/01_net_equity_curve.png)

Gross completed-trade P&L was positive, but execution costs exceeded it before borrow costs were included. This distinguishes a weak, expensive signal from a strategy with no observable mean-reversion effect.

### Relationship breakdown was the dominant failure mode

![Exit diagnostics](reports/figures/04_exit_diagnostics.png)

Profitable convergence and rapid breakdown coexisted. The matched-placebo
test found that cointegration increased both behaviors without reliably
improving P&L. The next research stages test full parameter and cost
sensitivity, followed by the pre-specified market-stress filter.

## Repository structure

```text
.
|-- BACKTEST_SPEC.md
|-- PLACEBO_SPEC.md
|-- config.py
|-- data/
|   |-- metadata/          # committed compact summaries and cleaning decisions
|   |-- raw/               # downloaded data; ignored
|   |-- processed/         # cleaned security files; ignored
|   |-- panels/            # aligned matrices; ignored
|   |-- research/          # large generated research files; ignored
|   `-- results/           # detailed backtest outputs; ignored
|-- reports/
|   |-- BASELINE_RESULTS.md
|   |-- MATCHED_PLACEBO_RESULTS.md
|   |-- figures/
|   `-- tables/
|-- scripts/
|   |-- download_constituents.py
|   |-- download_prices.py
|   |-- validate_data.py
|   |-- inspect_anomalies.py
|   |-- build_processed_data.py
|   |-- build_panels.py
|   |-- generate_candidates.py
|   |-- test_cointegration.py
|   |-- analyze_cointegration_sensitivity.py
|   |-- build_baseline_pairs.py
|   |-- run_spread_event.py
|   |-- run_baseline_backtest.py
|   |-- analyze_backtest.py
|   |-- build_matched_placebo_pairs.py
|   |-- run_matched_placebo_backtests.py
|   `-- analyze_matched_placebo_outcomes.py
`-- requirements.txt
```

## Reproducing the study

### 1. Clone and create an environment

```bash
git clone https://github.com/Sirius-5107/sp500-statistical-arbitrage.git
cd sp500-statistical-arbitrage
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Run the pipeline

```bash
python scripts/download_constituents.py
python scripts/download_prices.py
python scripts/validate_data.py
python scripts/inspect_anomalies.py
python scripts/build_processed_data.py
python scripts/build_panels.py
python scripts/generate_candidates.py
python scripts/test_cointegration.py
python scripts/analyze_cointegration_sensitivity.py
python scripts/build_baseline_pairs.py
python scripts/run_spread_event.py
python scripts/run_baseline_backtest.py
python scripts/analyze_backtest.py
python scripts/build_matched_placebo_pairs.py
python scripts/run_matched_placebo_backtests.py
python scripts/analyze_matched_placebo_outcomes.py
```

Yahoo Finance data is downloaded locally and intentionally excluded from Git. Exact results may change when Yahoo revises historical adjusted data or when the present-day S&P 500 constituent list changes.

## Validation and research integrity

The baseline implementation passed the following checks:

- Trade P&L reconciles to final equity within floating-point tolerance
- Every entry executes strictly after its signal
- Every exit executes strictly after its exit signal
- No trade begins beyond the stop boundary
- No security appears in two simultaneous pairs
- The portfolio holds at most five active pairs

Additional safeguards include same-issuer exclusion, documented data overrides, monthly multiple-testing correction, deterministic signal ranking, next-open execution, realistic costs, and preservation of negative results.

## Limitations

- **Survivorship bias:** the universe uses current constituents rather than point-in-time S&P 500 membership.
- **Research-grade data:** Yahoo Finance is not an institutional point-in-time market-data source.
- **Simplified execution:** fixed costs replace security-specific bid-ask spread and market-impact models.
- **Borrow assumptions:** security-specific borrow fees and locate availability are not modeled.
- **Sparse sample:** only 165 completed baseline trades limit sector and subperiod inference.
- **No profitability claim:** this repository documents a research result, not a deployable strategy.

## Research roadmap

Completed:

1. Frozen baseline portfolio and validation
2. Correlation-matched placebo experiment
3. Paired snapshot inference with 10,000 bootstrap replications

Next:

1. Full predeclared cost and parameter sensitivity grids
2. Expanding-history market-stress filter
3. Breakdown-risk modeling only after the non-ML evidence is complete

The baseline will not be overwritten by later experiments, and full grids will be published without selecting only the best-performing cell.

## License

Released under the [MIT License](LICENSE).
