"""X1: isolate qualification-expiry exits while keeping entry eligibility."""
from pathlib import Path
import sys,json,hashlib
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import BASELINE_PAIRS_FILE,DATA_DIR,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_qualification import START
ROOT=DATA_DIR/'results'/'opportunity_generation'/'expiry_v1'

def main():
    ROOT.mkdir(parents=True,exist_ok=True);pairs=pd.read_parquet(BASELINE_PAIRS_FILE);qualified=set(zip(pairs.pair_id,pairs.selection_date.dt.to_period('M')+1));rows=[];yearly=[];exits=[];trade_frames={}
    for expiry in (True,False):
        arm='expiry_on' if expiry else 'expiry_off';folder=ROOT/arm
        m=run_backtest(BASELINE_PAIRS_FILE,folder,arm,evaluation_start=START,expire_on_qualification_loss=expiry)
        if expiry:
            for name in ('orders.csv','trades.csv','daily_positions.csv','equity_curve.csv','performance_metrics.json'):
                assert (folder/name).read_bytes()==(DATA_DIR/'results'/'control_v2'/name).read_bytes(),f'Control mismatch {name}'
            print('Control exact reproduction',flush=True)
        t=pd.read_csv(folder/'trades.csv',parse_dates=['entry_date','exit_date','signal_date','exit_signal_date']);e=pd.read_csv(folder/'equity_curve.csv',parse_dates=['date']);o=pd.read_csv(folder/'orders.csv');p=pd.read_csv(folder/'daily_positions.csv')
        assert set(zip(t.pair_id,t.entry_date.dt.to_period('M')))<=qualified
        assert (t.entry_date>t.signal_date).all() and (t.exit_date>t.exit_signal_date).all()
        assert (t.entry_z_score.abs()>=2).all() and (t.entry_z_score.abs()<4).all() and e.active_pairs.max()<=5
        assert not pd.concat([p[['date','ticker_a']].rename(columns={'ticker_a':'ticker'}),p[['date','ticker_b']].rename(columns={'ticker_b':'ticker'})]).duplicated(['date','ticker']).any()
        assert abs(o.cost.sum()-e.cumulative_execution_cost.iloc[-1])<1e-10
        if m['positions_open_at_dataset_end']==0:assert abs(t.net_pnl.sum()-(e.net_equity.iloc[-1]-1))<1e-10
        if not expiry:assert not t.exit_reason.eq('qualification_expiry').any()
        m.update({'arm':arm,'qualified_pair_months':len(pairs),'gross_pnl_completed':t.gross_pnl.sum(),'execution_cost_all':e.cumulative_execution_cost.iloc[-1],'borrow_cost_all':e.cumulative_borrow_cost.iloc[-1],'gross_pnl_per_unit_gross':t.gross_pnl.sum()/t.entry_gross.sum(),'net_pnl_per_unit_gross':t.net_pnl.sum()/t.entry_gross.sum()});rows.append(m);trade_frames[arm]=t
        e['daily_return']=e.net_equity.pct_change().fillna(0)
        for year,g in e.groupby(e.date.dt.year):yearly.append({'arm':arm,'year':year,'net_return':(1+g.daily_return).prod()-1,'completed_trade_entries':int((t.entry_date.dt.year==year).sum())})
        for reason,g in t.groupby('exit_reason'):exits.append({'arm':arm,'exit_reason':reason,'trades':len(g),'net_pnl':g.net_pnl.sum(),'mean_net_return':g.net_return.mean()})
        pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False);pd.DataFrame(yearly).to_csv(ROOT/'yearly.csv',index=False);pd.DataFrame(exits).to_csv(ROOT/'exit_reasons.csv',index=False)
    a,b=trade_frames['expiry_on'],trade_frames['expiry_off'];keys=['pair_id','signal_date','entry_date'];cols=keys+['exit_date','exit_reason','holding_sessions','gross_return','net_return']; matched=a.loc[a.exit_reason.eq('qualification_expiry'),cols].merge(b[cols],on=keys,how='left',suffixes=('_on','_off'),validate='one_to_one');matched['net_return_delta']=matched.net_return_off-matched.net_return_on;matched.to_csv(ROOT/'matched_expiry_trades.csv',index=False)
    common=a[keys].merge(b[keys],on=keys,validate='one_to_one');diagnostic={'control_expiry_count':len(matched),'matched_expiry_count':int(matched.exit_reason_off.notna().sum()),'all_matched_entries':len(common),'control_only_entries':len(a)-len(common),'expiry_off_only_entries':len(b)-len(common),'mean_matched_net_return_delta':float(matched.net_return_delta.mean()),'median_matched_net_return_delta':float(matched.net_return_delta.median()),'matched_improved':int((matched.net_return_delta>0).sum()),'matched_worsened':int((matched.net_return_delta<0).sum()),'alternative_exit_counts':matched.exit_reason_off.value_counts().to_dict()};(ROOT/'matched_diagnostic.json').write_text(json.dumps(diagnostic,indent=2))
    files=[BASELINE_PAIRS_FILE,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,Path(__file__),Path(__file__).with_name('run_baseline_backtest.py'),ROOT/'comparison.csv',ROOT/'yearly.csv',ROOT/'exit_reasons.csv',ROOT/'matched_expiry_trades.csv',ROOT/'matched_diagnostic.json'];(ROOT/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2));print(pd.DataFrame(rows)[['arm','trade_count','total_return','sharpe_ratio','maximum_drawdown']].to_string(index=False));print(diagnostic)
if __name__=='__main__':main()
