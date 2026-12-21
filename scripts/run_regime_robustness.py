"""Complete predeclared actual doubled-cost runs and year-shifted placebos."""
from __future__ import annotations
import os
for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[var]="1"
from pathlib import Path
import sys,json,hashlib,argparse,functools,time
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.freeze_phase4_strategies import ROOT,STRATEGIES,sha
from scripts.run_regime_evaluation import OUTPUT as BASE,MODELS,verify_inputs,metrics
import scripts.run_baseline_backtest as engine

OUT=ROOT/"robustness"
N_PLACEBO=199
SEED=5107
_WORKER=None


def shifted_gates(gates):
    """Generate all predeclared per-fold nonzero offsets, fixed seed."""
    rng=np.random.default_rng(SEED)
    years=gates.test_year.to_numpy()
    groups={int(y):np.flatnonzero(years==y) for y in np.unique(years)}
    for model in MODELS:
        values=gates[model+"_allow"].to_numpy(dtype=bool)
        for rep in range(1,N_PLACEBO+1):
            shifted=values.copy();offsets={}
            for y,indices in groups.items():
                shift=int(rng.integers(1,len(indices)))
                shifted[indices]=np.roll(values[indices],shift)
                assert shifted[indices].sum()==values[indices].sum()
                offsets[f"year_{y}"]=shift
            yield model,rep,shifted,offsets


def init_worker(frozen,dates):
    global _WORKER
    path,expiry,_=STRATEGIES["C0"]
    # No mutation of input panels by the engine. Each process caches its own copy.
    engine.load_inputs=functools.lru_cache(maxsize=1)(engine.load_inputs)
    engine.load_inputs(path)
    _WORKER=(path,expiry,pd.Timestamp(frozen["cash_start"]),pd.Timestamp(frozen["first_test_signal"]),dates)


def run_placebo(job):
    model,rep,values,offsets=job
    path,expiry,cash,first,dates=_WORKER
    m=engine.run_backtest(path,evaluation_start=cash,first_signal_date=first,expire_on_qualification_loss=expiry,
                          entry_gate=pd.Series(values,index=dates),write_ledgers=False,quiet=True)
    return dict(model=model,rep=rep,gate_sha256=hashlib.sha256(values.tobytes()).hexdigest(),**offsets,**m)


def atomic_csv(rows,path):
    temp=path.with_suffix(".tmp")
    pd.DataFrame(rows).sort_values(["model","rep"] if "rep" in rows[0] else ["strategy","model"]).to_csv(temp,index=False)
    temp.replace(path)


def verify_defaults_and_run_cost(frozen,gates):
    cash=pd.Timestamp(frozen["cash_start"]);first=pd.Timestamp(frozen["first_test_signal"])
    allow=pd.Series(True,index=gates.index);rows=[]
    for strategy,(path,expiry,_) in STRATEGIES.items():
        for model in ("ungated",*MODELS):
            series=allow if model=="ungated" else gates[model+"_allow"]
            base=BASE/strategy/model
            b=json.loads((base/"performance_metrics.json").read_text())
            # Compact mode is exactly the same engine, including all defaults.
            compact=engine.run_backtest(path,evaluation_start=cash,first_signal_date=first,
                                     expire_on_qualification_loss=expiry,entry_gate=series,write_ledgers=False,quiet=True)
            assert {k:compact[k] for k in b}==b,f"Default regression: {strategy}/{model}"
            eq=pd.read_csv(base/"equity_curve.csv")
            assert np.isclose(compact["mean_daily_net"],eq.net_equity.pct_change().dropna().mean(),rtol=0,atol=1e-14)
            # Verify written/compact equivalence with byte-identical baseline
            # on one complete actual reference as well.
            if strategy=="C0" and model=="ungated":
                full=OUT/"default_identity"
                engine.run_backtest(path,full,evaluation_start=cash,first_signal_date=first,
                    expire_on_qualification_loss=expiry,entry_gate=series,quiet=True)
                for n in ("orders.csv","trades.csv","daily_positions.csv","equity_curve.csv","performance_metrics.json"):
                    assert (full/n).read_bytes()==(base/n).read_bytes(),f"Written default mismatch {n}"
            folder=OUT/"double_cost"/strategy/model
            engine.run_backtest(path,folder,f"{strategy} {model} double cost",evaluation_start=cash,
                               first_signal_date=first,expire_on_qualification_loss=expiry,
                               entry_gate=series,cost_multiplier=2,quiet=True)
            m,_,_=metrics(folder,strategy,model,series,ROOT/"ungated"/strategy)
            m.update(cost_multiplier=2,base_cost_return=b["total_return"],base_cost_sharpe=b["sharpe_ratio"],
                     base_cost_trade_count=b["trade_count"])
            rows.append(m);atomic_csv(rows,OUT/"double_cost_comparison.csv")
            print("Cost rerun",strategy,model,"trades",m["trade_count"],"net",round(m["total_return"]*100,3),flush=True)
    return rows


