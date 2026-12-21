"""F1: formation-window ablation using causal monthly checkpoints."""
import os
# Limit BLAS threading within bounded CPU workers on the user's computer.
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import sys, json, hashlib, argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, CLOSE_PANEL_FILE, OPEN_PANEL_FILE, ELIGIBILITY_PANEL_FILE, CONSTITUENTS_FILE, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE
from scripts.generate_candidates import load_inputs, get_month_end_dates, build_security_mappings, generate_sector_candidates
from scripts.test_cointegration import select_test_candidates, test_pair
from scripts.build_baseline_pairs import add_issuer_information, rank_candidates, qualify_pairs
from scripts.run_baseline_backtest import run_backtest

ROOT=DATA_DIR/'results'/'opportunity_generation'/'formation_v1'
WINDOWS={126:100,252:200,504:400}
KEYS=['selection_date','ticker_1','ticker_2']

def init_worker():
    global CLOSE, ELIG, MAPS
    CLOSE,ELIG,meta=load_inputs();MAPS=build_security_mappings(meta)

def month_tests(window,date):
    """Same original two-stage ranking; future data inaccessible to fitting."""
    minimum=WINDOWS[window]; date=pd.Timestamp(date); location=CLOSE.index.get_loc(date)
    if location<window: raise ValueError('insufficient history')
    tickers=ELIG.columns[ELIG.loc[date]].tolist(); sectors,subs,issuers=MAPS
    prices=CLOSE.iloc[location-window:location+1][tickers]; prices=prices.where(prices>0)
    returns=np.log(prices).diff(); groups={}
    for ticker in tickers:
        sector=sectors.get(ticker)
        if pd.notna(sector):groups.setdefault(sector,[]).append(ticker)
    records=[]
    for sector,names in groups.items():
        records.extend(generate_sector_candidates(date,sector,names,returns,subs,issuers,minimum_pair_observations=minimum))
    if not records: return pd.DataFrame(),0,0
    candidates=pd.DataFrame(records); selected=select_test_candidates(candidates)
    # The original initial top 50 is ranked after tests by price observations;
    # this count is known in advance, so expensive tests outside the final 20
    # are unnecessary. The count matches test_pair's positive/non-null prices.
    valid=prices.notna().astype('int64'); overlap=valid.T@valid
    selected['formation_observations']=[int(overlap.at[a,b]) for a,b in zip(selected.ticker_1,selected.ticker_2)]
    selected=rank_candidates(selected); selected=selected.loc[selected.sector_candidate_rank<=20]
    tested=pd.DataFrame([test_pair(row,prices,formation_window=window,minimum_pair_observations=minimum) for _,row in selected.iterrows()])
    return tested,len(candidates),len(selected)

