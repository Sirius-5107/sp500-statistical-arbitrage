"""B1: three predeclared expiry-off combinations, paired with saved bases."""
from pathlib import Path
import hashlib
import json
import sys
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_correlation import ledger_metrics

PARENT=DATA_DIR/"results/opportunity_generation"
ROOT=PARENT/"combinations_v1"
BASES={"cap30":PARENT/"cap_v1/cap30","formation126":PARENT/"formation_v1/w126",
       "economic":PARENT/"ranking_v1/economic"}
KEYS=["pair_id","signal_date","entry_date"]


def metrics(folder,arm,expiry,pairs):
    m=json.loads((folder/"performance_metrics.json").read_text())
    m.update(ledger_metrics(folder))
    equity=pd.read_csv(folder/"equity_curve.csv")
    m.update(arm=arm,expiry=expiry,selected_pair_months=len(pairs),
             all_execution_cost=equity.cumulative_execution_cost.iloc[-1],
             all_borrow_cost=equity.cumulative_borrow_cost.iloc[-1])
    return m


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    rows=[];subperiods=[];matched=[];files=[OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,Path(__file__),
                                           Path(__file__).with_name("run_baseline_backtest.py")]
    for name in ("orders.csv","trades.csv","daily_positions.csv","equity_curve.csv","performance_metrics.json"):
        assert (PARENT/"ranking_v1/control"/name).read_bytes()==(DATA_DIR/"results/control_v2"/name).read_bytes()
    for arm,base in BASES.items():
        path=base/"pairs.parquet";pairs=pd.read_parquet(path);files.append(path)
        folder=ROOT/arm;folder.mkdir(exist_ok=True)
        base_m=json.loads((base/"performance_metrics.json").read_text())
        run_backtest(path,folder,f"{arm} + expiry off",evaluation_start=pd.Timestamp(base_m["start_date"]),
                     expire_on_qualification_loss=False)
        for p,expiry in [(base,True),(folder,False)]:
            m=metrics(p,arm,expiry,pairs);rows.append(m)
            assert m["start_date"]==base_m["start_date"] and m["end_date"]==base_m["end_date"]
            equity=pd.read_csv(p/"equity_curve.csv",parse_dates=["date"]);equity["ret"]=equity.net_equity.pct_change().fillna(0)
            trades=pd.read_csv(p/"trades.csv",parse_dates=["entry_date"])
            if not expiry:
                assert not trades.exit_reason.eq("qualification_expiry").any()
            for label,lo,hi in [("2001-07",2001,2007),("2008-12",2008,2012),("2013-19",2013,2019),("2020-26",2020,2026)]:
                subperiods.append(dict(arm=arm,expiry=expiry,period=label,
                    net_return=(1+equity.loc[equity.date.dt.year.between(lo,hi),"ret"]).prod()-1,
                    completed_trades=int(trades.entry_date.dt.year.between(lo,hi).sum())))
        a=pd.read_csv(base/"trades.csv");b=pd.read_csv(folder/"trades.csv")
        common=a[KEYS+["net_return","exit_reason"]].merge(b[KEYS+["net_return","exit_reason"]],
                                                         on=KEYS,suffixes=("_on","_off"),validate="one_to_one")
        exp=common.loc[common.exit_reason_on.eq("qualification_expiry")]
        matched.append(dict(arm=arm,matched_completed_entries=len(common),on_only=len(a)-len(common),
                            off_only=len(b)-len(common),base_expiry_exits=int(a.exit_reason.eq("qualification_expiry").sum()),
                            matched_expiry_exits=len(exp),matched_expiry_mean_net_delta=(exp.net_return_off-exp.net_return_on).mean(),
                            matched_expiry_converged=int(exp.exit_reason_off.eq("mean_reversion").sum()),
                            matched_expiry_stop=int(exp.exit_reason_off.eq("stop_loss").sum()),
                            matched_expiry_max_hold=int(exp.exit_reason_off.eq("maximum_holding_period").sum())))
        print(arm,rows[-2]["total_return"],rows[-1]["total_return"],flush=True)
        pd.DataFrame(rows).to_csv(ROOT/"comparison.csv",index=False)
        pd.DataFrame(subperiods).to_csv(ROOT/"subperiods.csv",index=False)
        pd.DataFrame(matched).to_csv(ROOT/"matched_entries.csv",index=False)
    files+=list(ROOT.glob("*.csv"))
    (ROOT/"manifest.json").write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))


if __name__=="__main__":
    main()
