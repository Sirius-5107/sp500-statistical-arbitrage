"""Phase 4.1: fit rolling train-only regimes; emit causal test-date gates."""
from __future__ import annotations
import os
for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[var]="1"
from pathlib import Path
import sys
import json
import warnings
import importlib.metadata as md

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from hmmlearn.hmm import GaussianHMM
from threadpoolctl import threadpool_limits

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.freeze_phase4_strategies import ROOT,FEATURES,FEATURE_NAMES,sha

OUTPUT=ROOT/"models"
SEEDS=tuple(range(5107,5112))
FLOOR=1e-3
TOL=1e-3


class FlooredGaussianHMM(GaussianHMM):
    """hmmlearn min_covar floors initialization, not every diagonal M-step."""
    def _do_mstep(self, stats):
        super()._do_mstep(stats)
        self._covars_=np.maximum(self._covars_,self.min_covar)


def folds(features):
    """Each slice uses historical calendar-year boundaries, no random splitting."""
    for test_year in range(2007,2027):
        start=test_year-6
        train=features.loc[features.index.year>=start]
        train=train.loc[train.index.year<=test_year-2]
        validation=features.loc[features.index.year==test_year-1]
        test=features.loc[features.index.year==test_year]
        if any(x.empty for x in (train,validation,test)):
            raise ValueError(f"Empty fold {test_year}")
        yield test_year,train,validation,test


def stress_state(centers):
    centers=np.asarray(centers,float)
    scores=centers@np.array([-1.,1.,1.,1.])/4
    # Higher stress then higher volatility then smaller numeric state ID.
    winner=sorted(range(3),key=lambda i:(-scores[i],-centers[i,1],i))[0]
    return int(winner),scores


def log_prob(values):
    values=np.asarray(values,float)
    if not np.isfinite(values).all() or (values<0).any():
        raise ValueError("Invalid probabilities")
    with np.errstate(divide="ignore"):
        return np.log(values)


def forward_filter(x,startprob,transmat,means,variances,previous=None):
    """Filtered posterior P(state_t | observations through t), not smoothing."""
    x=np.asarray(x,float); means=np.asarray(means,float);variances=np.asarray(variances,float)
    if not np.isfinite(x).all() or not np.isfinite(means).all() or not np.isfinite(variances).all() or (variances<=0).any():
        raise ValueError("Nonfinite or nonpositive Gaussian inputs")
    if not np.allclose(np.sum(transmat,axis=1),1) or not np.isclose(np.sum(startprob),1):
        raise ValueError("Invalid stochastic parameters")
    log_trans=log_prob(transmat)
    lp=log_prob(startprob) if previous is None else log_prob(previous)
    if previous is not None:
        lp=logsumexp(lp[:,None]+log_trans,axis=0)
    emission=-.5*(np.log(2*np.pi*variances).sum(axis=1)[None,:]+
                  ((x[:,None,:]-means[None,:,:])**2/variances[None,:,:]).sum(axis=2))
    p=np.empty((len(x),len(means)));ll=0.
    for i,e in enumerate(emission):
        if i:
            lp=logsumexp(lp[:,None]+log_trans,axis=0)
        lp=lp+e
        norm=logsumexp(lp)
        if not np.isfinite(norm):
            raise ValueError("Forward likelihood nonfinite")
        lp-=norm;ll+=norm;p[i]=np.exp(lp)
    return p,ll


def hmm_parameters(model):
    return (model.startprob_,model.transmat_,model.means_,np.diagonal(model.covars_,axis1=1,axis2=2).copy())


