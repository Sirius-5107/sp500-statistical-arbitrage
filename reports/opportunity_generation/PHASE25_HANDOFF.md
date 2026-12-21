# Phase 2.5 handoff

Status: Dec 21, 2026. Windows environment reconnected; Q1 qualification and E1 entry-threshold economic comparisons completed. The local branch is `research/opportunity-generation`; the frozen local branch is `frozen-control-v2` (389ed70). Research branch was published to GitHub in ec2a82afe994b8ecb5c047c8abe303f850362bdd; upstream history preserved. Do not commit raw or generated market data.

- Q1: FDR10 144 trades / -0.2946%; FDR20 257 / -5.5680%; raw p05 1,321 / -43.6288%. User chose to retain raw-p as negative control and prioritize selection quality, not rescue the broad arm by optimization.
- E1: 1.5 sigma 183 trades / -3.7380%; 2.0 sigma 144 / -0.2946%; 2.5 sigma 102 / -1.7957%.
- Source and ledgers: `scripts/run_opportunity_qualification.py`, `scripts/run_opportunity_entry.py`, and `data/results/opportunity_generation/{qualification_v1,entry_v1}/`.
- Reports: `reports/opportunity_generation/PHASE25_QUALIFICATION_RESULTS.md`, `reports/opportunity_generation/PHASE25_ENTRY_RESULTS.md`. Both control reproductions exact; 11 tests pass after entry-threshold parametrization. Q1 accounting checks and E1 invariant checks pass. Q1 manifest records its engine before entry-threshold parametrization; defaults remain unchanged as E1 exact control reproduction confirms.
- Candidate cap read-only audit: caps 10/20/30/50 test 31,274/59,672/85,727/133,300 pair-months and qualify 178/275/326/356, respectively; active selection months 78/103/95/99. C1 completed: cap 10/20/30/50 generated 95/144/157/159 trades and -2.11%/-0.29%/+5.00%/-8.04% net. Cap 30 gains concentrate in 2008-2012; no control replacement. All four simulations pass invariant checks and cap 20 reproduces the control. See PHASE25_CAP_RESULTS.md.
- F1 completed: 126/252/504-session windows, 100/200/400 minimum overlap, common 2002-01-31 cash start. 104/142/141 trades, +0.5066%/-1.1012%/-6.0666% net. 13 tests pass. 504 qualifies more but only 31.6% of qualified pair-months trigger a valid first touch. See PHASE25_FORMATION_RESULTS.md. Other planned hypotheses: direction rule, expiry, continuous ranking, correlation-only, then limited combinations. No regime model fitting yet. Current-constituent/survivorship bias and post-baseline exploration remain limitations.


