"""Post-evaluation diagnostics; attribution only, no new trading rule."""
from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.run_regime_evaluation import ROOT,OUTPUT,MODELS


def main():
    gates=pd.read_parquet(ROOT/"models/test_gates.parquet")
    comp=pd.read_csv(OUTPUT/"comparison.csv")
    attribution=[]
    for strategy in comp.strategy.unique():
        t=pd.read_csv(OUTPUT/strategy/"ungated/trades.csv",parse_dates=["signal_date"])
        for model in MODELS:
            allowed=t.signal_date.map(gates[model+"_allow"])
            assert allowed.notna().all()
            for state in (True,False):
                x=t.loc[allowed.eq(state)]
                attribution.append(dict(strategy=strategy,model=model,allowed_at_original_signal=state,
                    completed_trades=len(x),net_pnl_initial_equity=x.net_pnl.sum(),gross_pnl_initial_equity=x.gross_pnl.sum(),
                    net_pnl_per_entry_gross=x.net_pnl.sum()/x.entry_gross.sum() if len(x) else None))
    pd.DataFrame(attribution).to_csv(OUTPUT/"ungated_signal_attribution.csv",index=False)
    # Hold all fills/shares/marks fixed. Actual doubled-cost reruns can differ due to NAV/sizing.
    cost=comp.all_execution_cost+comp.all_borrow_cost
    fixed=pd.DataFrame(dict(strategy=comp.strategy,model=comp.model,gross_pnl_marked=comp.gross_pnl_marked,
        cost_all=cost,actual_net=comp.total_return,fixed_fill_2x_cost_net=comp.gross_pnl_marked-2*cost,
        fixed_fill_break_even_cost_multiple=comp.gross_pnl_marked/cost))
    fixed.to_csv(OUTPUT/"fixed_fill_cost_attribution.csv",index=False)
    years=pd.read_csv(OUTPUT/"yearly.csv")
    periods=[]
    for (s,m),x in years.groupby(["strategy","model"]):
        for label,lo,hi in [("2007",2007,2007),("2008-12",2008,2012),("2013-19",2013,2019),("2020-26",2020,2026)]:
            y=x.loc[x.year.between(lo,hi)]
            periods.append(dict(strategy=s,model=m,period=label,net_return=(1+y.net_return).prod()-1,
                                completed_entries=y.trades_entered.sum()))
    pd.DataFrame(periods).to_csv(OUTPUT/"subperiods.csv",index=False)
    print(fixed.to_string(index=False),flush=True)


if __name__=="__main__":
    main()
