"""H-E: economically matched portfolios and independent first-touch events."""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE, CONSTITUENTS_FILE
from scripts.build_baseline_pairs import add_issuer_information,rank_candidates
from scripts.run_opportunity_ranking import score_pool
from scripts.run_baseline_backtest import (run_backtest, ENTRY_Z, EXIT_Z, STOP_Z, MAX_HOLDING_SESSIONS,
    ONE_WAY_COST_RATE, ANNUAL_BORROW_RATE, TRADING_DAYS)
from scripts.run_opportunity_qualification import START
from scripts.run_opportunity_correlation import ledger_metrics

ROOT=DATA_DIR/"results/opportunity_generation/economic_tradability_v1"
KEYS=["selection_date","pair_id"]
CALIPER=np.log(1.25)


def match_economic(pool):
    """Greedy matching using only formation quantities."""
    qualified=pool.loc[pool.baseline_qualified].sort_values(KEYS)
    rejected=pool.loc[~pool.passes_fdr]
    groups={k:g.copy() for k,g in rejected.groupby(["selection_date","sector"])}
    pairs=[]
    for idx,row in qualified.iterrows():
        g=groups.get((row.selection_date,row.sector))
        if g is None or g.empty or row.economic_proxy<=0:
            continue
        g=g.loc[g.economic_proxy>0]
        g=g.assign(gap=np.abs(np.log(g.economic_proxy/row.economic_proxy))).sort_values(["gap","pair_id"])
        if g.empty or g.iloc[0].gap>CALIPER:
            continue
        choice=g.iloc[0]
        pairs.append((idx,choice.name))
        groups[(row.selection_date,row.sector)]=groups[(row.selection_date,row.sector)].drop(choice.name)
    return pairs


def first_event(z, opens, closes, eligible, last_entry, beta):
    """Arrays start at formation close; last_entry is inclusive index."""
    if (len(z)<=last_entry+MAX_HOLDING_SESSIONS or
        not np.isfinite(z).all() or not np.isfinite(opens).all() or
        not np.isfinite(closes).all() or (opens<=0).any() or (closes<=0).any()):
        return dict(status="unavailable")
    armed=True
    for signal in range(last_entry):
        value=abs(z[signal])
        if value<ENTRY_Z:
            armed=True
            continue
        was_armed=armed
        armed=False
        if not was_armed or value>=STOP_Z or not eligible[signal]:
            continue
        entry=signal+1
        direction=-np.sign(z[signal])
        weights=np.array([direction,-direction*beta])/(1+abs(beta))
        shares=weights/opens[entry]
        borrow=0.
        for d in range(entry,entry+MAX_HOLDING_SESSIONS):
            borrow+=np.maximum(-shares*closes[d],0).sum()*ANNUAL_BORROW_RATE/TRADING_DAYS
            v=abs(z[d])
            reason=("mean_reversion" if v<=EXIT_Z else "stop_loss" if v>=STOP_Z else
                    "maximum_holding_period" if d-entry+1==MAX_HOLDING_SESSIONS else None)
            if reason:
                exit_idx=d+1
                gross=float(np.dot(shares,opens[exit_idx]-opens[entry]))
                execution=ONE_WAY_COST_RATE*(1+np.abs(shares*opens[exit_idx]).sum())
                cost=execution+borrow
                return dict(status="entered", gross=gross,net=gross-cost,cost=cost,
                            net_2x_cost=gross-2*cost,reason=reason,holding=d-entry+1,
                            signal_offset=signal,entry_offset=entry,exit_offset=exit_idx)
    return dict(status="no_entry",gross=0.,net=0.,cost=0.,net_2x_cost=0.,reason="no_entry")


