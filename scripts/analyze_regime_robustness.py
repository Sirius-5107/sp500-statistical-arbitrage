"""Compact final robustness tables from saved cost and placebo outcomes."""
from pathlib import Path
import sys
import hashlib
import json
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.run_regime_robustness import OUT,MODELS,N_PLACEBO
from scripts.freeze_phase4_strategies import STRATEGIES,sha


def main():
    comp=pd.read_csv(OUT/"double_cost_comparison.csv")
    assert len(comp)==12
    yearly=[]
    for row in comp.itertuples():
        e=pd.read_csv(OUT/"double_cost"/row.strategy/row.model/"equity_curve.csv",parse_dates=["date"])
        t=pd.read_csv(OUT/"double_cost"/row.strategy/row.model/"trades.csv",parse_dates=["entry_date"])
        e["ret"]=e.net_equity.pct_change().fillna(0)
        for year,x in e.loc[e.date.dt.year>=2007].groupby(e.date.dt.year):
            yearly.append(dict(strategy=row.strategy,model=row.model,year=year,
                net_return=(1+x.ret).prod()-1,completed_entries=int(t.entry_date.dt.year.eq(year).sum())))
    y=pd.DataFrame(yearly)
    y.to_csv(OUT/"double_cost_yearly.csv",index=False)
    sub=[]
    for (s,m),x in y.groupby(["strategy","model"]):
        for label,lo,hi in [("2007",2007,2007),("2008-12",2008,2012),("2013-19",2013,2019),("2020-26",2020,2026)]:
            z=x.loc[x.year.between(lo,hi)]
            sub.append(dict(strategy=s,model=m,period=label,net_return=(1+z.net_return).prod()-1,
                            completed_entries=int(z.completed_entries.sum())))
    pd.DataFrame(sub).to_csv(OUT/"double_cost_subperiods.csv",index=False)
    p=pd.read_csv(OUT/"placebo_runs.csv")
    assert len(p)==len(MODELS)*N_PLACEBO and not p.duplicated(["model","rep"]).any()
    # Reconstruct every shifted gate and compare its stored hash, so the
    # persisted run identities are verified independently of process order.
    from scripts.run_regime_robustness import shifted_gates
    gates=pd.read_parquet(OUT.parent/"models/test_gates.parquet")
    by_key=p.set_index(["model","rep"])
    for model,rep,values,offsets in shifted_gates(gates):
        row=by_key.loc[(model,rep)]
        assert row.gate_sha256==hashlib.sha256(values.tobytes()).hexdigest()
        assert all(int(row[k])==v for k,v in offsets.items())
    p[["model","rep","mean_daily_net","total_return","sharpe_ratio","maximum_drawdown","trade_count","gate_blocked_signals"]].to_csv(OUT/"placebo_distribution.csv",index=False)
    files=[OUT/name for name in ("double_cost_comparison.csv","double_cost_yearly.csv","double_cost_subperiods.csv",
                                  "placebo_runs.csv","placebo_summary.csv","placebo_distribution.csv")]
    (OUT/"final_diagnostics_manifest.json").write_text(json.dumps({str(f):sha(f) for f in files},indent=2))
    print("Verified all",len(p),"placebo gate hashes and offsets")


if __name__=="__main__":
    main()
