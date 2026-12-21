"""K1: correlation ranking with and without cointegration-dependent inputs."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import (DATA_DIR, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE,
                    CLOSE_PANEL_FILE, OPEN_PANEL_FILE, ELIGIBILITY_PANEL_FILE,
                    CONSTITUENTS_FILE, FORMATION_WINDOW, MINIMUM_PAIR_OBSERVATIONS,
                    MINIMUM_HEDGE_RATIO, MAXIMUM_HEDGE_RATIO, MINIMUM_SPREAD_STANDARD_DEVIATION)
from scripts.build_baseline_pairs import add_issuer_information, rank_candidates
from scripts.run_opportunity_ranking import score_pool
from scripts.test_cointegration import estimate_ols_spread
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_qualification import START

ROOT = DATA_DIR / "results/opportunity_generation/correlation_v1"
KEYS = ["selection_date", "ticker_1", "ticker_2"]


def correlation_order(rows):
    return rows.sort_values(["selection_date", "return_correlation", "ticker_1", "ticker_2"],
                            ascending=[True, False, True, True])


def fit_pure(row, close):
    i = close.index.get_loc(row.selection_date)
    a, b = row.ticker_1, row.ticker_2
    prices = close.iloc[i-FORMATION_WINDOW:i+1][[a,b]].dropna()
    prices = prices.loc[(prices > 0).all(axis=1)]
    if len(prices) < MINIMUM_PAIR_OBSERVATIONS or i < FORMATION_WINDOW:
        return None
    alpha, beta, spread = estimate_ols_spread(np.log(prices[a].to_numpy()),
                                             np.log(prices[b].to_numpy()))
    sd = spread.std(ddof=1)
    if not (MINIMUM_HEDGE_RATIO <= beta <= MAXIMUM_HEDGE_RATIO
            and sd >= MINIMUM_SPREAD_STANDARD_DEVIATION and np.isfinite([alpha,beta,sd]).all()):
        return None
    return {**row.to_dict(), "pair_id": f"{a}__{b}", "dependent_ticker": a,
            "independent_ticker": b, "alpha": alpha, "hedge_ratio": beta,
            "spread_mean": spread.mean(), "spread_std": sd,
            "baseline_fdr_pvalue": 1-row.return_correlation}


def select_pure(rows, close, k=3):
    # Whitelist: no cointegration p-values, fitted spread parameters or half-lives.
    cols = KEYS + ["sector", "return_correlation", "formation_observations", "same_issuer"]
    result = []
    for _, group in correlation_order(rows[cols]).groupby("selection_date", sort=False):
        count = 0
        for _, row in group.iterrows():
            fit = fit_pure(row, close)
            if fit is not None:
                result.append(fit)
                count += 1
                if count == k:
                    break
    return pd.DataFrame(result)


def ledger_metrics(folder):
    trades = pd.read_csv(folder/"trades.csv")
    orders = pd.read_csv(folder/"orders.csv")
    equity = pd.read_csv(folder/"equity_curve.csv")
    positions = pd.read_csv(folder/"daily_positions.csv")
    terminal = json.loads((folder/"terminal_positions.json").read_text())
    assert (trades.entry_date > trades.signal_date).all()
    assert (trades.exit_date > trades.exit_signal_date).all()
    assert trades.entry_z_score.abs().between(2,4,inclusive="left").all()
    assert equity.active_pairs.max() <= 5
    assert not pd.concat([positions[["date","ticker_a"]].rename(columns={"ticker_a":"ticker"}),
                          positions[["date","ticker_b"]].rename(columns={"ticker_b":"ticker"})]).duplicated().any()
    assert abs(orders.cost.sum()-equity.cumulative_execution_cost.iloc[-1]) < 1e-10
    gross_open = entry_cost = 0.
    for pos in terminal:
        legs = orders.loc[(orders.pair_id==pos["pair_id"]) & (orders.reason=="entry")]
        legs = legs.loc[legs.date==legs.date.max()]
        assert len(legs)==2
        for leg in ("a","b"):
            order = legs.loc[legs.ticker==pos[f"ticker_{leg}"]].iloc[0]
            gross_open += pos[f"shares_{leg}"]*(pos[f"mark_{leg}"]-order.price)
        entry_cost += legs.cost.sum()
    net_open = gross_open-entry_cost-(equity.cumulative_borrow_cost.iloc[-1]-trades.borrow_cost.sum())
    assert abs(equity.net_equity.iloc[-1]-1-trades.net_pnl.sum()-net_open)<1e-10
    assert len(orders.loc[orders.reason=="entry"])==2*(len(trades)+len(terminal))
    return dict(entry_events=len(trades)+len(terminal), gross_pnl_marked=trades.gross_pnl.sum()+gross_open,
                top5_completed_net_contribution=trades.net_pnl.nlargest(5).sum(), net_pnl_open=net_open)


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    raw = add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE))
    ranked = rank_candidates(raw.loc[~raw.same_issuer])
    tested = ranked.loc[ranked.sector_candidate_rank<=20].copy()
    s,pool = score_pool(tested)
    close = pd.read_parquet(CLOSE_PANEL_FILE)
    frozen = pd.read_parquet(BASELINE_PAIRS_FILE)
    bridge = correlation_order(pool).groupby("selection_date",sort=False).head(3).copy()
    pure = select_pure(tested,close)
    assert pure.dependent_ticker.eq(pure.ticker_1).all()
    fdr = s[KEYS+["passes_fdr"]]
    rows = []
    # Verified exact reference generated by R1, same inputs/engine.
    r1 = ROOT.parent/"ranking_v1"
    for name in ("orders.csv","trades.csv","daily_positions.csv","equity_curve.csv","performance_metrics.json"):
        assert (r1/"control"/name).read_bytes()==(DATA_DIR/"results/control_v2"/name).read_bytes()
    for arm,pairs in [("control",frozen),("correlation_bridge",bridge),("correlation_pure",pure)]:
        if arm=="control":
            folder=r1/"control"
            m=json.loads((folder/"performance_metrics.json").read_text())
        else:
            folder=ROOT/arm
            folder.mkdir(exist_ok=True)
            assert not pairs.duplicated(KEYS).any()
            assert pairs.groupby("selection_date").size().max()<=3
            pairs.to_parquet(folder/"pairs.parquet",index=False)
            m=run_backtest(folder/"pairs.parquet",folder,arm,evaluation_start=START)
        audit=pairs[KEYS].merge(fdr,on=KEYS,validate="one_to_one")
        assert len(audit)==len(pairs)
        m.update(ledger_metrics(folder))
        m.update(arm=arm,selected_pair_months=len(pairs), selection_months=pairs.selection_date.nunique(),
                 passes_original_fdr=int(audit.passes_fdr.sum()), median_correlation=pairs.return_correlation.median())
        rows.append(m)
        pd.DataFrame(rows).to_csv(ROOT/"comparison.csv",index=False)
        print(arm, m["trade_count"],m["total_return"],flush=True)
    files=[COINTEGRATION_RESULTS_FILE,BASELINE_PAIRS_FILE,CLOSE_PANEL_FILE,OPEN_PANEL_FILE,
           ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,Path(__file__),
           Path(__file__).with_name("run_baseline_backtest.py"),ROOT/"comparison.csv"]
    (ROOT/"manifest.json").write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))


if __name__=="__main__":
    main()