def evaluate_events(pool, op, close, elig):
    dates=close.index
    periods=dates.to_period("M")
    cols={x:i for i,x in enumerate(close.columns)}
    cp=close.to_numpy();opp=op.to_numpy();ep=elig.to_numpy(dtype=bool)
    results=[]
    for idx,row in pool.iterrows():
        i=dates.get_loc(row.selection_date)
        target=row.selection_date.to_period("M")+1
        last=periods.searchsorted(target,side="right")-1
        # Truncated final month with no full maximum-hold follow-up is unavailable.
        if last<=i or last+MAX_HOLDING_SESSIONS>=len(dates):
            results.append(dict(idx=idx,status="unavailable"))
            continue
        legs=[cols[row.dependent_ticker],cols[row.independent_ticker]]
        sl=slice(i,last+MAX_HOLDING_SESSIONS+1)
        c=cp[sl][:,legs];o=opp[sl][:,legs];e=ep[sl][:,legs].all(axis=1)
        with np.errstate(divide="ignore",invalid="ignore"):
            z=(np.log(c[:,0])-row.alpha-row.hedge_ratio*np.log(c[:,1])-row.spread_mean)/row.spread_std
        results.append(dict(idx=idx,**first_event(z,o,c,e,last-i,row.hedge_ratio)))
    return pd.DataFrame(results).set_index("idx")


def block_bootstrap(diffs):
    if diffs.empty:
        return [None,None]
    monthly=diffs.groupby("month").delta.agg(["sum","count"])
    months=pd.period_range(monthly.index.min(),monthly.index.max(),freq="M")
    a=monthly.reindex(months,fill_value=0).to_numpy()
    rng=np.random.default_rng(42);n=len(a);length=min(12,n)
    starts=rng.integers(0,n-length+1,size=(2000,int(np.ceil(n/length))))
    indices=(starts[:,:,None]+np.arange(length)).reshape(2000,-1)[:,:n]
    totals=a[indices].sum(axis=1)
    estimates=totals[totals[:,1]>0,0]/totals[totals[:,1]>0,1]
    return np.quantile(estimates,[.025,.975]).tolist()


