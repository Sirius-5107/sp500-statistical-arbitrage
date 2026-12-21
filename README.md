# S&P 500 statistical arbitrage — research branch

A walk-forward investigation of same-sector pairs trading and whether market-regime gating can improve a defensible, cost-aware control. The completed study preserves negative findings rather than optimizing parameters against the historical test period. **No robust economic edge was demonstrated.**

Start with the [consolidated research study](reports/STATISTICAL_ARBITRAGE_RESEARCH_STUDY.md), then the [next-edge research plan](reports/NEXT_EDGE_RESEARCH_PLAN.md).

## Current findings (reconstructed 502-stock sample)

| Experiment | Trades | Net return | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| Control V2: 10% FDR, 2 sigma | 144 | -0.29% | -0.003 | -4.85% |
| FDR 20% | 257 | -5.57% | -0.106 | -10.29% |
| Raw p <= 0.05 | 1,321 | -43.63% | -0.557 | -46.56% |
| Entry 1.5 sigma | 183 | -3.74% | -0.090 | -7.28% |
| Entry 2.5 sigma | 102 | -1.80% | -0.059 | -5.03% |
| Candidate cap 10 | 95 | -2.11% | -0.077 | -5.32% |
| Candidate cap 30 | 157 | +5.00% | +0.141 | -5.80% |
| Candidate cap 50 | 159 | -8.04% | -0.230 | -9.11% |
| Fixed alphabetical direction | 209 | -9.13% | -0.193 | -10.70% |
| Adjusted minimum p-value | 153 | -3.16% | -0.080 | -7.11% |
| Qualification expiry off | 144 | +1.35% | +0.045 | -4.96% |
| Statistical ranking | 433 | -26.64% | -0.547 | -28.05% |
| Economic ranking | 210 | +21.07% | +0.185 | -17.05% |
| Equal-blend ranking | 300 | -23.11% | -0.239 | -32.20% |
| Correlation bridge | 290 | -6.76% | -0.153 | -10.35% |
| Pure correlation | 301 | -5.86% | -0.137 | -9.43% |
| Matched FDR-qualified | 111 | -4.20% | -0.138 | -6.97% |
| Matched FDR-rejected | 84 | -0.49% | -0.010 | -3.67% |
| Cap 30 + expiry off | 156 | +10.33% | +0.259 | -4.15% |
| Economic ranking + expiry off | 201 | +6.45% | +0.074 | -17.09% |

All rows use the same 2001-02-28 to 2026-07-13 calendar, frozen prices and costs. The broader raw-p arm increases turnover without materially increasing gross P&L. These are exploratory historical comparisons, not evidence of out-of-sample profitability. The older 503-stock baseline and matched-placebo results remain separate (different input snapshot and engine).

Ranking results are exploratory: the economic-only arm has one terminal open position and five best completed trades contributed more than its entire cumulative gain; no control replacement. See [R1](reports/opportunity_generation/PHASE25_RANKING_RESULTS.md).

Direct [persistence analysis](reports/opportunity_generation/PHASE25_PERSISTENCE_RESULTS.md) found higher short-run mean-band visits but greater long-run normalized deviations among qualified versus correlation-matched rejected pairs. Different formation spread scales and selection effects prevent causal interpretation.

[H-E](reports/opportunity_generation/PHASE25_ECONOMIC_TRADABILITY_RESULTS.md) found that matched qualified snapshots had more entries and less-negative independent event outcomes but worse portfolio net return than economically matched rejections; uncertainty spans zero. [B1](reports/opportunity_generation/PHASE25_COMBINATIONS_RESULTS.md) found cap 30 + expiry off improved its historical base, but gains concentrate in 2008–12; no control replacement.

Formation-window sensitivity uses a later common start (January 2002) and is documented separately in [F1](reports/opportunity_generation/PHASE25_FORMATION_RESULTS.md): 126/252/504 sessions generated 104/142/141 trades and +0.51%/-1.10%/-6.07% net return. These results are not directly comparable with the full-calendar table above.