def fit_hmm(x,year,attempts):
    successful=[]
    for seed in SEEDS:
        info={"test_year":year,"seed":seed,"accepted":False}
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                m=FlooredGaussianHMM(n_components=3,covariance_type="diag",min_covar=FLOOR,
                                     n_iter=500,tol=TOL,random_state=seed,implementation="log")
                m.fit(x)
            history=np.asarray(m.monitor_.history)
            delta=float(history[-1]-history[-2]) if len(history)>=2 else np.nan
            # hmmlearn's monitor also says converged at iteration cap or after
            # any decrease. Require actual tolerance and a finite likelihood.
            converged=bool(np.isfinite(delta) and abs(delta)<=TOL)
            params=hmm_parameters(m)
            p,ll=forward_filter(x,*params)
            native=float(m.score(x))
            if not np.isclose(native,ll,atol=1e-7,rtol=1e-10):
                raise ValueError("Independent forward likelihood mismatch")
            occupancy=np.bincount(p.argmax(axis=1),minlength=3)/len(x)
            info.update(iterations=int(m.monitor_.iter),monitor_claim=bool(m.monitor_.converged),
                        last_improvement=delta,actual_converged=converged,train_loglik=native,
                        min_variance=float(params[-1].min()),min_train_occupancy=float(occupancy.min()),
                        warnings="; ".join(str(w.message) for w in caught))
            if converged and np.isfinite(native) and occupancy.min()>=.01 and params[-1].min()>=FLOOR:
                info["accepted"]=True
                successful.append((native,seed,m))
            else:
                info["error"]="Convergence, variance floor or training occupancy check failed"
        except Exception as exc:
            info["error"]=str(exc)
        attempts.append(info)
        pd.DataFrame(attempts).to_csv(OUTPUT/"hmm_fit_attempts.csv",index=False)
    if not successful:
        raise RuntimeError(f"No valid predeclared HMM fit for test year {year}; see attempts")
    return max(successful,key=lambda item:(item[0],-item[1]))


def split_metadata(year,train,val,test):
    record={"test_year":year}
    for label,df in (("train",train),("validation",val),("test",test)):
        record.update({label+"_start":str(df.index[0].date()),label+"_end":str(df.index[-1].date()),label+"_n":len(df)})
    return record