def summarize(frame):
    valid=frame.loc[frame.status!="unavailable"]
    t=valid.loc[valid.status=="entered"]
    return dict(total=len(frame),available=len(valid),entries=len(t),entry_rate=len(t)/len(valid) if len(valid) else np.nan,
        mean_gross_candidate=valid.gross.mean(),mean_net_candidate=valid.net.mean(),
        mean_net_2x_cost_candidate=valid.net_2x_cost.mean(),mean_net_entered=t.net.mean(),
        mean_reversion_count=int(t.reason.eq("mean_reversion").sum()),stop_count=int(t.reason.eq("stop_loss").sum()),
        max_hold_count=int(t.reason.eq("maximum_holding_period").sum()),
        top5_net_sum=t.net.nlargest(5).sum())


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    raw=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE))
    ranked=rank_candidates(raw.loc[~raw.same_issuer])
    _,pool=score_pool(ranked.loc[ranked.sector_candidate_rank<=20].copy())
    assert pool.index.is_unique
    matches=match_economic(pool)
    assert len(set(a for a,b in matches))==len(set(b for a,b in matches))==len(matches)
    meta=pd.DataFrame([dict(match_id=i,qualified_idx=a,rejected_idx=b,selection_date=pool.at[a,"selection_date"],
                           sector=pool.at[a,"sector"],qualified_pair=pool.at[a,"pair_id"],rejected_pair=pool.at[b,"pair_id"],
                           qualified_proxy=pool.at[a,"economic_proxy"],rejected_proxy=pool.at[b,"economic_proxy"])
                       for i,(a,b) in enumerate(matches)])
    meta.to_csv(ROOT/"matches.csv",index=False)
    print("Matched",len(matches),"of",int(pool.baseline_qualified.sum()),flush=True)
    op=pd.read_parquet(OPEN_PANEL_FILE);close=pd.read_parquet(CLOSE_PANEL_FILE);elig=pd.read_parquet(ELIGIBILITY_PANEL_FILE)
    assert op.index.equals(close.index) and close.index.equals(elig.index)
    assert op.columns.equals(close.columns) and close.columns.equals(elig.columns)
    events=evaluate_events(pool,op,close,elig)
    events.to_parquet(ROOT/"events.parquet")
    print("Independent opportunity events evaluated:",len(events),flush=True)
    matched_frames={}
    for label,col in [("qualified","qualified_idx"),("rejected","rejected_idx")]:
        frame=pool.loc[meta[col]].join(events).reset_index(drop=True)
        frame["match_id"]=meta.match_id
        matched_frames[label]=frame
    complete=(matched_frames["qualified"].status!="unavailable")&(matched_frames["rejected"].status!="unavailable")
    a,b=[matched_frames[g].loc[complete].copy() for g in ("qualified","rejected")]
    diag=pd.DataFrame([dict(group=g,**summarize(f)) for g,f in [("qualified",a),("rejected",b)]])
    diag.to_csv(ROOT/"event_comparison.csv",index=False)
    diffs=pd.DataFrame({"month":a.selection_date.dt.to_period("M"),"delta":b.net-a.net})
    audit={"qualified_total":int(pool.baseline_qualified.sum()),"matched":len(matches),"complete_event_matches":int(complete.sum()),
           "mean_rejected_minus_qualified_net_candidate":diffs.delta.mean(),"block_bootstrap_95pct":block_bootstrap(diffs),
           "median_proxy_relative_gap":float((meta.rejected_proxy/meta.qualified_proxy-1).abs().median())}
    (ROOT/"match_audit.json").write_text(json.dumps(audit,indent=2))
    balance=[]
    for g,f in matched_frames.items():
        balance.append(dict(group=g,**{k:float(f[k].median()) for k in ["economic_proxy","baseline_fdr_pvalue","half_life","spread_std","return_correlation","hedge_ratio"]}))
    pd.DataFrame(balance).to_csv(ROOT/"balance.csv",index=False)
    full=pool.join(events)
    features=["baseline_fdr_pvalue","economic_proxy","half_life","spread_std","return_correlation"]
    associations=[]
    for col in features:
        p=full.groupby("selection_date")[col].rank(pct=True,method="average")
        quartile=np.ceil(p*4).astype(int)
        for q,frame in full.groupby(quartile):
            associations.append(dict(feature=col,quartile=int(q),**summarize(frame)))
    pd.DataFrame(associations).to_csv(ROOT/"feature_quartiles.csv",index=False)
    sub=[]
    for g,f in [("qualified",a),("rejected",b)]:
        for label,lo,hi in [("2001-07",2001,2007),("2008-12",2008,2012),("2013-19",2013,2019),("2020-26",2020,2026)]:
            sub.append(dict(group=g,period=label,**summarize(f.loc[f.selection_date.dt.year.between(lo,hi)])))
    pd.DataFrame(sub).to_csv(ROOT/"event_subperiods.csv",index=False)
    print(diag.to_string(index=False),flush=True);print(audit,flush=True)
    # Portfolios retain every matched pair, including unavailable event-analysis paths.
    rows=[];exits=[];years=[]
    for g,col in [("qualified","qualified_idx"),("rejected","rejected_idx")]:
        folder=ROOT/g;folder.mkdir(exist_ok=True)
        pairs=pool.loc[meta[col]].copy()
        pairs.to_parquet(folder/"pairs.parquet",index=False)
        m=run_backtest(folder/"pairs.parquet",folder,g,evaluation_start=START)
        m.update(ledger_metrics(folder))
        m.update(arm=g,selected_pair_months=len(pairs),selection_months=pairs.selection_date.nunique())
        trades=pd.read_csv(folder/"trades.csv")
        for reason,x in trades.groupby("exit_reason"):
            exits.append(dict(group=g,reason=reason,trade_count=len(x),net_pnl=x.net_pnl.sum()))
        eq=pd.read_csv(folder/"equity_curve.csv",parse_dates=["date"])
        eq["return"]=eq.net_equity.pct_change().fillna(0)
        for year,x in eq.groupby(eq.date.dt.year):
            years.append(dict(group=g,year=year,net_return=(1+x["return"]).prod()-1))
        rows.append(m);pd.DataFrame(rows).to_csv(ROOT/"portfolio_comparison.csv",index=False)
    pd.DataFrame(exits).to_csv(ROOT/"portfolio_exits.csv",index=False)
    pd.DataFrame(years).to_csv(ROOT/"portfolio_yearly.csv",index=False)
    files=[COINTEGRATION_RESULTS_FILE,BASELINE_PAIRS_FILE,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,Path(__file__),Path(__file__).with_name("run_baseline_backtest.py")]+list(ROOT.glob("*.csv"))
    (ROOT/"manifest.json").write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))


if __name__=="__main__":
    main()