## Research roadmap

1. **Control reconstruction and engine validation — complete.** Timing, entry-state, data failure and qualification-expiry repairs; independent ledger reconciliation.
2. **Regime feature construction and protocol — complete.** Four lag-safe market features, prescribed walk-forward folds; models now fitted in Phase 4.1.
3. **Opportunity-generation diagnosis - complete.** All individual hypotheses, economic tradability and three limited combinations complete; opportunity research closed pending independent validation.
4. **Regime models and economic evaluation - complete (negative result).** [Phase 4 plan](PHASE4_PLAN.md): original frozen control plus two exploratory challengers (cap 30 + expiry off and original economic ranking with expiry on); volatility, KMeans, Gaussian HMM, causal entry gating, costs, uncertainty, placebo and validation. [Phase 4.0–4.1 completed](reports/regime/PHASE4_MODELS_RESULTS.md): common-date references, 20 folds and causal gate files. [Phase 4.2–4.3](reports/regime/PHASE4_ECONOMIC_RESULTS.md): all nine gated arms underperform their own references; bootstrap, actual 2x-cost and all 597 placebo runs complete; [robustness](reports/regime/PHASE4_ROBUSTNESS_RESULTS.md) and [final assessment](reports/FINAL_RESEARCH_ASSESSMENT.md). No robust economic edge demonstrated; independent validation unresolved.

5. **New economic-edge discovery - proposed, not started.** Awaiting direction on idea sources and approval of [research hurdles](reports/NEXT_EDGE_RESEARCH_PLAN.md); this historical study is closed.

Read the [report index](reports/README.md), [opportunity-generation protocol](OPPORTUNITY_EXPERIMENT_SPEC.md) and [regime experiment specification](REGIME_EXPERIMENT_SPEC.md).

## Repository guide

| Location | Role |
|---|---|
| `config.py` | Data paths and frozen research parameters |
| `scripts/` | Data preparation, selection, execution, analysis and historical audit entry points; see [script guide](scripts/README.md) |
| `tests/` | Synthetic execution, leakage and feature arithmetic tests |
| `reports/` | Historical baseline, reconstruction, corrected control, and research checkpoints |
| `reports/opportunity_generation/` | Protocol-linked ablation results and compact machine-readable comparisons |
| `data/metadata/` | Documented cleaning overrides and small reproducibility metadata |
| `data/raw/`, `data/processed/`, `data/panels/`, `data/research/`, `data/benchmark/`, `data/results/` | Generated inputs/outputs; ignored by Git |

## Reproduction

Python 3.11+ is required. Install with `python -m pip install -r requirements.txt`. Run `python -m pytest -q tests` for synthetic tests. For a new data snapshot, follow the [pipeline guide](scripts/README.md); downloads may differ from the recorded data. For an already reconstructed dataset, reproduce the common-date experiments:

```powershell
python scripts/run_opportunity_qualification.py
python scripts/run_opportunity_entry.py
```

These runners check against the existing frozen `data/results/control_v2` ledger; it must first be generated with the original control settings. Run `python scripts/run_baseline_backtest.py --results-dir data/results/control_v2 --label "UNCONDITIONAL CONTROL V2"` before running the experiments on a regenerated dataset. The archived comparisons use separately named output directories. Exact December 2026 results depend on the recorded input hashes; Yahoo Finance can revise history, so fresh downloads are not guaranteed to match.

## Limitations

Current constituents projected backward are not point-in-time membership; selection and survivorship biases affect all arms. Adjusted daily Yahoo data, simplified execution and short-borrow assumptions, sparse trade events and post-baseline exploration limit inference. No strategy is claimed deployable. The original research history is preserved in [BASELINE_RESULTS.md](reports/BASELINE_RESULTS.md) and [MATCHED_PLACEBO_RESULTS.md](reports/MATCHED_PLACEBO_RESULTS.md).

MIT licensed.

