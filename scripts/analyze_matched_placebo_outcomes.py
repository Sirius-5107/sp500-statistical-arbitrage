"""Analyze matched treated/placebo outcomes at the pair-month grain.

This is the pre-specified inference layer for the matched-placebo
experiment. Portfolio totals remain useful economic summaries, but the
unit used here is the original matched pair-month snapshot.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config import RESEARCH_DATA_DIR  # noqa: E402


RESULTS_DIR = PROJECT_ROOT / "data" / "results"
EXPERIMENT_DIR = RESULTS_DIR / "matched_placebo_experiment"
TREATED_PAIRS_FILE = RESEARCH_DATA_DIR / "matched_treated_pairs.parquet"
PLACEBO_PAIRS_FILE = RESEARCH_DATA_DIR / "matched_placebo_pairs.parquet"
TREATED_TRADES_FILE = EXPERIMENT_DIR / "treated" / "trades.csv"
PLACEBO_TRADES_FILE = EXPERIMENT_DIR / "placebo" / "trades.csv"

SNAPSHOT_OUTCOMES_FILE = EXPERIMENT_DIR / "paired_snapshot_outcomes.csv"
PAIRED_SUMMARY_FILE = EXPERIMENT_DIR / "paired_outcome_summary.csv"
BOOTSTRAP_FILE = EXPERIMENT_DIR / "paired_bootstrap.csv"
PERIOD_FILE = EXPERIMENT_DIR / "paired_outcomes_by_period.csv"
VALIDATION_FILE = EXPERIMENT_DIR / "paired_analysis_validation.json"

BOOTSTRAP_REPLICATIONS = 10_000
BOOTSTRAP_SEED = 5107

PAIR_KEYS = ["match_id", "selection_date", "sector"]
TRADE_KEYS = ["selection_date", "pair_id"]


def require_files() -> None:
    """Fail early with an actionable message."""

    required = [
        TREATED_PAIRS_FILE,
        PLACEBO_PAIRS_FILE,
        TREATED_TRADES_FILE,
        PLACEBO_TRADES_FILE,
    ]
    missing = [path for path in required if not path.exists()]
    if missing:
        formatted = "\n".join(str(path) for path in missing)
        raise FileNotFoundError(
            "Required matched-experiment files are missing:\n"
            f"{formatted}\n"
            "Run build_matched_placebo_pairs.py and "
            "run_matched_placebo_backtests.py first."
        )


def load_support(path: Path, group: str) -> pd.DataFrame:
    """Load one row per matched pair-month snapshot."""

    support = pd.read_parquet(
        path,
        columns=[
            "match_id",
            "selection_date",
            "sector",
            "pair_id",
        ],
    )
    support["selection_date"] = pd.to_datetime(
        support["selection_date"]
    )
    support["experiment_group"] = group

    if support["match_id"].duplicated().any():
        raise ValueError(
            f"Duplicate match_id values in {path}"
        )
    if support.duplicated(TRADE_KEYS).any():
        raise ValueError(
            f"Duplicate pair-month snapshots in {path}"
        )

    return support


def aggregate_trades(path: Path) -> pd.DataFrame:
    """Aggregate completed trades to their originating pair-month."""

    trades = pd.read_csv(
        path,
        parse_dates=[
            "selection_date",
            "signal_date",
            "entry_date",
            "exit_signal_date",
            "exit_date",
        ],
    )

    if trades.empty:
        return pd.DataFrame(
            columns=TRADE_KEYS
        )

    trades["is_mean_reversion"] = (
        trades["exit_reason"].eq("mean_reversion")
    )
    trades["is_stop_loss"] = (
        trades["exit_reason"].eq("stop_loss")
    )
    trades["is_maximum_holding"] = (
        trades["exit_reason"].eq(
            "maximum_holding_period"
        )
    )
    trades["is_qualification_expiry"] = (
        trades["exit_reason"].eq(
            "qualification_expiry"
        )
    )
    trades["is_win"] = trades["net_pnl"].gt(0)

    aggregated = (
        trades.groupby(
            TRADE_KEYS,
            as_index=False,
            sort=True,
        )
        .agg(
            trade_count=("pair_id", "size"),
            gross_pnl=("gross_pnl", "sum"),
            execution_cost=("execution_cost", "sum"),
            borrow_cost=("borrow_cost", "sum"),
            net_pnl=("net_pnl", "sum"),
            entry_gross=("entry_gross", "sum"),
            holding_sessions=("holding_sessions", "sum"),
            mean_reversion_count=(
                "is_mean_reversion",
                "sum",
            ),
            stop_loss_count=("is_stop_loss", "sum"),
            maximum_holding_count=(
                "is_maximum_holding",
                "sum",
            ),
            qualification_expiry_count=(
                "is_qualification_expiry",
                "sum",
            ),
            winning_trade_count=("is_win", "sum"),
        )
    )

    return aggregated


def attach_outcomes(
    support: pd.DataFrame,
    trades: pd.DataFrame,
) -> pd.DataFrame:
    """Attach trades while preserving every matched snapshot."""

    before = len(support)
    outcomes = support.merge(
        trades,
        on=TRADE_KEYS,
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    if len(outcomes) != before:
        raise RuntimeError(
            "Attaching trades changed snapshot count"
        )

    matched_trade_keys = set(
        map(
            tuple,
            outcomes.loc[
                outcomes["_merge"].eq("both"),
                TRADE_KEYS,
            ].itertuples(index=False, name=None),
        )
    )
    source_trade_keys = set(
        map(
            tuple,
            trades[TRADE_KEYS].itertuples(
                index=False,
                name=None,
            ),
        )
    )
    orphaned = source_trade_keys - matched_trade_keys
    if orphaned:
        preview = sorted(orphaned)[:5]
        raise RuntimeError(
            "Trades could not be mapped to matched snapshots: "
            f"{preview}"
        )

    numeric_columns = [
        "trade_count",
        "gross_pnl",
        "execution_cost",
        "borrow_cost",
        "net_pnl",
        "entry_gross",
        "holding_sessions",
        "mean_reversion_count",
        "stop_loss_count",
        "maximum_holding_count",
        "qualification_expiry_count",
        "winning_trade_count",
    ]
    outcomes[numeric_columns] = outcomes[
        numeric_columns
    ].fillna(0.0)

    outcomes["entry_occurred"] = (
        outcomes["trade_count"].gt(0).astype(int)
    )
    outcomes["mean_reversion_occurred"] = (
        outcomes["mean_reversion_count"]
        .gt(0)
        .astype(int)
    )
    outcomes["stop_loss_occurred"] = (
        outcomes["stop_loss_count"]
        .gt(0)
        .astype(int)
    )
    outcomes["winning_snapshot"] = (
        outcomes["net_pnl"].gt(0).astype(int)
    )
    outcomes["net_return_on_entry_gross"] = np.where(
        outcomes["entry_gross"].gt(0),
        outcomes["net_pnl"]
        / outcomes["entry_gross"],
        np.nan,
    )

    return outcomes.drop(columns="_merge")


def build_paired_table(
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> pd.DataFrame:
    """Create one row per matched treated-control pair."""

    identity_columns = [
        "match_id",
        "selection_date",
        "sector",
    ]
    outcome_columns = [
        "pair_id",
        "entry_occurred",
        "trade_count",
        "gross_pnl",
        "execution_cost",
        "borrow_cost",
        "net_pnl",
        "entry_gross",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    ]

    treated_wide = treated[
        identity_columns + outcome_columns
    ].rename(
        columns={
            column: f"treated_{column}"
            for column in outcome_columns
        }
    )
    placebo_wide = placebo[
        identity_columns + outcome_columns
    ].rename(
        columns={
            column: f"placebo_{column}"
            for column in outcome_columns
        }
    )

    paired = treated_wide.merge(
        placebo_wide,
        on=identity_columns,
        how="inner",
        validate="one_to_one",
    )

    if len(paired) != len(treated):
        raise RuntimeError(
            "Treated/placebo pairing lost matched snapshots"
        )

    difference_metrics = [
        "entry_occurred",
        "trade_count",
        "gross_pnl",
        "execution_cost",
        "borrow_cost",
        "net_pnl",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    ]
    for metric in difference_metrics:
        paired[f"difference_{metric}"] = (
            paired[f"treated_{metric}"]
            - paired[f"placebo_{metric}"]
        )

    paired["period"] = pd.cut(
        paired["selection_date"].dt.year,
        bins=[2000, 2007, 2012, 2019, 2026],
        labels=[
            "2001-2007",
            "2008-2012",
            "2013-2019",
            "2020-2026",
        ],
        include_lowest=True,
    ).astype("string")

    return paired


def paired_binary_test(
    paired: pd.DataFrame,
    metric: str,
) -> dict:
    """Return the exact paired sign/McNemar test components."""

    treated = paired[f"treated_{metric}"].astype(int)
    placebo = paired[f"placebo_{metric}"].astype(int)
    treated_only = int(((treated == 1) & (placebo == 0)).sum())
    placebo_only = int(((treated == 0) & (placebo == 1)).sum())
    discordant = treated_only + placebo_only
    pvalue = (
        float(
            binomtest(
                treated_only,
                discordant,
                p=0.5,
                alternative="two-sided",
            ).pvalue
        )
        if discordant
        else 1.0
    )

    return {
        "treated_only": treated_only,
        "placebo_only": placebo_only,
        "discordant_pairs": discordant,
        "exact_pvalue": pvalue,
    }


def build_summary(paired: pd.DataFrame) -> pd.DataFrame:
    """Summarize paired levels and treated-minus-placebo differences."""

    metrics = [
        "entry_occurred",
        "trade_count",
        "gross_pnl",
        "execution_cost",
        "borrow_cost",
        "net_pnl",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    ]
    binary = {
        "entry_occurred",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    }
    records = []

    for metric in metrics:
        record = {
            "metric": metric,
            "matched_snapshots": len(paired),
            "treated_mean": paired[
                f"treated_{metric}"
            ].mean(),
            "placebo_mean": paired[
                f"placebo_{metric}"
            ].mean(),
            "treated_minus_placebo": paired[
                f"difference_{metric}"
            ].mean(),
        }
        if metric in binary:
            record.update(
                paired_binary_test(paired, metric)
            )
        records.append(record)

    return pd.DataFrame(records)


def paired_bootstrap(paired: pd.DataFrame) -> pd.DataFrame:
    """Bootstrap matched snapshots with a fixed, published seed."""

    metrics = [
        "entry_occurred",
        "trade_count",
        "gross_pnl",
        "execution_cost",
        "borrow_cost",
        "net_pnl",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    ]
    differences = paired[
        [f"difference_{metric}" for metric in metrics]
    ].to_numpy(dtype=float)
    n = len(paired)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    bootstrap_means = np.empty(
        (BOOTSTRAP_REPLICATIONS, len(metrics)),
        dtype=float,
    )

    for start in range(
        0,
        BOOTSTRAP_REPLICATIONS,
        1_000,
    ):
        stop = min(
            start + 1_000,
            BOOTSTRAP_REPLICATIONS,
        )
        indices = rng.integers(
            0,
            n,
            size=(stop - start, n),
        )
        bootstrap_means[start:stop] = (
            differences[indices].mean(axis=1)
        )

    records = []
    for column, metric in enumerate(metrics):
        distribution = bootstrap_means[:, column]
        estimate = differences[:, column].mean()
        records.append(
            {
                "metric": metric,
                "matched_snapshots": n,
                "treated_minus_placebo": estimate,
                "ci_lower_95": np.quantile(
                    distribution,
                    0.025,
                ),
                "ci_upper_95": np.quantile(
                    distribution,
                    0.975,
                ),
                "bootstrap_replications": (
                    BOOTSTRAP_REPLICATIONS
                ),
                "bootstrap_seed": BOOTSTRAP_SEED,
            }
        )

    return pd.DataFrame(records)


def build_period_summary(
    paired: pd.DataFrame,
) -> pd.DataFrame:
    """Build descriptive, non-inferential period comparisons."""

    metrics = [
        "entry_occurred",
        "gross_pnl",
        "net_pnl",
        "mean_reversion_occurred",
        "stop_loss_occurred",
        "winning_snapshot",
    ]
    records = []

    for period, group in paired.groupby(
        "period",
        sort=False,
        observed=True,
    ):
        for metric in metrics:
            records.append(
                {
                    "period": period,
                    "metric": metric,
                    "matched_snapshots": len(group),
                    "treated_mean": group[
                        f"treated_{metric}"
                    ].mean(),
                    "placebo_mean": group[
                        f"placebo_{metric}"
                    ].mean(),
                    "treated_minus_placebo": group[
                        f"difference_{metric}"
                    ].mean(),
                }
            )

    return pd.DataFrame(records)


def main() -> None:
    require_files()

    print("=" * 70)
    print("PAIRED MATCHED-PLACEBO OUTCOME ANALYSIS")
    print("=" * 70)
    print(
        f"Bootstrap replications : "
        f"{BOOTSTRAP_REPLICATIONS:,}"
    )
    print(f"Bootstrap seed         : {BOOTSTRAP_SEED}")
    print()

    treated_support = load_support(
        TREATED_PAIRS_FILE,
        "treated",
    )
    placebo_support = load_support(
        PLACEBO_PAIRS_FILE,
        "placebo",
    )
    treated = attach_outcomes(
        treated_support,
        aggregate_trades(TREATED_TRADES_FILE),
    )
    placebo = attach_outcomes(
        placebo_support,
        aggregate_trades(PLACEBO_TRADES_FILE),
    )
    paired = build_paired_table(treated, placebo)
    summary = build_summary(paired)
    bootstrap = paired_bootstrap(paired)
    periods = build_period_summary(paired)

    EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)
    paired.to_csv(SNAPSHOT_OUTCOMES_FILE, index=False)
    summary.to_csv(PAIRED_SUMMARY_FILE, index=False)
    bootstrap.to_csv(BOOTSTRAP_FILE, index=False)
    periods.to_csv(PERIOD_FILE, index=False)

    validation = {
        "matched_snapshots": int(len(paired)),
        "unique_match_ids": int(
            paired["match_id"].nunique()
        ),
        "treated_trades": int(
            paired["treated_trade_count"].sum()
        ),
        "placebo_trades": int(
            paired["placebo_trade_count"].sum()
        ),
        "treated_entries": int(
            paired["treated_entry_occurred"].sum()
        ),
        "placebo_entries": int(
            paired["placebo_entry_occurred"].sum()
        ),
        "bootstrap_replications": (
            BOOTSTRAP_REPLICATIONS
        ),
        "bootstrap_seed": BOOTSTRAP_SEED,
        "all_matched_snapshots_preserved": bool(
            len(paired)
            == len(treated_support)
            == len(placebo_support)
        ),
    }
    with VALIDATION_FILE.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(validation, file, indent=2)

    headline = summary.loc[
        summary["metric"].isin(
            [
                "entry_occurred",
                "gross_pnl",
                "net_pnl",
                "mean_reversion_occurred",
                "stop_loss_occurred",
                "winning_snapshot",
            ]
        )
    ]
    print(headline.to_string(index=False))
    print()
    print("Paired bootstrap:")
    print(
        bootstrap.loc[
            bootstrap["metric"].isin(
                [
                    "entry_occurred",
                    "gross_pnl",
                    "net_pnl",
                    "mean_reversion_occurred",
                    "stop_loss_occurred",
                    "winning_snapshot",
                ]
            )
        ].to_string(index=False)
    )
    print()
    print(f"Snapshot outcomes : {SNAPSHOT_OUTCOMES_FILE}")
    print(f"Paired summary    : {PAIRED_SUMMARY_FILE}")
    print(f"Bootstrap         : {BOOTSTRAP_FILE}")
    print(f"Period summary    : {PERIOD_FILE}")
    print(f"Validation        : {VALIDATION_FILE}")
    print()
    print(
        "Interpretation note: these are realized portfolio "
        "outcomes at matched-snapshot grain. Portfolio capacity "
        "and security-overlap constraints remain part of the "
        "experiment."
    )


if __name__ == "__main__":
    main()
