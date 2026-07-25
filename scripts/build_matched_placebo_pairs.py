"""Build a pre-specified correlation-matched placebo pair universe."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config import (  # noqa: E402
    BASELINE_CANDIDATE_CAP,
    COINTEGRATION_RESULTS_FILE,
    METADATA_DIR,
    RESEARCH_DATA_DIR,
)
from scripts.build_baseline_pairs import (  # noqa: E402
    add_issuer_information,
    qualify_pairs,
    rank_candidates,
)


MATCHED_TREATED_FILE = (
    RESEARCH_DATA_DIR / "matched_treated_pairs.parquet"
)
MATCHED_PLACEBO_FILE = (
    RESEARCH_DATA_DIR / "matched_placebo_pairs.parquet"
)
MATCH_SUMMARY_FILE = (
    METADATA_DIR / "matched_placebo_summary.csv"
)
MATCH_BALANCE_FILE = (
    METADATA_DIR / "matched_placebo_balance.csv"
)

CORRELATION_SCALE = 0.05
OBSERVATION_SCALE = 52.0
SUB_INDUSTRY_MISMATCH_PENALTY = 0.50
MAX_CORRELATION_GAP = 0.10
MAX_OBSERVATION_GAP = 126
INFEASIBLE_COST = 1_000_000.0


def prepare_candidate_pool() -> pd.DataFrame:
    """Reconstruct the exact cap-20 universe and qualification fields."""

    results = pd.read_parquet(COINTEGRATION_RESULTS_FILE)
    results["selection_date"] = pd.to_datetime(
        results["selection_date"]
    )

    results = add_issuer_information(results)
    results = results.loc[
        ~results["same_issuer"].fillna(False)
    ].copy()

    ranked = rank_candidates(results)
    selected = ranked.loc[
        ranked["sector_candidate_rank"]
        <= BASELINE_CANDIDATE_CAP
    ].copy()
    selected = qualify_pairs(selected)

    selected["pair_id"] = (
        selected["ticker_1"].astype(str)
        + "__"
        + selected["ticker_2"].astype(str)
    )
    selected["same_sub_industry"] = (
        selected["same_sub_industry"]
        .fillna(False)
        .astype(bool)
    )

    return selected


def valid_placebo_pool(selected: pd.DataFrame) -> pd.DataFrame:
    """Return usable candidates that failed the monthly FDR criterion."""

    numeric_columns = [
        "return_correlation",
        "formation_observations",
        "alpha",
        "hedge_ratio",
        "spread_mean",
        "spread_std",
    ]
    finite = np.isfinite(
        selected[numeric_columns]
        .astype(float)
        .to_numpy()
    ).all(axis=1)

    placebo = selected.loc[
        selected["test_status"].eq("success")
        & ~selected["passes_fdr"].fillna(False)
        & selected["passes_hedge_ratio"].fillna(False)
        & selected[
            "passes_spread_variation"
        ].fillna(False)
        & finite
    ].copy()

    return placebo


def build_cost_matrix(
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
]:
    """Construct matching costs and component gaps."""

    treated_correlation = (
        treated["return_correlation"]
        .astype(float)
        .to_numpy()[:, None]
    )
    placebo_correlation = (
        placebo["return_correlation"]
        .astype(float)
        .to_numpy()[None, :]
    )
    correlation_gap = np.abs(
        treated_correlation - placebo_correlation
    )

    treated_observations = (
        treated["formation_observations"]
        .astype(float)
        .to_numpy()[:, None]
    )
    placebo_observations = (
        placebo["formation_observations"]
        .astype(float)
        .to_numpy()[None, :]
    )
    observation_gap = np.abs(
        treated_observations - placebo_observations
    )

    treated_sub_industry = (
        treated["same_sub_industry"]
        .astype(bool)
        .to_numpy()[:, None]
    )
    placebo_sub_industry = (
        placebo["same_sub_industry"]
        .astype(bool)
        .to_numpy()[None, :]
    )
    sub_industry_mismatch = (
        treated_sub_industry
        != placebo_sub_industry
    ).astype(float)

    cost = (
        correlation_gap / CORRELATION_SCALE
        + observation_gap / OBSERVATION_SCALE
        + SUB_INDUSTRY_MISMATCH_PENALTY
        * sub_industry_mismatch
    )

    feasible = (
        (correlation_gap <= MAX_CORRELATION_GAP)
        & (observation_gap <= MAX_OBSERVATION_GAP)
    )
    cost = np.where(
        feasible,
        cost,
        INFEASIBLE_COST,
    )

    # Deterministically break exact numerical ties without affecting
    # economically meaningful distances.
    tie_break = (
        np.arange(cost.shape[0])[:, None]
        * max(cost.shape[1], 1)
        + np.arange(cost.shape[1])[None, :]
    )
    cost = cost + tie_break * 1e-12

    return (
        cost,
        correlation_gap,
        observation_gap,
        sub_industry_mismatch,
    )


def match_group(
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> list[dict]:
    """Minimum-cost one-to-one matching within one date-sector group."""

    if treated.empty or placebo.empty:
        return []

    treated = treated.sort_values(
        [
            "baseline_fdr_pvalue",
            "pair_id",
        ],
        na_position="last",
    ).reset_index(drop=False)
    placebo = placebo.sort_values(
        [
            "return_correlation",
            "formation_observations",
            "pair_id",
        ],
        ascending=[False, False, True],
    ).reset_index(drop=False)

    (
        cost,
        correlation_gap,
        observation_gap,
        sub_industry_mismatch,
    ) = build_cost_matrix(treated, placebo)

    treated_positions, placebo_positions = (
        linear_sum_assignment(cost)
    )

    matches: list[dict] = []

    for treated_position, placebo_position in zip(
        treated_positions,
        placebo_positions,
    ):
        assigned_cost = float(
            cost[treated_position, placebo_position]
        )

        if assigned_cost >= INFEASIBLE_COST:
            continue

        treated_row = treated.iloc[treated_position]
        placebo_row = placebo.iloc[placebo_position]

        matches.append(
            {
                "treated_index": int(
                    treated_row["index"]
                ),
                "placebo_index": int(
                    placebo_row["index"]
                ),
                "match_cost": assigned_cost,
                "correlation_gap": float(
                    correlation_gap[
                        treated_position,
                        placebo_position,
                    ]
                ),
                "observation_gap": int(
                    observation_gap[
                        treated_position,
                        placebo_position,
                    ]
                ),
                "sub_industry_mismatch": bool(
                    sub_industry_mismatch[
                        treated_position,
                        placebo_position,
                    ]
                ),
            }
        )

    return matches


def match_all_groups(
    selected: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Match every qualified snapshot to a failed-FDR control."""

    treated = selected.loc[
        selected["baseline_qualified"]
    ].copy()
    placebo_pool = valid_placebo_pool(selected)

    all_matches: list[dict] = []

    group_columns = ["selection_date", "sector"]

    for group_key, treated_group in treated.groupby(
        group_columns,
        sort=True,
    ):
        selection_date, sector = group_key
        placebo_group = placebo_pool.loc[
            placebo_pool["selection_date"].eq(
                selection_date
            )
            & placebo_pool["sector"].eq(sector)
        ]

        all_matches.extend(
            match_group(
                treated_group,
                placebo_group,
            )
        )

    if not all_matches:
        raise RuntimeError(
            "No acceptable placebo matches were found"
        )

    matches = pd.DataFrame(all_matches)
    matches["match_id"] = [
        f"match_{number:04d}"
        for number in range(1, len(matches) + 1)
    ]

    treated_matched = (
        treated.loc[matches["treated_index"]]
        .copy()
        .reset_index(drop=True)
    )
    placebo_matched = (
        placebo_pool.loc[matches["placebo_index"]]
        .copy()
        .reset_index(drop=True)
    )

    match_columns = [
        "match_id",
        "match_cost",
        "correlation_gap",
        "observation_gap",
        "sub_industry_mismatch",
    ]

    for column in match_columns:
        treated_matched[column] = (
            matches[column].to_numpy()
        )
        placebo_matched[column] = (
            matches[column].to_numpy()
        )

    treated_matched["matched_pair_id"] = (
        placebo_matched["pair_id"].to_numpy()
    )
    placebo_matched["matched_pair_id"] = (
        treated_matched["pair_id"].to_numpy()
    )
    treated_matched["experiment_group"] = "treated"
    placebo_matched["experiment_group"] = "placebo"

    sort_columns = [
        "selection_date",
        "sector",
        "match_id",
    ]
    treated_matched.sort_values(
        sort_columns,
        inplace=True,
    )
    placebo_matched.sort_values(
        sort_columns,
        inplace=True,
    )
    treated_matched.reset_index(
        drop=True,
        inplace=True,
    )
    placebo_matched.reset_index(
        drop=True,
        inplace=True,
    )

    return treated_matched, placebo_matched


