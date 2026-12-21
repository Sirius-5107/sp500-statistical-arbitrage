"""P1: forward behavior of locked formation spreads, no simulated trades."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, CLOSE_PANEL_FILE, BASELINE_PAIRS_FILE, COINTEGRATION_RESULTS_FILE, CONSTITUENTS_FILE
from scripts.build_baseline_pairs import add_issuer_information,rank_candidates
from scripts.run_opportunity_ranking import score_pool

ROOT=DATA_DIR/"results/opportunity_generation/persistence_v1"
HORIZONS=(5,10,20,60,126)


def match_pairs(control, rejected):
    """Greedy nearest formation correlation, same month and sector, no reuse."""
    matches=[]
    groups={key:group.copy() for key,group in rejected.groupby(["selection_date","sector"])}
    for _, row in control.sort_values(["selection_date","pair_id"]).iterrows():
        key=(row.selection_date,row.sector)
        group=groups.get(key)
        if group is None or group.empty:
            continue
        choice=group.assign(distance=(group.return_correlation-row.return_correlation).abs()).sort_values(["distance","pair_id"]).iloc[0]
        groups[key]=group.drop(choice.name)
        matches.append((row,choice.drop("distance")))
    return matches


def frozen_path(row, close, h):
    i=close.index.get_loc(row.selection_date)
    prices=close.iloc[i:i+h+1][[row.dependent_ticker,row.independent_ticker]].to_numpy(dtype=float)
    if len(prices)!=h+1 or not np.isfinite(prices).all() or (prices<=0).any():
        return None
    z=(np.log(prices[:,0])-row.alpha-row.hedge_ratio*np.log(prices[:,1])-row.spread_mean)/row.spread_std
    return z if np.isfinite(z).all() else None


def first_passage(z):
    """Directional convergence vs same-side stop, using closes only."""
    if not 2<=abs(z[0])<4:
        return "not_initially_dislocated"
    direction=np.sign(z[0])
    signed=direction*z[1:]
    hit=np.flatnonzero((signed<=0.5)|(signed>=4))
    if not len(hit):
        return "neither"
    return "converged" if signed[hit[0]]<=0.5 else "stop"


def measures(z,h):
    path=z[:h+1]
    return {"horizon":h,"initial_abs_z":abs(path[0]),"terminal_abs_z":abs(path[-1]),
            "abs_z_change":abs(path[-1])-abs(path[0]),"outside_2":abs(path[-1])>=2,
            "outside_4":abs(path[-1])>=4,"visited_mean_band":bool((abs(path[1:])<=.5).any()),
            "forward_sd_ratio":float(np.std(path[1:],ddof=1)),"first_passage":first_passage(path)}


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    raw=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE))
    ranked=rank_candidates(raw.loc[~raw.same_issuer])
    _,pool=score_pool(ranked.loc[ranked.sector_candidate_rank<=20].copy())
    control=pd.read_parquet(BASELINE_PAIRS_FILE)
    rejected=pool.loc[~pool.passes_fdr].copy()
    matches=match_pairs(control,rejected)
    close=pd.read_parquet(CLOSE_PANEL_FILE)
    rows=[];adf=[];balance=[];availability=[]
    for idx,(a,b) in enumerate(matches):
        paths={label:frozen_path(row,close,126) for label,row in [("qualified",a),("rejected",b)]}
        common=all(path is not None for path in paths.values())
        balance.append(dict(match_id=idx,selection_date=a.selection_date,sector=a.sector,
                            qualified_pair=a.pair_id,rejected_pair=b.pair_id,
                            qualified_corr=a.return_correlation,rejected_corr=b.return_correlation,
                            qualified_half_life=a.half_life,rejected_half_life=b.half_life,
                            qualified_std=a.spread_std,rejected_std=b.spread_std,complete_126=common))
        for h in HORIZONS:
            avail=[frozen_path(row,close,h) is not None for row in (a,b)]
            availability.append(dict(match_id=idx,horizon=h,qualified_available=avail[0],
                                     rejected_available=avail[1],paired_available=all(avail)))
            if common:
                for label,path in paths.items():
                    rows.append(dict(match_id=idx,group=label,**measures(path,h)))
        for h in (126,252):
            both=[frozen_path(row,close,h) for row in (a,b)]
            if any(z is None for z in both):
                continue
            for label,z in zip(("qualified","rejected"),both):
                # Frozen formation residual; no new cointegration regression.
                p=adfuller(z[1:],maxlag=1,autolag=None,regression="c")[1]
                adf.append(dict(match_id=idx,group=label,horizon=h,pvalue=p,reject_5pct=p<.05))
    details=pd.DataFrame(rows)
    summary=details.groupby(["group","horizon"]).agg(
        n=("match_id","size"),median_initial_abs_z=("initial_abs_z","median"),
        median_terminal_abs_z=("terminal_abs_z","median"),median_abs_z_change=("abs_z_change","median"),
        fraction_outside_2=("outside_2","mean"),fraction_outside_4=("outside_4","mean"),
        fraction_visit_mean_band=("visited_mean_band","mean"),median_forward_sd_ratio=("forward_sd_ratio","median")).reset_index()
    fp=details.loc[details.first_passage!="not_initially_dislocated"]
    first=fp.groupby(["group","horizon"]).first_passage.value_counts().unstack(fill_value=0).reset_index()
    for label in ("converged","stop","neither"):
        if label not in first: first[label]=0
    first["n"]=first[["converged","stop","neither"]].sum(axis=1)
    adf_df=pd.DataFrame(adf)
    adf_summary=adf_df.groupby(["group","horizon"]).agg(n=("match_id","size"),reject_fraction=("reject_5pct","mean"),median_p=("pvalue","median")).reset_index()
    balance_df=pd.DataFrame(balance)
    availability_df=pd.DataFrame(availability).groupby("horizon")[["qualified_available","rejected_available","paired_available"]].sum().reset_index()
    for name,frame in [("matches",balance_df),("details",details),("horizon_summary",summary),
                       ("first_passage",first),("adf_details",adf_df),("adf_summary",adf_summary),
                       ("availability",availability_df)]:
        frame.to_csv(ROOT/f"{name}.csv",index=False)
    meta={"qualified_total":len(control),"matched":len(matches),"unmatched":len(control)-len(matches),
          "complete_126":int(balance_df.complete_126.sum()),
          "median_absolute_correlation_gap":float((balance_df.qualified_corr-balance_df.rejected_corr).abs().median())}
    (ROOT/"match_audit.json").write_text(json.dumps(meta,indent=2))
    files=[CLOSE_PANEL_FILE,BASELINE_PAIRS_FILE,COINTEGRATION_RESULTS_FILE,CONSTITUENTS_FILE,Path(__file__),
           ROOT/"horizon_summary.csv",ROOT/"first_passage.csv",ROOT/"adf_summary.csv",ROOT/"matches.csv"]
    (ROOT/"manifest.json").write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    print(meta,flush=True)
    print(summary.to_string(index=False),flush=True)
    print(first.to_string(index=False),flush=True)
    print(adf_summary.to_string(index=False),flush=True)


if __name__=="__main__":
    main()
