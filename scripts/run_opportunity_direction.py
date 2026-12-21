"""D1: direction-test ablation, fixed orientation and within-pair correction."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import (DATA_DIR, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE, CLOSE_PANEL_FILE, OPEN_PANEL_FILE, ELIGIBILITY_PANEL_FILE, CONSTITUENTS_FILE, FORMATION_WINDOW, FDR_THRESHOLD, MINIMUM_HALF_LIFE, MAXIMUM_HALF_LIFE, MINIMUM_HEDGE_RATIO, MAXIMUM_HEDGE_RATIO, MINIMUM_SPREAD_STANDARD_DEVIATION)
from scripts.build_baseline_pairs import add_issuer_information, rank_candidates, benjamini_hochberg
from scripts.test_cointegration import estimate_ols_spread, estimate_half_life, count_mean_crossings
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_qualification import START, KEYS

ROOT=DATA_DIR/'results'/'opportunity_generation'/'direction_v1'
ARMS=('maximum','fixed_ticker1','adjusted_min')

def direction_pvalues(rows,arm):
    a,b=rows.pvalue_1_on_2,rows.pvalue_2_on_1
    if arm=='maximum':return np.maximum(a,b)
    if arm=='fixed_ticker1':return a.copy()
    if arm=='adjusted_min':return np.minimum(1.,2*np.minimum(a,b))
    raise ValueError(f'Unknown arm: {arm}')

def fit_fixed(row,close):
    date=pd.Timestamp(row.selection_date); i=close.index.get_loc(date)
    if i<FORMATION_WINDOW:raise ValueError('Insufficient formation window')
    a,b=row.ticker_1,row.ticker_2
    prices=close.iloc[i-FORMATION_WINDOW:i+1][[a,b]].dropna(); prices=prices.loc[(prices[a]>0)&(prices[b]>0)]
    assert len(prices)==row.formation_observations
    alpha,beta,spread=estimate_ols_spread(np.log(prices[a].to_numpy(dtype=float)),np.log(prices[b].to_numpy(dtype=float)))
    hl,coefficient=estimate_half_life(spread)
    return {'dependent_ticker':a,'independent_ticker':b,'spread_direction':'ticker_1_on_ticker_2','chosen_pvalue':row.pvalue_1_on_2,'chosen_statistic':row.statistic_1_on_2,'alpha':alpha,'hedge_ratio':beta,'spread_mean':float(spread.mean()),'spread_std':float(spread.std(ddof=1)),'half_life':hl,'mean_reversion_coefficient':coefficient,'mean_crossings':count_mean_crossings(spread)}

def select_pairs(tested,arm,close):
    s=tested.copy();s['qualification_pvalue']=direction_pvalues(s,arm)
    s['baseline_fdr_pvalue']=s.groupby('selection_date').qualification_pvalue.transform(benjamini_hochberg)
    s['passes_fdr']=s.baseline_fdr_pvalue<=FDR_THRESHOLD
    fdr_pass=s.loc[s.test_status.eq('success')&s.passes_fdr].copy()
    if arm=='fixed_ticker1':
        for idx,row in fdr_pass.iterrows():
            fixed=fit_fixed(row,close)
            if row.dependent_ticker==row.ticker_1:
                for key in ('alpha','hedge_ratio','spread_mean','spread_std','half_life'):
                    np.testing.assert_allclose(fixed[key],row[key],rtol=1e-9,atol=1e-12,equal_nan=True)
            for key,val in fixed.items():fdr_pass.at[idx,key]=val
        assert fdr_pass.dependent_ticker.eq(fdr_pass.ticker_1).all()
    fdr_pass['passes_half_life']=fdr_pass.half_life.between(MINIMUM_HALF_LIFE,MAXIMUM_HALF_LIFE)
    fdr_pass['passes_hedge_ratio']=fdr_pass.hedge_ratio.between(MINIMUM_HEDGE_RATIO,MAXIMUM_HEDGE_RATIO)
    fdr_pass['passes_spread_variation']=fdr_pass.spread_std>=MINIMUM_SPREAD_STANDARD_DEVIATION
    fdr_pass['baseline_qualified']=fdr_pass[['passes_half_life','passes_hedge_ratio','passes_spread_variation']].all(axis=1)&~fdr_pass.same_issuer
    pairs=fdr_pass.loc[fdr_pass.baseline_qualified].copy();pairs['pair_id']=pairs.ticker_1+'__'+pairs.ticker_2
    pairs=pairs.sort_values(['selection_date','baseline_fdr_pvalue','sector','pair_id']).reset_index(drop=True)
    return s[['selection_date','ticker_1','ticker_2','qualification_pvalue','baseline_fdr_pvalue','passes_fdr']],fdr_pass,pairs

def main():
    ROOT.mkdir(parents=True,exist_ok=True);raw=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE));ranked=rank_candidates(raw.loc[~raw.same_issuer]);tested=ranked.loc[ranked.sector_candidate_rank<=20].copy();assert tested.ticker_1.lt(tested.ticker_2).all()
    assert tested.test_status.eq('success').all();close=pd.read_parquet(CLOSE_PANEL_FILE);frozen=pd.read_parquet(BASELINE_PAIRS_FILE)
    rows=[];years=[];exits=[];audit=[];keyset=lambda a:set(map(tuple,a[KEYS].to_numpy()));base_keys=keyset(frozen)
    for arm in ARMS:
        folder=ROOT/arm;folder.mkdir(exist_ok=True); pvalues,fdr,pairs=select_pairs(tested,arm,close); k=keyset(pairs)
        pvalues.to_parquet(folder/'all_pvalues.parquet',index=False);fdr.to_parquet(folder/'fdr_pass.parquet',index=False);pairs.to_parquet(folder/'pairs.parquet',index=False)
        audit.append({'arm':arm,'tested_pair_months':len(tested),'fdr_pass_rows':len(fdr),'qualified_pair_months':len(pairs),'months_with_pairs':pairs.selection_date.nunique(),'overlap_control':len(k&base_keys),'added_vs_control':len(k-base_keys),'lost_vs_control':len(base_keys-k)})
        if arm=='maximum':assert k==base_keys;path=BASELINE_PAIRS_FILE
        else:path=folder/'pairs.parquet'
        m=run_backtest(path,folder,arm,evaluation_start=START)
        if arm=='maximum':
            for name in ('orders.csv','trades.csv','daily_positions.csv','equity_curve.csv','performance_metrics.json'):
                assert (folder/name).read_bytes()==(DATA_DIR/'results'/'control_v2'/name).read_bytes(),f'Control mismatch {name}'
            print('Control exact reproduction',flush=True)
        t=pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date','signal_date','exit_signal_date']);e=pd.read_csv(folder/'equity_curve.csv',parse_dates=['date']);o=pd.read_csv(folder/'orders.csv');p=pd.read_csv(folder/'daily_positions.csv')
        assert (t.entry_date>t.signal_date).all() and (t.exit_date>t.exit_signal_date).all()
        assert (t.entry_z_score.abs()>=2).all() and (t.entry_z_score.abs()<4).all() and e.active_pairs.max()<=5
        assert not pd.concat([p[['date','ticker_a']].rename(columns={'ticker_a':'ticker'}),p[['date','ticker_b']].rename(columns={'ticker_b':'ticker'})]).duplicated(['date','ticker']).any()
        assert abs(o.cost.sum()-e.cumulative_execution_cost.iloc[-1])<1e-10
        if m['positions_open_at_dataset_end']==0:assert abs(t.net_pnl.sum()-(e.net_equity.iloc[-1]-1))<1e-10
        m.update(audit[-1]);m.update({'gross_pnl_completed':t.gross_pnl.sum(),'execution_cost_all':e.cumulative_execution_cost.iloc[-1],'borrow_cost_all':e.cumulative_borrow_cost.iloc[-1],'gross_pnl_per_unit_gross':t.gross_pnl.sum()/t.entry_gross.sum(),'net_pnl_per_unit_gross':t.net_pnl.sum()/t.entry_gross.sum()});rows.append(m)
        e['daily_return']=e.net_equity.pct_change().fillna(0)
        for year,g in e.groupby(e.date.dt.year):years.append({'arm':arm,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((t.entry_date.dt.year==year).sum())})
        for reason,g in t.groupby('exit_reason'):exits.append({'arm':arm,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum()})
        pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False);pd.DataFrame(years).to_csv(ROOT/'yearly.csv',index=False);pd.DataFrame(exits).to_csv(ROOT/'exit_reasons.csv',index=False);pd.DataFrame(audit).to_csv(ROOT/'selection_audit.csv',index=False)
    files=[COINTEGRATION_RESULTS_FILE,BASELINE_PAIRS_FILE,CLOSE_PANEL_FILE,OPEN_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,Path(__file__),Path(__file__).with_name('run_baseline_backtest.py'),ROOT/'comparison.csv',ROOT/'yearly.csv',ROOT/'exit_reasons.csv',ROOT/'selection_audit.csv'];(ROOT/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2));print(pd.DataFrame(rows)[['arm','fdr_pass_rows','qualified_pair_months','trade_count','total_return','sharpe_ratio','maximum_drawdown']].to_string(index=False))
if __name__=='__main__':main()