def build_balance_table(
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> pd.DataFrame:
    """Summarize pre-outcome balance between matched groups."""

    records = []

    for variable in [
        "return_correlation",
        "formation_observations",
    ]:
        treated_values = treated[variable].astype(float)
        placebo_values = placebo[variable].astype(float)
        pooled_variance = (
            treated_values.var(ddof=1)
            + placebo_values.var(ddof=1)
        ) / 2
        pooled_standard_deviation = np.sqrt(
            pooled_variance
        )
        standardized_difference = (
            (
                treated_values.mean()
                - placebo_values.mean()
            )
            / pooled_standard_deviation
            if pooled_standard_deviation > 0
            else np.nan
        )

        records.append(
            {
                "variable": variable,
                "treated_mean": treated_values.mean(),
                "placebo_mean": placebo_values.mean(),
                "mean_difference": (
                    treated_values.mean()
                    - placebo_values.mean()
                ),
                "standardized_mean_difference": (
                    standardized_difference
                ),
            }
        )

    records.append(
        {
            "variable": "same_sub_industry_rate",
            "treated_mean": (
                treated["same_sub_industry"].mean()
            ),
            "placebo_mean": (
                placebo["same_sub_industry"].mean()
            ),
            "mean_difference": (
                treated["same_sub_industry"].mean()
                - placebo[
                    "same_sub_industry"
                ].mean()
            ),
            "standardized_mean_difference": np.nan,
        }
    )

    return pd.DataFrame(records)


def build_summary(
    selected: pd.DataFrame,
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> pd.DataFrame:
    """Build a compact matching summary."""

    total_treated = int(
        selected["baseline_qualified"].sum()
    )
    placebo_pool_size = len(
        valid_placebo_pool(selected)
    )

    metrics = {
        "candidate_cap": BASELINE_CANDIDATE_CAP,
        "total_treated_snapshots": total_treated,
        "usable_placebo_pool": placebo_pool_size,
        "matched_snapshots_per_group": len(treated),
        "unmatched_treated_snapshots": (
            total_treated - len(treated)
        ),
        "matching_rate": (
            len(treated) / total_treated
            if total_treated
            else np.nan
        ),
        "median_correlation_gap": (
            treated["correlation_gap"].median()
        ),
        "p95_correlation_gap": (
            treated["correlation_gap"].quantile(0.95)
        ),
        "maximum_correlation_gap": (
            treated["correlation_gap"].max()
        ),
        "median_observation_gap": (
            treated["observation_gap"].median()
        ),
        "p95_observation_gap": (
            treated["observation_gap"].quantile(0.95)
        ),
        "sub_industry_match_rate": (
            1
            - treated[
                "sub_industry_mismatch"
            ].mean()
        ),
        "selection_dates": (
            treated["selection_date"].nunique()
        ),
        "sectors": treated["sector"].nunique(),
    }

    return pd.DataFrame(
        {
            "metric": metrics.keys(),
            "value": metrics.values(),
        }
    )


def validate_matched_samples(
    treated: pd.DataFrame,
    placebo: pd.DataFrame,
) -> None:
    """Enforce one-to-one matching invariants before saving."""

    if len(treated) != len(placebo):
        raise RuntimeError(
            "Treated and placebo sample sizes differ"
        )

    if treated["match_id"].duplicated().any():
        raise RuntimeError(
            "Duplicate treated match IDs found"
        )

    if placebo["match_id"].duplicated().any():
        raise RuntimeError(
            "Duplicate placebo match IDs found"
        )

    treated_support = treated[
        ["match_id", "selection_date", "sector"]
    ].sort_values("match_id").reset_index(drop=True)
    placebo_support = placebo[
        ["match_id", "selection_date", "sector"]
    ].sort_values("match_id").reset_index(drop=True)

    if not treated_support.equals(placebo_support):
        raise RuntimeError(
            "Matched samples do not share date-sector support"
        )

    if placebo["passes_fdr"].fillna(False).any():
        raise RuntimeError(
            "An FDR-qualified pair entered the placebo sample"
        )

    if not treated[
        "baseline_qualified"
    ].fillna(False).all():
        raise RuntimeError(
            "An unqualified pair entered the treated sample"
        )

    if (
        treated["correlation_gap"]
        > MAX_CORRELATION_GAP
    ).any():
        raise RuntimeError(
            "Correlation caliper violation found"
        )

    if (
        treated["observation_gap"]
        > MAX_OBSERVATION_GAP
    ).any():
        raise RuntimeError(
            "Observation caliper violation found"
        )


def main() -> None:
    print("=" * 70)
    print("BUILD MATCHED-PLACEBO PAIR UNIVERSE")
    print("=" * 70)
    print(
        f"Candidate cap          : "
        f"{BASELINE_CANDIDATE_CAP}"
    )
    print(
        f"Correlation caliper    : "
        f"{MAX_CORRELATION_GAP:.2f}"
    )
    print(
        f"Observation caliper    : "
        f"{MAX_OBSERVATION_GAP}"
    )
    print()

    selected = prepare_candidate_pool()
    treated, placebo = match_all_groups(selected)
    validate_matched_samples(treated, placebo)

    summary = build_summary(
        selected,
        treated,
        placebo,
    )
    balance = build_balance_table(
        treated,
        placebo,
    )

    treated.to_parquet(
        MATCHED_TREATED_FILE,
        engine="pyarrow",
        index=False,
    )
    placebo.to_parquet(
        MATCHED_PLACEBO_FILE,
        engine="pyarrow",
        index=False,
    )
    summary.to_csv(
        MATCH_SUMMARY_FILE,
        index=False,
    )
    balance.to_csv(
        MATCH_BALANCE_FILE,
        index=False,
    )

    summary_map = summary.set_index(
        "metric"
    )["value"]

    print("=" * 70)
    print("MATCHING SUMMARY")
    print("=" * 70)
    print(
        f"Treated snapshots      : "
        f"{int(summary_map['total_treated_snapshots']):,}"
    )
    print(
        f"Usable placebo pool    : "
        f"{int(summary_map['usable_placebo_pool']):,}"
    )
    print(
        f"Matched per group      : "
        f"{int(summary_map['matched_snapshots_per_group']):,}"
    )
    print(
        f"Unmatched treated      : "
        f"{int(summary_map['unmatched_treated_snapshots']):,}"
    )
    print(
        f"Matching rate          : "
        f"{summary_map['matching_rate']:.1%}"
    )
    print(
        f"Median correlation gap : "
        f"{summary_map['median_correlation_gap']:.4f}"
    )
    print(
        f"95% correlation gap    : "
        f"{summary_map['p95_correlation_gap']:.4f}"
    )
    print(
        f"Median observation gap : "
        f"{summary_map['median_observation_gap']:.0f}"
    )
    print(
        f"Sub-industry match rate: "
        f"{summary_map['sub_industry_match_rate']:.1%}"
    )
    print()
    print("Balance:")
    print(balance.to_string(index=False))
    print()
    print(f"Matched treated : {MATCHED_TREATED_FILE}")
    print(f"Matched placebo : {MATCHED_PLACEBO_FILE}")
    print(f"Summary         : {MATCH_SUMMARY_FILE}")
    print(f"Balance         : {MATCH_BALANCE_FILE}")


if __name__ == "__main__":
    main()
