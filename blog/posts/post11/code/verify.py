"""Independent checks on posterior IRFs, priors and saved MCMC summaries."""
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import block_diag
ROOT=Path(__file__).resolve().parents[1]
def main():
    raw=pd.read_csv(ROOT/"data/macrodata.csv")
    data=pd.read_csv(ROOT/"results/estimation_data.csv")
    summary=json.loads((ROOT/"results/summary.json").read_text())
    assert len(data)==192 and len(raw)==203
    assert hashlib.sha256((ROOT/"data/macrodata.csv").read_bytes()).hexdigest()==summary["data_sha256"]
    draws=np.load(ROOT/"results/posterior_draws.npz")
    B,S,scale=draws["B"],draws["Sigma"],draws["scale"]
    assert B.shape==(4,3000,7,3) and S.shape==(4,3000,3,3)
    assert np.all(np.linalg.eigvalsh(S)>0) and np.isfinite(B).all()
    # Companion powers provide an independent representation of the recursion.
    sample=np.random.default_rng(8).choice(12000,size=150,replace=False)
    flatb=B.reshape(-1,7,3);flats=S.reshape(-1,3,3)
    for index in sample:
        b=flatb[index];s=flats[index]
        a=np.hstack([b[1:4].T,b[4:7].T])
        C=np.vstack([a,np.hstack([np.eye(3),np.zeros((3,3))])])
        P=np.linalg.cholesky(s)
        assert np.allclose(P@P.T,s)
        impact=P[:,2]*(.25/(P[2,2]*scale[2]))
        full=np.r_[impact,[0.,0.,0.]]
        for h in range(17):
            check=(np.linalg.matrix_power(C,h)@full)[:3]*scale
            assert np.allclose(check,draws["irf"][index,h],atol=1e-10)
    assert np.allclose(draws["irf"][:,0,:2],0) and np.allclose(draws["irf"][:,0,2],.25)
    for name,array in [("impulse_responses.csv","irf"),("rate_first_sensitivity.csv","irf_rate_first")]:
        expected=np.quantile(draws[array],[.05,.5,.95],axis=0)
        table=pd.read_csv(ROOT/"results"/name)
        for j,var in enumerate(["real_gdp_log_percent","cpi_log_percent","short_rate_pp"]):
            actual=table[table.variable==var][["lower90","median","upper90"]].to_numpy().T
            assert np.allclose(actual,expected[:,:,j])
    diagnostics=pd.read_csv(ROOT/"results/mcmc_diagnostics.csv")
    assert len(diagnostics)==27 and diagnostics.rhat.max()<1.01
    assert diagnostics.bulk_ess.min()>400 and diagnostics.tail_ess.min()>400
    assert np.isclose(diagnostics.rhat.max(),summary["max_rank_rhat"])
    # Reconstruct a conditional coefficient precision in the saved parameterization.
    y0=np.c_[100*np.log(data.realgdp),100*np.log(data.cpi),data.tbilrate]
    z=(y0-y0.mean(0))/y0.std(0,ddof=1)
    x=np.c_[np.ones(190),z[1:-1],z[:-2]];y=z[2:]
    s=flats[0];W=np.linalg.inv(s)
    var=draws["prior_variance"].flatten(order="F")
    precision=np.kron(W,x.T@x)+np.diag(1/var)
    mean=np.linalg.solve(precision,(x.T@y@W).flatten(order="F")+draws["prior_mean"].flatten(order="F")/var)
    assert np.all(np.linalg.eigvalsh(precision)>0) and np.isfinite(mean).all()
    result={"posterior_draws":12000,"companion_power_irf_spot_checks":150,
            "all_quantiles_impact_normalization_data_hash_and_diagnostics":"passed",
            "identified_shock":"Treasury short-rate innovation; not an observed Fed policy surprise"}
    (ROOT/"results/checks.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
if __name__=="__main__":main()
