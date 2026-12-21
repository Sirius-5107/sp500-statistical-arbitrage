"""Predeclared entry-threshold ablation on the frozen FDR10 universe."""
from pathlib import Path
import sys, json, hashlib
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import BASELINE_PAIRS_FILE, DATA_DIR, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_qualification import START

ROOT=DATA_DIR/'results'/'opportunity_generation'/'entry_v1'

def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    rows=[]; years=[]; exits=[]
    for threshold in [1.5,2.0,2.5]:
        label=f'z{threshold:.1f}'; folder=ROOT/label
        m=run_backtest(BASELINE_PAIRS_FILE,folder,label,evaluation_start=START,entry_threshold=threshold)
        if threshold==2.0:
            for name in ['orders.csv','trades.csv','daily_positions.csv','equity_curve.csv','performance_metrics.json']:
                assert (folder/name).read_bytes()==(DATA_DIR/'results'/'control_v2'/name).read_bytes(),f'Control mismatch: {name}'
            print('Control exact reproduction')
        t=pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date','signal_date','exit_signal_date']); e=pd.read_csv(folder/'equity_curve.csv',parse_dates=['date']); o=pd.read_csv(folder/'orders.csv'); p=pd.read_csv(folder/'daily_positions.csv')
        assert (t.entry_date>t.signal_date).all() and (t.exit_date>t.exit_signal_date).all()
        assert (t.entry_z_score.abs()>=threshold).all() and (t.entry_z_score.abs()<4).all()
        assert e.active_pairs.max()<=5
        assert not pd.concat([p[['date','ticker_a']].rename(columns={'ticker_a':'ticker'}),p[['date','ticker_b']].rename(columns={'ticker_b':'ticker'})]).duplicated(['date','ticker']).any()
        assert abs(o.cost.sum()-e.cumulative_execution_cost.iloc[-1])<1e-10
        if m['positions_open_at_dataset_end']==0: assert abs(t.net_pnl.sum()-(e.net_equity.iloc[-1]-1))<1e-10
        m.update({'arm':label,'entry_threshold':threshold,'gross_pnl_completed':float(t.gross_pnl.sum()),'execution_cost_all':float(e.cumulative_execution_cost.iloc[-1]),'borrow_cost_all':float(e.cumulative_borrow_cost.iloc[-1]),'net_pnl_per_unit_gross':float(t.net_pnl.sum()/t.entry_gross.sum()),'gross_pnl_per_unit_gross':float(t.gross_pnl.sum()/t.entry_gross.sum())});rows.append(m)
        e['daily_return']=e.net_equity.pct_change().fillna(0)
        for year,g in e.groupby(e.date.dt.year): years.append({'arm':label,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((t.entry_date.dt.year==year).sum())})
        for reason,g in t.groupby('exit_reason'): exits.append({'arm':label,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum(),'mean_net_return':g.net_return.mean()})
        pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False);pd.DataFrame(years).to_csv(ROOT/'yearly.csv',index=False);pd.DataFrame(exits).to_csv(ROOT/'exit_reasons.csv',index=False)
    files=[BASELINE_PAIRS_FILE,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,Path(__file__),Path(__file__).with_name('run_baseline_backtest.py'),ROOT/'comparison.csv',ROOT/'yearly.csv',ROOT/'exit_reasons.csv'];(ROOT/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    print(pd.DataFrame(rows)[['arm','trade_count','total_return','sharpe_ratio','maximum_drawdown','fraction_days_invested','gross_pnl_per_unit_gross','net_pnl_per_unit_gross']].to_string(index=False))
if __name__=='__main__': main()
