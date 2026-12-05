"""Three-variable Bayesian SVAR with an independent normal/IW Gibbs sampler."""
import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.linalg import cho_solve, solve_triangular
from scipy.stats import invwishart
from threadpoolctl import threadpool_limits
import arviz as az

ROOT=Path(__file__).resolve().parents[1]
def setup():
    data=pd.read_csv(ROOT/"data/macrodata.csv")
    data=data[(data.year>=1960)&(data.year<=2007)].copy()
    data["quarter_label"]=data.year.astype(int).astype(str)+"Q"+data.quarter.astype(int).astype(str)
    assert len(data)==192 and not data.isna().any().any()
    assert list(pd.PeriodIndex(data.quarter_label,freq="Q"))==list(pd.period_range("1960Q1","2007Q4",freq="Q"))
    original=np.column_stack([100*np.log(data.realgdp),100*np.log(data.cpi),data.tbilrate])
    mean=original.mean(0);scale=original.std(0,ddof=1)
    z=(original-mean)/scale
    p=2;m=3
    x=np.column_stack([np.ones(len(z)-p)]+[z[p-l:len(z)-l] for l in range(1,p+1)])
    y=z[p:]; k=x.shape[1]
    b0=np.zeros((k,m))
    for j in range(m):b0[1+j,j]=1
    variance=np.full((k,m),100.)
    for lag in range(1,p+1):
        for j in range(m):
            for pred in range(m):
                variance[1+(lag-1)*m+pred,j]=(.2/lag)**2*(1 if pred==j else .5**2)
    return data,original,mean,scale,x,y,b0,variance,p

def gibbs(x,y,b0,variance,seed,start_scale,draws=3000,burn=1000):
    rng=np.random.default_rng(seed);m=y.shape[1];k=x.shape[1]
    prec=1/variance.flatten(order="F");prior_mean=b0.flatten(order="F")
    xtx=x.T@x;xty=x.T@y
    s=np.eye(m)*start_scale
    bs=[];ss=[]
    for it in range(draws+burn):
        inverse=np.linalg.inv(s)
        precision=np.kron(inverse,xtx)+np.diag(prec)
        chol=np.linalg.cholesky(precision)
        rhs=(xty@inverse).flatten(order="F")+prec*prior_mean
        mu=cho_solve((chol,True),rhs,check_finite=False)
        b=(mu+solve_triangular(chol.T,rng.standard_normal(k*m),lower=False,check_finite=False)).reshape(k,m,order="F")
        residual=y-x@b
        # Coefficient prior is independent of Sigma: df does not add k.
        s=invwishart.rvs(df=len(y)+m+2,scale=.1*np.eye(m)+residual.T@residual,random_state=rng)
        if it>=burn:bs.append(b);ss.append(s)
    return np.array(bs),np.array(ss)

def impulse(b,s,scale,p,order=(0,1,2),horizon=16):
    ordered=s[np.ix_(order,order)]
    impact_ordered=np.linalg.cholesky(ordered)[:,list(order).index(2)]
    impact=np.empty(3);impact[list(order)]=impact_ordered
    impact*=.25/(impact[2]*scale[2])
    a=np.array([b[1+l*3:1+(l+1)*3].T for l in range(p)])
    responses=np.zeros((horizon+1,3));responses[0]=impact
    for h in range(1,horizon+1):
        for l in range(1,min(h,p)+1):responses[h]+=a[l-1]@responses[h-l]
    companion=np.vstack([np.hstack(a),np.hstack([np.eye(3*(p-1)),np.zeros((3*(p-1),3))])])
    radius=np.max(np.abs(np.linalg.eigvals(companion)))
    return responses*scale,radius

def main():
    data,original,mean,scale,x,y,b0,variance,p=setup()
    out=ROOT/"results";out.mkdir(exist_ok=True)
    chains=[];covs=[]
    with threadpool_limits(limits=1):
        for c in range(4):
            b,s=gibbs(x,y,b0,variance,seed=640011+c,start_scale=[.1,.5,1,2][c])
            chains.append(b);covs.append(s)
            print("Completed chain",c+1,flush=True)
    b=np.array(chains);s=np.array(covs)
    names=[f"B_row{i}_equation{j}" for i in range(b.shape[2]) for j in range(3)]
    theta=b.reshape(4,3000,-1)
    upper=np.triu_indices(3)
    theta=np.concatenate([theta,s[:,:,upper[0],upper[1]]],axis=2)
    names += [f"Sigma_{i}_{j}" for i,j in zip(*upper)]
    dataset=az.from_dict({"posterior":{"theta":theta}})
    rh=np.asarray(az.rhat(dataset,method="rank").theta)
    bulk=np.asarray(az.ess(dataset,method="bulk").theta)
    tail=np.asarray(az.ess(dataset,method="tail").theta)
    pd.DataFrame({"parameter":names,"rhat":rh,"bulk_ess":bulk,"tail_ess":tail}).to_csv(out/"mcmc_diagnostics.csv",index=False)
    irfs=[];alt=[];radii=[]
    for bi,si in zip(b.reshape(-1,*b.shape[2:]),s.reshape(-1,3,3)):
        r,rad=impulse(bi,si,scale,p);irfs.append(r);radii.append(rad)
        alt.append(impulse(bi,si,scale,p,order=(2,0,1))[0])
    irfs=np.array(irfs);alt=np.array(alt)
    def summarize(samples,name):
        q=np.quantile(samples,[.05,.5,.95],axis=0)
        table=[{"quarter":h,"variable":v,"lower90":q[0,h,j],"median":q[1,h,j],"upper90":q[2,h,j]}
               for h in range(17) for j,v in enumerate(["real_gdp_log_percent","cpi_log_percent","short_rate_pp"])]
        pd.DataFrame(table).to_csv(out/name,index=False)
        return q
    q=summarize(irfs,"impulse_responses.csv")
    summarize(alt,"rate_first_sensitivity.csv")
    np.savez_compressed(out/"posterior_draws.npz",B=b,Sigma=s,scale=scale,mean=mean,
                        irf=irfs,irf_rate_first=alt,prior_mean=b0,prior_variance=variance)
    data.to_csv(out/"estimation_data.csv",index=False)
    summary={"data_start":"1960Q1","data_end":"2007Q4","raw_quarters":len(data),"estimation_quarters":len(y),
       "lags":p,"variables":["100 log real GDP","100 log CPI","3-month Treasury bill rate (%)"],
       "identification":"Recursive GDP, CPI, short rate; shock normalized to +0.25 pp in short rate.",
       "prior":"Independent Minnesota-style normal coefficients and inverse-Wishart covariance.",
       "chains":4,"warmup_per_chain":1000,"retained_per_chain":3000,"parameters_monitored":theta.shape[2],
       "max_rank_rhat":float(rh.max()),"min_bulk_ess":float(bulk.min()),"min_tail_ess":float(tail.min()),
       "stable_posterior_share":float(np.mean(np.array(radii)<1)),"unstable_draws_discarded":False,
       "data_sha256":hashlib.sha256((ROOT/"data/macrodata.csv").read_bytes()).hexdigest(),
       "horizon_4":dict(zip(["gdp","cpi","rate"],q[:,4,:].T.tolist())),
       "horizon_8":dict(zip(["gdp","cpi","rate"],q[:,8,:].T.tolist())),
       "numpy":np.__version__,"arviz":az.__version__}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2),flush=True)
    assert np.isfinite(irfs).all() and np.allclose(irfs[:,0,2],.25)
    assert rh.max()<1.01 and bulk.min()>400 and tail.min()>400,"Convergence needs further work."
if __name__=="__main__":main()
