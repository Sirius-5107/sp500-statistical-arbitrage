"""Independently reconcile terminal marks and report R1 concentration."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / "data/results/opportunity_generation/ranking_v1"


def main():
    comparison = pd.read_csv(ROOT / "comparison.csv")
    years = pd.read_csv(ROOT / "yearly.csv")
    rows = []
    for arm in comparison.arm:
        folder = ROOT / arm
        trades = pd.read_csv(folder / "trades.csv")
        orders = pd.read_csv(folder / "orders.csv")
        equity = pd.read_csv(folder / "equity_curve.csv")
        terminal = json.loads((folder / "terminal_positions.json").read_text())
        gross_open = entry_cost = 0.0
        for pos in terminal:
            legs = orders.loc[(orders.pair_id == pos["pair_id"]) & (orders.reason == "entry")]
            legs = legs.loc[legs.date == legs.date.max()]
            assert len(legs) == 2
            for leg in ("a", "b"):
                order = legs.loc[legs.ticker == pos[f"ticker_{leg}"]].iloc[0]
                gross_open += pos[f"shares_{leg}"] * (pos[f"mark_{leg}"] - order.price)
            entry_cost += legs.cost.sum()
        borrow_open = equity.cumulative_borrow_cost.iloc[-1] - trades.borrow_cost.sum()
        net_open = gross_open - entry_cost - borrow_open
        net = equity.net_equity.iloc[-1] - 1
        residual = net - trades.net_pnl.sum() - net_open
        assert abs(residual) < 1e-10
        assert len(orders.loc[orders.reason == "entry"]) == 2 * (len(trades) + len(terminal))
        top5 = trades.net_pnl.nlargest(5).sum()
        rows.append(dict(arm=arm, entry_events=len(trades)+len(terminal),
                         gross_pnl_marked=trades.gross_pnl.sum()+gross_open,
                         net_pnl_open=net_open, reconciliation_residual=residual,
                         top5_completed_net_contribution=top5,
                         net_less_top5_contribution=net-top5,
                         positive_calendar_years=int((years.loc[years.arm == arm].net_return > 0).sum())))
    pd.DataFrame(rows).to_csv(ROOT / "marked_diagnostic.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
