"""Phase 4.2–4.3: causal gates, same-date controls, and paired uncertainty."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.freeze_phase4_strategies import ROOT,STRATEGIES,LEDGERS,sha
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_correlation import ledger_metrics

OUTPUT=ROOT/"evaluation"
MODELS=("volatility","kmeans","hmm")


def verify_inputs():
    frozen=json.loads((ROOT/"frozen_strategies.json").read_text())
    for spec in frozen["strategies"]:
        path,expiry,_=STRATEGIES[spec["strategy"]]
        assert sha(path)==spec["selection_sha256"] and expiry==spec["expiry"]
    for path,digest in json.loads((ROOT/"reference_manifest.json").read_text()).items():
        if Path(path).name=="run_baseline_backtest.py":
            continue # intentionally augmented; exact always-allow verification below
        assert sha(path)==digest,f"Reference mismatch: {path}"
    for path,digest in json.loads((ROOT/"models/manifest.json").read_text())["hashes"].items():
        assert sha(path)==digest,f"Model output mismatch: {path}"
    gate=pd.read_parquet(ROOT/"models/test_gates.parquet")
    assert len(gate)==4911 and gate.index.is_unique and gate.index.is_monotonic_increasing
    assert gate.index[0]==pd.Timestamp(frozen["first_test_signal"]) and gate.index[-1]==pd.Timestamp(frozen["last_test_date"])
    return frozen,gate


def circular_sums(x,length):
    if not length:
        return np.zeros(len(x))
    a=np.concatenate([x,x[:length-1]])
    prefix=np.concatenate([[0.],np.cumsum(a)])
    return prefix[length:]-prefix[:-length]


def paired_bootstrap(base,gated,block,reps=10000,seed=5107):
    """Paired circular blocks, exact sample size, using block sufficient statistics."""
    base=np.asarray(base,float);gated=np.asarray(gated,float)
    n=len(base)
    if n!=len(gated) or not 1<=block<=n or n<2:
        raise ValueError("Invalid bootstrap inputs")
    rng=np.random.default_rng(seed)
    q,r=divmod(n,block)
    starts=rng.integers(0,n,size=(reps,q+(r>0)))
    def stats(x):
        def aggregate(v):
            s=circular_sums(v,block)[starts[:,:q]].sum(axis=1)
            if r:
                s+=circular_sums(v,r)[starts[:,-1]]
            return s
        total=aggregate(x);squares=aggregate(x*x)
        mean=total/n
        sd=np.sqrt(np.maximum(0,(squares-total*total/n)/(n-1)))
        sharpe=np.divide(mean,sd,out=np.full_like(mean,np.nan),where=sd>0)*np.sqrt(252)
        return mean,sharpe
    x,sx=stats(base);y,sy=stats(gated)
    d=y-x;ds=sy-sx
    def quantile(v,p):
        valid=v[np.isfinite(v)]
        return float(np.quantile(valid,p)) if len(valid) else np.nan
    return {"block":block,"reps":reps,"mean_diff_daily":float(np.mean(gated-base)),
            "mean_diff_ci95_lo":quantile(d,.025),"mean_diff_ci95_hi":quantile(d,.975),
            "mean_diff_ci9833_lo":quantile(d,1/120),"mean_diff_ci9833_hi":quantile(d,1-1/120),
            "sharpe_diff_ci95_lo":quantile(ds,.025),"sharpe_diff_ci95_hi":quantile(ds,.975),
            "valid_sharpe_reps":int(np.isfinite(ds).sum())}


def metrics(folder,strategy,model,gate,base_folder=None):
    m=json.loads((folder/"performance_metrics.json").read_text())
    e=pd.read_csv(folder/"equity_curve.csv",parse_dates=["date"])
    t=pd.read_csv(folder/"trades.csv",parse_dates=["signal_date","entry_date","exit_date"])
    o=pd.read_csv(folder/"orders.csv",parse_dates=["date"])
    m.update(ledger_metrics(folder))
    m.update(strategy=strategy,model=model,all_execution_cost=e.cumulative_execution_cost.iloc[-1],
             all_borrow_cost=e.cumulative_borrow_cost.iloc[-1],
             turnover_notional_initial_equity=float((o.shares*o.price).abs().sum()),
             gross_pnl_per_entry_gross=t.gross_pnl.sum()/t.entry_gross.sum(),
             net_pnl_per_entry_gross=t.net_pnl.sum()/t.entry_gross.sum())
    audit=pd.read_csv(folder/"gate_signals.csv",parse_dates=["signal_date"])
    assert not audit.duplicated(["signal_date","pair_id"]).any()
    assert audit.allowed.equals(audit.signal_date.map(gate).astype(bool))
    filled=o.loc[o.reason.eq("entry"),["date","pair_id"]].drop_duplicates()
    dates=e.date.tolist();prev=dict(zip(dates[1:],dates[:-1]))
    filled=filled.assign(signal_date=filled.date.map(prev))
    assert len(filled)==m["entry_events"]
    check=filled.merge(audit[["signal_date","pair_id","allowed"]],on=["signal_date","pair_id"],how="left",validate="one_to_one")
    assert check.allowed.notna().all() and check.allowed.all()
    assert (t.signal_date.map(gate)==True).all()
    m.update(blocked_days=int((~gate).sum()),gate_candidate_signals=len(audit),
             gate_blocked_signals=int((~audit.allowed).sum()),gate_allowed_signals=int(audit.allowed.sum()),
             allowed_unfilled=int(audit.allowed.sum()-m["entry_events"]))
    if base_folder:
        base=pd.read_csv(base_folder/"equity_curve.csv",parse_dates=["date"])
        assert e.date.equals(base.date)
    return m,e,t


def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    frozen,gates=verify_inputs()
    cash=pd.Timestamp(frozen["cash_start"]);first=pd.Timestamp(frozen["first_test_signal"])
    allow=pd.Series(True,index=gates.index)
    block=pd.Series(False,index=gates.index)
    outputs={};rows=[];annual=[];exits=[];sectors=[];pairs=[];intervals=[]
    # Prove full actual always-allow identity for all three reference strategies.
    for strategy,(path,expiry,_) in STRATEGIES.items():
        folder=OUTPUT/strategy/"ungated"
        run_backtest(path,folder,f"{strategy} always allow",evaluation_start=cash,first_signal_date=first,
                     expire_on_qualification_loss=expiry,entry_gate=allow)
        for n in LEDGERS:
            assert (folder/n).read_bytes()==(ROOT/"ungated"/strategy/n).read_bytes(),f"Always-allow mismatch {strategy}/{n}"
        outputs[(strategy,"ungated")]=folder
        print("Exact always-allow identity",strategy,flush=True)
    folder=OUTPUT/"always_block_check"
    path,expiry,_=STRATEGIES["C0"]
    m=run_backtest(path,folder,"C0 always block",evaluation_start=cash,first_signal_date=first,
                   expire_on_qualification_loss=expiry,entry_gate=block)
    eq=pd.read_csv(folder/"equity_curve.csv")
    assert m["trade_count"]==0 and m["positions_open_at_dataset_end"]==0
    assert (eq.net_equity==1).all() and (eq.active_pairs==0).all()
    print("Always-block identity: cash throughout",flush=True)
    for strategy,(path,expiry,_) in STRATEGIES.items():
        for model in ("ungated",*MODELS):
            series=allow if model=="ungated" else gates[model+"_allow"]
            folder=OUTPUT/strategy/model
            if model!="ungated":
                run_backtest(path,folder,f"{strategy} {model}",evaluation_start=cash,first_signal_date=first,
                             expire_on_qualification_loss=expiry,entry_gate=series)
            m,e,t=metrics(folder,strategy,model,series,ROOT/"ungated"/strategy)
            rows.append(m);pd.DataFrame(rows).to_csv(OUTPUT/"comparison.csv",index=False)
            e["daily_return"]=e.net_equity.pct_change().fillna(0)
            for year,x in e.loc[e.date>=first].groupby(e.date.dt.year):
                annual.append(dict(strategy=strategy,model=model,year=year,
                    net_return=(1+x.daily_return).prod()-1,mean_daily_net=x.daily_return.mean(),
                    days_invested=int((x.active_pairs>0).sum()),trades_entered=int(t.entry_date.dt.year.eq(year).sum())))
            for key,data,idx in [("exit_reason",exits,"reason"),("sector",sectors,"sector"),("pair_id",pairs,"pair_id")]:
                for k,x in t.groupby(key):
                    data.append(dict(strategy=strategy,model=model,**{idx:k},trades=len(x),net_pnl=x.net_pnl.sum()))
            if model!="ungated":
                b=pd.read_csv(ROOT/"ungated"/strategy/"equity_curve.csv")
                for length in (20,60):
                    intervals.append(dict(strategy=strategy,model=model,**paired_bootstrap(
                        b.net_equity.pct_change().dropna().to_numpy(),e.net_equity.pct_change().dropna().to_numpy(),length)))
            print(strategy,model,m["trade_count"],m["total_return"],m["sharpe_ratio"],flush=True)
    for n,d in [("yearly",annual),("exits",exits),("sectors",sectors),("pairs",pairs),("paired_bootstrap",intervals)]:
        pd.DataFrame(d).to_csv(OUTPUT/(n+".csv"),index=False)
    files=[Path(__file__),Path(__file__).with_name("run_baseline_backtest.py"),
           ROOT/"frozen_strategies.json",ROOT/"models/test_gates.parquet"]+list(OUTPUT.glob("*.csv"))
    (OUTPUT/"manifest.json").write_text(json.dumps({str(p):sha(p) for p in files},indent=2))


if __name__=="__main__":
    main()
