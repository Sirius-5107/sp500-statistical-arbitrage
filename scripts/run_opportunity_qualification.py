"""Predeclared Phase 2.5 qualification experiment; preserves control outputs."""
from pathlib import Path
import sys, json, hashlib
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import COINTEGRATION_RESULTS_FILE, BASELINE_PAIRS_FILE, CANDIDATE_PAIRS_FILE, DATA_DIR, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE
from scripts.build_baseline_pairs import add_issuer_information, rank_candidates, qualify_pairs
from scripts.run_baseline_backtest import run_backtest

ROOT = DATA_DIR / 'results' / 'opportunity_generation' / 'qualification_v1'
START = pd.Timestamp('2001-02-28')
KEYS = ['selection_date','ticker_1','ticker_2']

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    c = pd.read_parquet(COINTEGRATION_RESULTS_FILE)
    frozen = pd.read_parquet(BASELINE_PAIRS_FILE)
    x = add_issuer_information(c)
    ranked = rank_candidates(x.loc[~x.same_issuer])
    s = qualify_pairs(ranked.loc[ranked.sector_candidate_rank <= 20])
    checks = ['passes_fdr','passes_half_life','passes_hedge_ratio','passes_spread_variation']
    success = s.test_status.eq('success')
    baseline_mask = success & s[checks].all(axis=1)
    keyset = lambda a: set(map(tuple, a[KEYS].to_numpy()))
    assert keyset(s.loc[baseline_mask]) == keyset(frozen)
    audit = {'candidate_rows': len(pd.read_parquet(CANDIDATE_PAIRS_FILE)), 'initial_tests':len(c), 'same_issuer_removed':int(x.same_issuer.sum()), 'tested_cap20':len(s), 'successful':int(success.sum()), 'months_total':int(c.selection_date.nunique()), 'qualified':int(baseline_mask.sum()), 'active_months':int(frozen.selection_date.nunique()), 'individual_pass':{}, 'extra_if_removed':{}}
    for check in checks:
        audit['individual_pass'][check] = int((s[check]&success).sum())
        audit['extra_if_removed'][check] = int((success & s[[k for k in checks if k!=check]].all(axis=1)).sum()-baseline_mask.sum())
    (ROOT/'qualification_audit.json').write_text(json.dumps(audit,indent=2))
    other = success & s[checks[1:]].all(axis=1)
    selectors = [('fdr10',s.baseline_fdr_pvalue<=.10),('fdr20',s.baseline_fdr_pvalue<=.20),('raw05',s.conservative_pvalue<=.05)]
    summary=[]; yearly=[]; exit_rows=[]
    for name, mask in selectors:
        folder = ROOT/name; folder.mkdir(exist_ok=True)
        p = s.loc[other & mask].copy()
        p['pair_id'] = p.ticker_1 + '__' + p.ticker_2
        p['experiment_qualified'] = True
        p = p.sort_values(['selection_date','baseline_fdr_pvalue','sector','pair_id']).reset_index(drop=True)
        if name=='fdr10':
            path=BASELINE_PAIRS_FILE
        else:
            path=folder/'pairs.parquet'; p.to_parquet(path,index=False)
        metrics = run_backtest(path, folder, name, evaluation_start=START)
        if name=='fdr10':
            for filename in ['orders.csv','trades.csv','daily_positions.csv','equity_curve.csv','performance_metrics.json']:
                assert (folder/filename).read_bytes() == (DATA_DIR/'results'/'control_v2'/filename).read_bytes(), f'control mismatch {filename}'
            print('CONTROL LEDGER: exact byte reproduction', flush=True)
        trades = pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date'])
        eq = pd.read_csv(folder/'equity_curve.csv',parse_dates=['date'])
        ptest=p.loc[p.selection_date>=START]
        metrics.update({'arm':name,'qualified_pair_months':len(p),'eligible_pair_months_since_start':len(ptest),'unique_pairs':p.pair_id.nunique(),'months_with_pairs':p.selection_date.nunique(),'gross_pnl_completed':float(trades.gross_pnl.sum()),'execution_cost_all':float(eq.cumulative_execution_cost.iloc[-1]),'borrow_cost_all':float(eq.cumulative_borrow_cost.iloc[-1]),'net_pnl_per_unit_gross':float(trades.net_pnl.sum()/trades.entry_gross.sum()),'gross_pnl_per_unit_gross':float(trades.gross_pnl.sum()/trades.entry_gross.sum())})
        summary.append(metrics)
        eq['daily_return']=eq.net_equity.pct_change().fillna(0)
        for year,g in eq.groupby(eq.date.dt.year):
            yearly.append({'arm':name,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((trades.entry_date.dt.year==year).sum())})
        for reason,g in trades.groupby('exit_reason'):
            exit_rows.append({'arm':name,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum(),'mean_net_return':g.net_return.mean()})
        pd.DataFrame(summary).to_csv(ROOT/'comparison.csv', index=False)
        pd.DataFrame(yearly).to_csv(ROOT/'yearly.csv', index=False)
        pd.DataFrame(exit_rows).to_csv(ROOT/'exit_reasons.csv',index=False)
    files = [COINTEGRATION_RESULTS_FILE, BASELINE_PAIRS_FILE, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE, Path(__file__), Path(__file__).with_name('run_baseline_backtest.py'), ROOT/'comparison.csv', ROOT/'yearly.csv',ROOT/'qualification_audit.json',ROOT/'exit_reasons.csv']
    (ROOT/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    print(pd.DataFrame(summary)[['arm','qualified_pair_months','months_with_pairs','trade_count','total_return','sharpe_ratio','maximum_drawdown','fraction_days_invested']].to_string(index=False))

if __name__=='__main__': main()
