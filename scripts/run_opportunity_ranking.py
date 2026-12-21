"""R1: monthly fixed-capacity statistical/economic pair rankings."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE, CONSTITUENTS_FILE
from scripts.build_baseline_pairs import add_issuer_information, rank_candidates, qualify_pairs
from scripts.run_baseline_backtest import run_backtest, ENTRY_Z, EXIT_Z, MAX_HOLDING_SESSIONS, ONE_WAY_COST_RATE, ANNUAL_BORROW_RATE, TRADING_DAYS
from scripts.run_opportunity_qualification import START, KEYS

ROOT=DATA_DIR/'results'/'opportunity_generation'/'ranking_v1'
TOP_K=3
ARMS={'statistical':'statistical_score','economic':'economic_score','blend':'blended_score'}

def economic_proxy(rows):
    beta=rows.hedge_ratio.abs(); horizon=MAX_HOLDING_SESSIONS
    convergence=np.minimum(ENTRY_Z-EXIT_Z,ENTRY_Z*(1-np.exp2(-horizon/rows.half_life)))
    gross=convergence*rows.spread_std/(1+beta)
    max_short_weight=np.maximum(1,beta)/(1+beta)
    return gross-2*ONE_WAY_COST_RATE-ANNUAL_BORROW_RATE*horizon/TRADING_DAYS*max_short_weight

def score_pool(tested):
    s=qualify_pairs(tested)
    mask=s.test_status.eq('success')&s[['passes_half_life','passes_hedge_ratio','passes_spread_variation']].all(axis=1)&~s.same_issuer
    pool=s.loc[mask].copy();pool['pair_id']=pool.ticker_1+'__'+pool.ticker_2
    pool['economic_proxy']=economic_proxy(pool)
    assert np.isfinite(pool[['economic_proxy','baseline_fdr_pvalue']]).all().all()
    pool['statistical_score']=pool.groupby('selection_date').baseline_fdr_pvalue.rank(method='average',ascending=False,pct=True)
    pool['economic_score']=pool.groupby('selection_date').economic_proxy.rank(method='average',ascending=True,pct=True)
    pool['blended_score']=(pool.statistical_score+pool.economic_score)/2
    return s,pool

def choose_top(pool,score,k=TOP_K):
    return pool.sort_values(['selection_date',score,'pair_id'],ascending=[True,False,True]).groupby('selection_date',sort=False).head(k).copy()

def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    raw=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE));ranked=rank_candidates(raw.loc[~raw.same_issuer]);tested=ranked.loc[ranked.sector_candidate_rank<=20].copy()
    s,pool=score_pool(tested);frozen=pd.read_parquet(BASELINE_PAIRS_FILE);keyset=lambda a:set(map(tuple,a[KEYS].to_numpy()));base_keys=keyset(frozen)
    assert keyset(s.loc[s.baseline_qualified])==base_keys
    pool.to_parquet(ROOT/'scored_pool.parquet',index=False)
    print('Scored pool:',len(pool),'months:',pool.selection_date.nunique(),'positive proxy:',int((pool.economic_proxy>0).sum()),flush=True)
    selections={'control':pool.loc[pool.baseline_qualified].copy()};selections.update({arm:choose_top(pool,score) for arm,score in ARMS.items()})
    summary=[];years=[];exits=[];audit=[]
    for arm,pairs in selections.items():
        folder=ROOT/arm;folder.mkdir(exist_ok=True);k=keyset(pairs)
        assert len(k)==len(pairs)
        if arm!='control':assert pairs.groupby('selection_date').size().max()<=TOP_K
        attrs={'arm':arm,'eligible_pool_rows':len(pool),'qualified_pair_months':len(pairs),'months_with_pairs':pairs.selection_date.nunique(),'overlap_control':len(k&base_keys),'added_vs_control':len(k-base_keys),'lost_vs_control':len(base_keys-k),'passes_fdr_count':int(pairs.passes_fdr.sum()),'positive_proxy_count':int((pairs.economic_proxy>0).sum()),'mean_proxy':pairs.economic_proxy.mean(),'median_proxy':pairs.economic_proxy.median(),'median_fdr_pvalue':pairs.baseline_fdr_pvalue.median(),'median_half_life':pairs.half_life.median(),'median_spread_std':pairs.spread_std.median()};audit.append(attrs)
        pairs.to_parquet(folder/'pairs.parquet',index=False);path=BASELINE_PAIRS_FILE if arm=='control' else folder/'pairs.parquet'
        m=run_backtest(path,folder,arm,evaluation_start=START)
        if arm=='control':
            for name in ('orders.csv','trades.csv','daily_positions.csv','equity_curve.csv','performance_metrics.json'):
                assert (folder/name).read_bytes()==(DATA_DIR/'results'/'control_v2'/name).read_bytes(),f'Control mismatch {name}'
            print('Control exact reproduction',flush=True)
        t=pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date','signal_date','exit_signal_date','selection_date']);e=pd.read_csv(folder/'equity_curve.csv',parse_dates=['date']);o=pd.read_csv(folder/'orders.csv');p=pd.read_csv(folder/'daily_positions.csv')
        assert set(zip(t.pair_id,t.selection_date))<=set(zip(pairs.pair_id,pairs.selection_date))
        assert (t.entry_date>t.signal_date).all() and (t.exit_date>t.exit_signal_date).all() and (t.selection_date<=t.signal_date).all()
        assert (t.entry_z_score.abs()>=2).all() and (t.entry_z_score.abs()<4).all() and e.active_pairs.max()<=5
        assert not pd.concat([p[['date','ticker_a']].rename(columns={'ticker_a':'ticker'}),p[['date','ticker_b']].rename(columns={'ticker_b':'ticker'})]).duplicated(['date','ticker']).any()
        assert abs(o.cost.sum()-e.cumulative_execution_cost.iloc[-1])<1e-10
        if m['positions_open_at_dataset_end']==0:assert abs(t.net_pnl.sum()-(e.net_equity.iloc[-1]-1))<1e-10
        m.update(attrs);m.update({'gross_pnl_completed':t.gross_pnl.sum(),'execution_cost_all':e.cumulative_execution_cost.iloc[-1],'borrow_cost_all':e.cumulative_borrow_cost.iloc[-1],'gross_pnl_per_unit_gross':t.gross_pnl.sum()/t.entry_gross.sum(),'net_pnl_per_unit_gross':t.net_pnl.sum()/t.entry_gross.sum()});summary.append(m)
        e['daily_return']=e.net_equity.pct_change().fillna(0)
        for year,g in e.groupby(e.date.dt.year):years.append({'arm':arm,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((t.entry_date.dt.year==year).sum())})
        for reason,g in t.groupby('exit_reason'):exits.append({'arm':arm,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum()})
        pd.DataFrame(summary).to_csv(ROOT/'comparison.csv',index=False);pd.DataFrame(years).to_csv(ROOT/'yearly.csv',index=False);pd.DataFrame(exits).to_csv(ROOT/'exit_reasons.csv',index=False);pd.DataFrame(audit).to_csv(ROOT/'selection_audit.csv',index=False)
    files=[COINTEGRATION_RESULTS_FILE,BASELINE_PAIRS_FILE,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,Path(__file__),Path(__file__).with_name('run_baseline_backtest.py'),ROOT/'comparison.csv',ROOT/'yearly.csv',ROOT/'exit_reasons.csv',ROOT/'selection_audit.csv'];(ROOT/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2));print(pd.DataFrame(summary)[['arm','qualified_pair_months','months_with_pairs','passes_fdr_count','trade_count','total_return','sharpe_ratio','maximum_drawdown']].to_string(index=False))
if __name__=='__main__':main()