def placebo_summary(rows):
    frame=pd.DataFrame(rows);results=[]
    for m in MODELS:
        sub=frame.loc[frame.model.eq(m)]
        assert len(sub)==N_PLACEBO
        observed=json.loads((BASE/"C0"/m/"performance_metrics.json").read_text())
        eq=pd.read_csv(BASE/"C0"/m/"equity_curve.csv")
        mean=float(eq.net_equity.pct_change().dropna().mean())
        ret=observed["total_return"]
        summary=dict(model=m,reps=len(sub),observed_mean_daily_net=mean,observed_total_return=ret,
                     observed_sharpe=observed["sharpe_ratio"],observed_trades=observed["trade_count"],
                     placebo_mean_daily_net_median=sub.mean_daily_net.median(),
                     placebo_mean_daily_net_p05=sub.mean_daily_net.quantile(.05),
                     placebo_mean_daily_net_p95=sub.mean_daily_net.quantile(.95),
                     placebo_total_return_median=sub.total_return.median(),
                     placebo_total_return_p05=sub.total_return.quantile(.05),
                     placebo_total_return_p95=sub.total_return.quantile(.95),
                     placebo_sharpe_median=sub.sharpe_ratio.median(),
                     placebo_trades_median=sub.trade_count.median(),
                     observed_mean_percentile=100*(sub.mean_daily_net<=mean).mean(),
                     empirical_upper_tail_p=(1+(sub.mean_daily_net>=mean).sum())/(1+len(sub)))
        results.append(summary)
    pd.DataFrame(results).to_csv(OUT/"placebo_summary.csv",index=False)
    print(pd.DataFrame(results).to_string(index=False),flush=True)


def main(workers):
    OUT.mkdir(parents=True,exist_ok=True);frozen,gates=verify_inputs()
    paths=[Path(__file__),Path(engine.__file__),ROOT/"frozen_strategies.json",ROOT/"models/test_gates.parquet",BASE/"comparison.csv"]
    manifest={"inputs":{str(p):sha(p) for p in paths},"seed":SEED,"placebo_reps_per_model":N_PLACEBO}
    file=OUT/"provenance.json"
    if file.exists():
        assert json.loads(file.read_text())==manifest,"Robustness input/code changed; use new directory"
    else:
        file.write_text(json.dumps(manifest,indent=2))
    cost_file=OUT/"double_cost_comparison.csv"
    if not cost_file.exists() or len(pd.read_csv(cost_file))!=12:
        verify_defaults_and_run_cost(frozen,gates)
    else:
        print("Resuming: all 12 cost reruns already complete",flush=True)
    checkpoint=OUT/"placebo_runs.csv"
    rows=pd.read_csv(checkpoint).to_dict("records") if checkpoint.exists() else []
    completed={(r["model"],int(r["rep"])) for r in rows}
    assert len(rows)==len(completed)
    jobs=list(shifted_gates(gates));todo=[j for j in jobs if (j[0],j[1]) not in completed]
    print("Placebo runs remaining",len(todo),"workers",workers,flush=True)
    start=time.monotonic()
    if todo:
        with ProcessPoolExecutor(max_workers=workers,initializer=init_worker,initargs=(frozen,gates.index)) as executor:
            futures={executor.submit(run_placebo,j):j[:2] for j in todo}
            for n,future in enumerate(as_completed(futures),1):
                result=future.result()
                rows.append(result)
                if n%5==0 or n==len(todo):
                    atomic_csv(rows,checkpoint)
                if n%25==0 or n==len(todo):
                    print(f"Placebos {len(rows)}/{len(jobs)}; elapsed {time.monotonic()-start:.0f}s",flush=True)
    assert len(rows)==len(jobs)
    # Re-read checkpoint to guarantee summary based on final persisted outcomes.
    placebo_summary(pd.read_csv(checkpoint).to_dict("records"))
    files=[cost_file,checkpoint,OUT/"placebo_summary.csv",file]
    (OUT/"manifest.json").write_text(json.dumps({str(p):sha(p) for p in files},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=6)
    main(parser.parse_args().workers)
