"""Run matched treated and placebo universes through one frozen engine."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config import (  # noqa: E402
    BASELINE_PAIRS_FILE,
    RESEARCH_DATA_DIR,
)
from scripts.run_baseline_backtest import (  # noqa: E402
    RESULTS_DIR,
    run_backtest,
)


MATCHED_TREATED_FILE = (
    RESEARCH_DATA_DIR / "matched_treated_pairs.parquet"
)
MATCHED_PLACEBO_FILE = (
    RESEARCH_DATA_DIR / "matched_placebo_pairs.parquet"
)

EXPERIMENT_RESULTS_DIR = (
    RESULTS_DIR / "matched_placebo_experiment"
)
TREATED_RESULTS_DIR = (
    EXPERIMENT_RESULTS_DIR / "treated"
)
PLACEBO_RESULTS_DIR = (
    EXPERIMENT_RESULTS_DIR / "placebo"
)
COMPARISON_FILE = (
    EXPERIMENT_RESULTS_DIR
    / "portfolio_comparison.csv"
)
VALIDATION_FILE = (
    EXPERIMENT_RESULTS_DIR
    / "experiment_validation.json"
)


def require_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}\n"
            "Run scripts/build_matched_placebo_pairs.py first."
        )


def load_pair_support(path: Path) -> pd.DataFrame:
    """Load the unique date-pair support used for equality checks."""

    pairs = pd.read_parquet(
        path,
        columns=[
            "selection_date",
            "pair_id",
            "sector",
        ],
    )
    pairs["selection_date"] = pd.to_datetime(
        pairs["selection_date"]
    )

    support = (
        pairs[
            ["selection_date", "pair_id", "sector"]
        ]
        .drop_duplicates()
        .sort_values(
            [
                "selection_date",
                "sector",
                "pair_id",
            ]
        )
        .reset_index(drop=True)
    )

    return support


def validate_treated_support() -> dict:
    """Confirm 100% matching preserved the full baseline universe."""

    baseline = load_pair_support(
        BASELINE_PAIRS_FILE
    )
    treated = load_pair_support(
        MATCHED_TREATED_FILE
    )

    support_equal = baseline.equals(treated)

    validation = {
        "baseline_snapshots": int(len(baseline)),
        "matched_treated_snapshots": int(
            len(treated)
        ),
        "full_baseline_support_preserved": bool(
            support_equal
        ),
    }

    if not support_equal:
        merged = baseline.merge(
            treated,
            on=[
                "selection_date",
                "pair_id",
                "sector",
            ],
            how="outer",
            indicator=True,
        )
        counts = (
            merged["_merge"]
            .value_counts()
            .to_dict()
        )
        raise RuntimeError(
            "Matched treated support differs from the "
            f"frozen baseline: {counts}"
        )

    return validation


def load_json(path: Path) -> dict | None:
    if not path.exists():
        return None

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def compare_to_frozen_metrics(
    treated_metrics: dict,
) -> dict:
    """Verify treated rerun against saved frozen metrics when available."""

    frozen_path = (
        RESULTS_DIR / "performance_metrics.json"
    )
    frozen_metrics = load_json(frozen_path)

    if frozen_metrics is None:
        return {
            "frozen_metrics_available": False,
            "treated_matches_frozen_metrics": None,
            "maximum_metric_difference": None,
        }

    numeric_keys = [
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "sortino_ratio",
        "maximum_drawdown",
        "calmar_ratio",
        "trade_count",
        "win_rate",
        "profit_factor",
        "median_holding_sessions",
        "average_gross_exposure",
        "maximum_gross_exposure",
        "average_net_exposure",
        "fraction_days_invested",
        "total_execution_cost",
        "total_borrow_cost",
        "positions_open_at_dataset_end",
    ]

    differences = {}

    for key in numeric_keys:
        frozen_value = frozen_metrics.get(key)
        treated_value = treated_metrics.get(key)

        if (
            frozen_value is None
            and treated_value is None
        ):
            differences[key] = 0.0
            continue

        if (
            frozen_value is None
            or treated_value is None
        ):
            differences[key] = np.inf
            continue

        differences[key] = abs(
            float(frozen_value)
            - float(treated_value)
        )

    maximum_difference = max(
        differences.values(),
        default=0.0,
    )
    exact_within_tolerance = (
        maximum_difference <= 1e-12
    )

    if not exact_within_tolerance:
        failed = {
            key: value
            for key, value in differences.items()
            if value > 1e-12
        }
        raise RuntimeError(
            "Matched treated run did not reproduce "
            f"the frozen baseline metrics: {failed}"
        )

    return {
        "frozen_metrics_available": True,
        "treated_matches_frozen_metrics": True,
        "maximum_metric_difference": float(
            maximum_difference
        ),
    }


def add_trade_diagnostics(
    metrics: dict,
    results_dir: Path,
) -> dict:
    """Add exit rates and gross P&L to portfolio metrics."""

    trades = pd.read_csv(
        results_dir / "trades.csv"
    )

    trade_count = len(trades)
    exit_rate = (
        trades["exit_reason"].value_counts()
        / trade_count
        if trade_count
        else pd.Series(dtype=float)
    )

    enriched = dict(metrics)
    enriched.update(
        {
            "gross_trading_pnl": float(
                trades["gross_pnl"].sum()
            )
            if trade_count
            else 0.0,
            "mean_reversion_exit_rate": float(
                exit_rate.get(
                    "mean_reversion",
                    0.0,
                )
            ),
            "stop_loss_exit_rate": float(
                exit_rate.get(
                    "stop_loss",
                    0.0,
                )
            ),
            "qualification_expiry_rate": float(
                exit_rate.get(
                    "qualification_expiry",
                    0.0,
                )
            ),
            "maximum_holding_exit_rate": float(
                exit_rate.get(
                    "maximum_holding_period",
                    0.0,
                )
            ),
        }
    )

    return enriched


def build_comparison(
    treated: dict,
    placebo: dict,
) -> pd.DataFrame:
    """Build a tidy treated-versus-placebo metric table."""

    metric_order = [
        "gross_trading_pnl",
        "total_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "maximum_drawdown",
        "trade_count",
        "win_rate",
        "profit_factor",
        "median_holding_sessions",
        "mean_reversion_exit_rate",
        "stop_loss_exit_rate",
        "qualification_expiry_rate",
        "maximum_holding_exit_rate",
        "total_execution_cost",
        "total_borrow_cost",
        "fraction_days_invested",
        "average_gross_exposure",
        "maximum_gross_exposure",
    ]

    records = []

    for metric in metric_order:
        treated_value = treated.get(metric)
        placebo_value = placebo.get(metric)

        difference = (
            float(treated_value)
            - float(placebo_value)
            if (
                treated_value is not None
                and placebo_value is not None
            )
            else np.nan
        )

        records.append(
            {
                "metric": metric,
                "treated": treated_value,
                "placebo": placebo_value,
                "treated_minus_placebo": difference,
            }
        )

    return pd.DataFrame(records)


def print_comparison(
    comparison: pd.DataFrame,
) -> None:
    headline_metrics = [
        "gross_trading_pnl",
        "total_return",
        "sharpe_ratio",
        "maximum_drawdown",
        "trade_count",
        "win_rate",
        "profit_factor",
        "mean_reversion_exit_rate",
        "stop_loss_exit_rate",
        "total_execution_cost",
        "total_borrow_cost",
    ]
    headline = comparison.loc[
        comparison["metric"].isin(
            headline_metrics
        )
    ].copy()

    print("=" * 70)
    print("MATCHED PORTFOLIO COMPARISON")
    print("=" * 70)
    print(
        headline.to_string(
            index=False,
            float_format=lambda value: f"{value:.6f}",
        )
    )


def main() -> None:
    require_file(BASELINE_PAIRS_FILE)
    require_file(MATCHED_TREATED_FILE)
    require_file(MATCHED_PLACEBO_FILE)

    print("=" * 70)
    print("MATCHED-PLACEBO PORTFOLIO EXPERIMENT")
    print("=" * 70)
    print(
        "Both samples use the same frozen portfolio engine."
    )
    print()

    validation = validate_treated_support()
    print(
        "Full baseline support preserved: "
        f"{validation['full_baseline_support_preserved']}"
    )
    print()

    treated_metrics = run_backtest(
        pairs_file=MATCHED_TREATED_FILE,
        results_dir=TREATED_RESULTS_DIR,
        experiment_label=(
            "MATCHED TREATED PORTFOLIO BACKTEST"
        ),
    )

    reproduction = compare_to_frozen_metrics(
        treated_metrics
    )
    validation.update(reproduction)

    if reproduction[
        "frozen_metrics_available"
    ]:
        print()
        print(
            "Matched treated reproduces frozen baseline: "
            f"{reproduction['treated_matches_frozen_metrics']}"
        )
        print(
            "Maximum metric difference: "
            f"{reproduction['maximum_metric_difference']:.3e}"
        )
        print()

    placebo_metrics = run_backtest(
        pairs_file=MATCHED_PLACEBO_FILE,
        results_dir=PLACEBO_RESULTS_DIR,
        experiment_label=(
            "MATCHED PLACEBO PORTFOLIO BACKTEST"
        ),
    )

    treated_enriched = add_trade_diagnostics(
        treated_metrics,
        TREATED_RESULTS_DIR,
    )
    placebo_enriched = add_trade_diagnostics(
        placebo_metrics,
        PLACEBO_RESULTS_DIR,
    )
    comparison = build_comparison(
        treated_enriched,
        placebo_enriched,
    )

    EXPERIMENT_RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    comparison.to_csv(
        COMPARISON_FILE,
        index=False,
    )

    with VALIDATION_FILE.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            validation,
            file,
            indent=2,
        )

    print()
    print_comparison(comparison)
    print()
    print(f"Comparison : {COMPARISON_FILE}")
    print(f"Validation : {VALIDATION_FILE}")
    print(
        "Next step: paired event analysis. "
        "Do not interpret portfolio totals alone."
    )


if __name__ == "__main__":
    main()