def hashfile(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main(workers):
    ROOT.mkdir(parents=True,exist_ok=True)
    init_worker(); dates=[d for d in get_month_end_dates(CLOSE.index) if CLOSE.index.get_loc(d)>=504]; start=dates[0]
    print('Common cash start:',start.date(),'selection months:',len(dates),'workers:',workers,flush=True)
    inputs=[CLOSE_PANEL_FILE,OPEN_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,BASELINE_PAIRS_FILE,COINTEGRATION_RESULTS_FILE,Path(__file__),Path(__file__).with_name('generate_candidates.py'),Path(__file__).with_name('test_cointegration.py'),Path(__file__).with_name('build_baseline_pairs.py'),Path(__file__).with_name('run_baseline_backtest.py')]
    provenance={'start':str(start.date()),'windows':WINDOWS,'inputs':{str(p.name):hashfile(p) for p in inputs}}
    prov_path=ROOT/'provenance.json'; serialized=json.loads(json.dumps(provenance))
    if prov_path.exists(): assert json.loads(prov_path.read_text())==serialized,'Checkpoint provenance changed; use a new result directory'
    else: prov_path.write_text(json.dumps(provenance,indent=2))
    orig=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE));orig=rank_candidates(orig.loc[~orig.same_issuer]);orig=orig.loc[orig.sector_candidate_rank<=20];orig=orig.loc[orig.selection_date>=start]
    original_pairs=pd.read_parquet(BASELINE_PAIRS_FILE); original_pairs=original_pairs.loc[original_pairs.selection_date>=start]
    # Check the optimized pre-ranking against original raw test rows at two dates.
    fields=['conservative_pvalue','alpha','hedge_ratio','spread_mean','spread_std','half_life']
    for date in (dates[0],dates[-1]):
        rec,_,_=month_tests(252,date); ref=orig.loc[orig.selection_date==date]
        a=rec.set_index(KEYS).sort_index(); b=ref.set_index(KEYS).sort_index()
        assert a.index.equals(b.index),'Frozen 252-day candidate ranking not reproduced'
        np.testing.assert_allclose(a[fields],b[fields],rtol=1e-8,atol=1e-10,equal_nan=True)
    print('252-day fresh sampled estimates match frozen estimates',flush=True)
    pending=[]
    for window in (126,504):
        folder=ROOT/f'w{window}'/'monthly';folder.mkdir(parents=True,exist_ok=True)
        for date in dates:
            path=folder/f'{date.date()}.parquet'; info=path.with_suffix('.json')
            if not (path.exists() and info.exists()):pending.append((window,date,path))
    print(f'{len(pending)} monthly tasks remaining',flush=True)
    if pending:
        with ProcessPoolExecutor(max_workers=workers,initializer=init_worker) as pool:
            futures={pool.submit(month_tests,w,d):(w,d,p) for w,d,p in pending}
            for n,future in enumerate(as_completed(futures),1):
                w,d,p=futures[future]; result,candidates,tests=future.result();result.to_parquet(p,index=False);p.with_suffix('.json').write_text(json.dumps({'candidates':candidates,'tests':tests}))
                if n%20==0 or n==len(pending): print(f'Completed {n}/{len(pending)} monthly tasks (latest {w}/{d.date()})',flush=True)
    summary=[]; yearly=[]; exits=[]
    for window in WINDOWS:
        folder=ROOT/f'w{window}'; folder.mkdir(exist_ok=True)
        if window==252:
            tests=orig; pairs=original_pairs.copy(); candidate_count=None
        else:
            monthly=folder/'monthly'; paths=sorted(monthly.glob('*.parquet')); assert len(paths)==len(dates)
            tests=pd.concat([pd.read_parquet(p) for p in paths],ignore_index=True);candidate_count=sum(json.loads(p.with_suffix('.json').read_text())['candidates'] for p in paths)
            tests=add_issuer_information(tests); assert not tests.same_issuer.any();tests=qualify_pairs(tests);pairs=tests.loc[tests.baseline_qualified].copy();pairs['pair_id']=pairs.ticker_1+'__'+pairs.ticker_2
        pairs=pairs.sort_values(['selection_date','baseline_fdr_pvalue','sector','pair_id']).reset_index(drop=True)
        assert not pairs.duplicated(KEYS).any(); path=folder/'pairs.parquet';pairs.to_parquet(path,index=False)
        tests.to_parquet(folder/'tested_pairs.parquet',index=False)
        m=run_backtest(path,folder,f'formation {window}',evaluation_start=start)
        t=pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date','signal_date','exit_signal_date']);e=pd.read_csv(folder/'equity_curve.csv',parse_dates=['date']);o=pd.read_csv(folder/'orders.csv');p=pd.read_csv(folder/'daily_positions.csv')
        assert e.date.iloc[0]==start and (t.entry_date>t.signal_date).all() and (t.exit_date>t.exit_signal_date).all()
        assert e.active_pairs.max()<=5 and (t.entry_z_score.abs()>=2).all() and (t.entry_z_score.abs()<4).all()
        assert not pd.concat([p[['date','ticker_a']].rename(columns={'ticker_a':'ticker'}),p[['date','ticker_b']].rename(columns={'ticker_b':'ticker'})]).duplicated(['date','ticker']).any()
        assert abs(o.cost.sum()-e.cumulative_execution_cost.iloc[-1])<1e-10
        if m['positions_open_at_dataset_end']==0:assert abs(t.net_pnl.sum()-(e.net_equity.iloc[-1]-1))<1e-10
        m.update({'window':window,'minimum_overlap':WINDOWS[window],'candidate_rows':candidate_count,'tested_pair_months':len(tests),'qualified_pair_months':len(pairs),'months_with_pairs':pairs.selection_date.nunique(),'gross_pnl_completed':t.gross_pnl.sum(),'execution_cost_all':e.cumulative_execution_cost.iloc[-1],'borrow_cost_all':e.cumulative_borrow_cost.iloc[-1],'gross_pnl_per_unit_gross':t.gross_pnl.sum()/t.entry_gross.sum(),'net_pnl_per_unit_gross':t.net_pnl.sum()/t.entry_gross.sum()});summary.append(m)
        e['daily_return']=e.net_equity.pct_change().fillna(0)
        for year,g in e.groupby(e.date.dt.year):yearly.append({'window':window,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((t.entry_date.dt.year==year).sum())})
        for reason,g in t.groupby('exit_reason'):exits.append({'window':window,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum()})
        pd.DataFrame(summary).to_csv(ROOT/'comparison.csv',index=False);pd.DataFrame(yearly).to_csv(ROOT/'yearly.csv',index=False);pd.DataFrame(exits).to_csv(ROOT/'exit_reasons.csv',index=False)
    print(pd.DataFrame(summary)[['window','qualified_pair_months','trade_count','total_return','sharpe_ratio','maximum_drawdown','gross_pnl_per_unit_gross','net_pnl_per_unit_gross']].to_string(index=False))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6);args=parser.parse_args();main(args.workers)
