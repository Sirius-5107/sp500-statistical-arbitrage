"""Phase 4.0: hash checked frozen strategies and common-date ungated references."""
from pathlib import Path
import hashlib
import json
import sys
import importlib.metadata as md
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR,BASELINE_PAIRS_FILE,CLOSE_PANEL_FILE,OPEN_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,COINTEGRATION_RESULTS_FILE
from scripts.run_baseline_backtest import run_backtest
from scripts.run_opportunity_correlation import ledger_metrics
from scripts.build_baseline_pairs import add_issuer_information,rank_candidates,qualify_pairs
from scripts.run_opportunity_ranking import score_pool,choose_top

ROOT=DATA_DIR/"results/phase4_v1"
OPP=DATA_DIR/"results/opportunity_generation"
FEATURES=DATA_DIR/"research/regime_features.parquet"
STRATEGIES={
    "C0": (BASELINE_PAIRS_FILE,True,DATA_DIR/"results/control_v2"),
    "C30X": (OPP/"cap_v1/cap30/pairs.parquet",False,OPP/"combinations_v1/cap30"),
    "ER1": (OPP/"ranking_v1/economic/pairs.parquet",True,OPP/"ranking_v1/economic"),
}
LEDGERS=("orders.csv","trades.csv","daily_positions.csv","equity_curve.csv","performance_metrics.json")
FEATURE_NAMES=["return_20","volatility_20","correlation_60","dispersion_20"]


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def freeze_inputs():
    feature_meta=json.loads(FEATURES.with_suffix(".json").read_text())
    for p in (FEATURES,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,DATA_DIR/"benchmark/spy.parquet"):
        assert sha(p)==feature_meta["input_and_output_sha256"][p.name],f"Feature provenance mismatch: {p}"
    # Verify frozen inputs against earlier R1 manifest (includes open and close).
    r1=json.loads((OPP/"ranking_v1/manifest.json").read_text())
    original={Path(k).name:v for k,v in r1.items()}
    for p in (BASELINE_PAIRS_FILE,OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE,COINTEGRATION_RESULTS_FILE):
        assert sha(p)==original[p.name],f"Frozen R1 input mismatch: {p}"
    dates=pd.read_parquet(CLOSE_PANEL_FILE).index
    first=dates[dates.year==2007][0];cash=dates[dates.get_loc(first)-1]
    features=pd.read_parquet(FEATURES)
    assert features.index.equals(dates)
    assert len(features.loc[first:,FEATURE_NAMES].dropna())==4911
    # Rebuild challenger selections from the verified original test family,
    # independently of their saved generated parquet files.
    raw=add_issuer_information(pd.read_parquet(COINTEGRATION_RESULTS_FILE))
    ranked=rank_candidates(raw.loc[~raw.same_issuer])
    cap=qualify_pairs(ranked.loc[ranked.sector_candidate_rank<=30])
    cap=cap.loc[cap.baseline_qualified].copy()
    cap["pair_id"]=cap.ticker_1+"__"+cap.ticker_2
    _,pool=score_pool(ranked.loc[ranked.sector_candidate_rank<=20].copy())
    rebuilt={"C30X":cap,"ER1":choose_top(pool,"economic_score")}
    records=[]
    for name,(path,expiry,old) in STRATEGIES.items():
        pairs=pd.read_parquet(path)
        assert not pairs.duplicated(["selection_date","pair_id"]).any()
        if name in rebuilt:
            key=["selection_date","pair_id"]
            a=pairs.sort_values(key).reset_index(drop=True)
            b=rebuilt[name].sort_values(key).reset_index(drop=True)
            pd.testing.assert_frame_equal(a,b[a.columns],check_exact=True)
        assert pairs.selection_date.max()<dates[-1]
        trades=pd.read_csv(old/"trades.csv",parse_dates=["selection_date"])
        assert set(zip(trades.selection_date,trades.pair_id))<=set(zip(pairs.selection_date,pairs.pair_id))
        records.append({"strategy":name,"selection_path":str(path.relative_to(DATA_DIR)),
                        "selection_sha256":sha(path),"selection_rows":len(pairs),"expiry":expiry,
                        "prior_result_path":str(old.relative_to(DATA_DIR)),
                        "prior_ledger_hashes":{n:sha(old/n) for n in LEDGERS}})
    return {"cash_start":str(cash.date()),"first_test_signal":str(first.date()),"last_test_date":str(dates[-1].date()),
            "strategies":records,"feature_sha256":sha(FEATURES),
            "inputs":{str(p.relative_to(DATA_DIR)):sha(p) for p in (
                OPEN_PANEL_FILE,CLOSE_PANEL_FILE,ELIGIBILITY_PANEL_FILE,CONSTITUENTS_FILE)},
            "versions":{p:md.version(p) for p in ("numpy","pandas","scipy","pyarrow","scikit-learn","hmmlearn")}}


def write_reference_manifest():
    paths=[Path(__file__),Path(__file__).with_name("run_baseline_backtest.py"),
           ROOT/"frozen_strategies.json",ROOT/"ungated_comparison.csv"]
    for name in STRATEGIES:
        paths.extend(ROOT/"ungated"/name/n for n in LEDGERS)
    (ROOT/"reference_manifest.json").write_text(json.dumps({str(p):sha(p) for p in paths},indent=2))


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    manifest=freeze_inputs()
    (ROOT/"frozen_strategies.json").write_text(json.dumps(manifest,indent=2))
    start=pd.Timestamp(manifest["cash_start"]);first=pd.Timestamp(manifest["first_test_signal"])
    # Independently rerun original full-calendar control with unchanged defaults.
    check=ROOT/"control_default_check"
    run_backtest(BASELINE_PAIRS_FILE,check,"default control check",evaluation_start=pd.Timestamp("2001-02-28"))
    for n in LEDGERS:
        assert (check/n).read_bytes()==(STRATEGIES["C0"][2]/n).read_bytes(),f"Default engine regression: {n}"
    rows=[]
    for name,(path,expiry,_) in STRATEGIES.items():
        folder=ROOT/"ungated"/name
        m=run_backtest(path,folder,name,evaluation_start=start,first_signal_date=first,expire_on_qualification_loss=expiry)
        t=pd.read_csv(folder/"trades.csv",parse_dates=["signal_date"])
        o=pd.read_csv(folder/"orders.csv",parse_dates=["date"])
        e=pd.read_csv(folder/"equity_curve.csv",parse_dates=["date"])
        assert (t.signal_date>=first).all() and (o.date>first).all()
        assert e.date.iloc[0]==start and e.net_equity.iloc[0]==1 and e.active_pairs.iloc[0]==0
        m.update(ledger_metrics(folder));m.update(strategy=name,expiry=expiry)
        rows.append(m)
        pd.DataFrame(rows).to_csv(ROOT/"ungated_comparison.csv",index=False)
    write_reference_manifest()
    print(pd.DataFrame(rows)[["strategy","trade_count","total_return","sharpe_ratio","maximum_drawdown"]].to_string(index=False),flush=True)


if __name__=="__main__":
    main()