def apply_models(train,validation,test,year,attempts):
    x=train.to_numpy(); v=validation.to_numpy(); t=test.to_numpy()
    thresholds=np.quantile(x[:,1],[1/3,2/3])
    scaler=StandardScaler().fit(x)
    xs,vs,ts=[scaler.transform(y) for y in (x,v,t)]
    km=KMeans(n_clusters=3,n_init=20,random_state=5107).fit(xs)
    kstress,ks=stress_state(km.cluster_centers_)
    ll,seed,hmm=fit_hmm(xs,year,attempts)
    params=hmm_parameters(hmm)
    hstress,hs=stress_state(params[2])
    all_x=np.vstack([xs,vs,ts])
    hp,_=forward_filter(all_x,*params)
    tr,vlen=len(xs),len(vs)
    # Independent sequential carry and prefix checks on every fold; no smoothing.
    p_train,_=forward_filter(xs,*params)
    p_val,_=forward_filter(vs,*params,previous=p_train[-1])
    p_test,_=forward_filter(ts,*params,previous=p_val[-1])
    np.testing.assert_allclose(np.vstack([p_train,p_val,p_test]),hp,atol=1e-12)
    cut=max(1,len(ts)//2)
    prefix,_=forward_filter(ts[:cut],*params,previous=p_val[-1])
    np.testing.assert_allclose(prefix,p_test[:cut],atol=1e-12)
    perturb=ts.copy();perturb[cut:]+=100
    perturbed,_=forward_filter(perturb,*params,previous=p_val[-1])
    np.testing.assert_allclose(perturbed[:cut],p_test[:cut],atol=1e-12)
    all_raw=np.vstack([x,v,t])
    labels={"volatility":np.searchsorted(thresholds,all_raw[:,1],side="right"),
            "kmeans":km.predict(all_x),"hmm":hp.argmax(axis=1)}
    stress={"volatility":2,"kmeans":kstress,"hmm":hstress}
    meta=split_metadata(year,train,validation,test)
    diagnostics=[]
    for model,states in labels.items():
        for name,arr in (("train",states[:tr]),("validation",states[tr:tr+vlen]),("test",states[tr+vlen:])):
            for state in range(3):
                diagnostics.append({"test_year":year,"model":model,"split":name,"state":state,
                                    "n":int((arr==state).sum()),"fraction":float((arr==state).mean()),
                                    "stress_state":stress[model],"is_stress":state==stress[model]})
    gate=pd.DataFrame(index=test.index)
    gate["test_year"]=year
    for model,states in labels.items():
        gate[model+"_state"]=states[tr+vlen:]
        gate[model+"_allow"]=gate[model+"_state"]!=stress[model]
    for i in range(3):
        gate[f"hmm_p{i}"]=p_test[:,i]
    meta.update({"volatility_thresholds":thresholds.tolist(),
                 "scaler_mean":scaler.mean_.tolist(),"scaler_scale":scaler.scale_.tolist(),
                 "kmeans_centers":km.cluster_centers_.tolist(),"kmeans_stress_scores":ks.tolist(),"kmeans_stress_state":kstress,
                 "hmm_seed":seed,"hmm_train_loglik":ll,"hmm_startprob":params[0].tolist(),
                 "hmm_transition":params[1].tolist(),"hmm_means":params[2].tolist(),"hmm_variances":params[3].tolist(),
                 "hmm_stress_scores":hs.tolist(),"hmm_stress_state":hstress,"causal_checks_passed":True})
    return gate,diagnostics,meta


def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    frozen=json.loads((ROOT/"frozen_strategies.json").read_text())
    assert sha(FEATURES)==frozen["feature_sha256"]
    features=pd.read_parquet(FEATURES)[FEATURE_NAMES].dropna()
    assert features.index.is_monotonic_increasing and features.index.is_unique
    assert np.isfinite(features.to_numpy()).all()
    attempts=[];gates=[];diagnostics=[];models=[]
    with threadpool_limits(limits=1):
        for year,train,val,test in folds(features):
            if year==2007: assert len(train)==1238
            gate,diag,meta=apply_models(train,val,test,year,attempts)
            gates.append(gate);diagnostics.extend(diag);models.append(meta)
            (OUTPUT/"fold_parameters.json").write_text(json.dumps(models,indent=2))
            pd.DataFrame(diagnostics).to_csv(OUTPUT/"state_occupancy.csv",index=False)
            print(year,"HMM seed",meta["hmm_seed"],"test rows",len(gate),
                  "block fractions",*[round(1-gate[c].mean(),3) for c in ("volatility_allow","kmeans_allow","hmm_allow")],flush=True)
    all_gates=pd.concat(gates)
    expected=features.loc[frozen["first_test_signal"]:frozen["last_test_date"]].index
    assert all_gates.index.equals(expected) and len(all_gates)==4911 and all_gates.notna().all().all()
    assert np.allclose(all_gates[["hmm_p0","hmm_p1","hmm_p2"]].sum(axis=1),1)
    all_gates.to_parquet(OUTPUT/"test_gates.parquet")
    all_gates.to_csv(OUTPUT/"test_gates.csv",index_label="date")
    summary=pd.DataFrame([{"model":m,"test_days":len(all_gates),"blocked_days":int((~all_gates[m+"_allow"]).sum()),
                           "blocked_fraction":float((~all_gates[m+"_allow"]).mean())}
                          for m in ("volatility","kmeans","hmm")])
    summary.to_csv(OUTPUT/"gate_summary.csv",index=False)
    paths=[FEATURES,ROOT/"frozen_strategies.json",Path(__file__),OUTPUT/"fold_parameters.json",
           OUTPUT/"state_occupancy.csv",OUTPUT/"hmm_fit_attempts.csv",OUTPUT/"test_gates.parquet",OUTPUT/"gate_summary.csv"]
    (OUTPUT/"manifest.json").write_text(json.dumps({"hashes":{str(p):sha(p) for p in paths},
                                                   "versions":{p:md.version(p) for p in ("scikit-learn","hmmlearn","numpy","scipy","pandas")}},indent=2))
    print(summary.to_string(index=False),flush=True)


if __name__=="__main__":
    main()
