"""Render posterior responses, credible bands and representative chain traces."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"svg.fonttype":"none"})
def save(f,name):
    for ext in ["png","svg"]:f.savefig(ROOT/"figures"/f"{name}.{ext}",dpi=180,facecolor="white")
    plt.close(f)
def main():
    table=pd.read_csv(ROOT/"results/impulse_responses.csv")
    fig,axes=plt.subplots(1,3,figsize=(10,3.8))
    fig.subplots_adjust(left=.075,right=.975,top=.73,bottom=.20,wspace=.38)
    labels=[("real_gdp_log_percent","Real GDP","Log-percent deviation"),
            ("cpi_log_percent","Consumer price level","Log-percent deviation"),
            ("short_rate_pp","3-month Treasury rate","Percentage-point deviation")]
    for ax,(var,title,ylabel) in zip(axes,labels):
        t=table[table.variable==var]
        ax.fill_between(t.quarter,t.lower90,t.upper90,color="#889fc3",alpha=.35,label="90% credible interval")
        ax.plot(t.quarter,t["median"],color="#2e507f",lw=2,label="Posterior median")
        ax.axhline(0,color="#555",lw=.8,ls="--")
        ax.set_title(title,fontsize=12);ax.set_xlabel("Quarters after shock");ax.set_ylabel(ylabel)
        ax.set_xticks([0,4,8,12,16]);ax.spines[["top","right"]].set_visible(False)
    fig.text(.075,.93,"A surprise +0.25 percentage point rise in the short rate",fontsize=16,weight="bold")
    fig.text(.075,.84,"Recursive order: GDP, CPI, rate  |  1960Q1-2007Q4  |  12,000 posterior draws",
             fontsize=10,color="#555")
    fig.text(.075,.055,"Shaded bands are pointwise posterior intervals. All draws retained; they are not forecast bands.",fontsize=9,color="#555")
    save(fig,"responses")
    draws=np.load(ROOT/"results/posterior_draws.npz")
    fig,axes=plt.subplots(2,1,figsize=(8.5,4.8),sharex=True)
    fig.subplots_adjust(left=.14,right=.97,top=.75,bottom=.14,hspace=.28)
    for chain,col in enumerate(["#174d7c","#d07b22","#218f82","#a44975"]):
        axes[0].plot(draws["B"][chain,:,3,2],color=col,alpha=.6,lw=.45,label=f"Chain {chain+1}")
        axes[1].plot(draws["Sigma"][chain,:,2,2],color=col,alpha=.6,lw=.45)
    axes[0].set_ylabel("Rate's first own lag")
    axes[1].set_ylabel("Rate residual variance\n(standardized units)")
    axes[1].set_xlabel("Retained Gibbs iteration after 1,000 warm-up draws")
    for ax in axes:ax.spines[["top","right"]].set_visible(False)
    fig.text(.14,.94,"Four chains explore the same posterior region",fontsize=16,weight="bold")
    axes[0].legend(loc="lower left",bbox_to_anchor=(-.01,1.06),ncol=4,frameon=False)
    save(fig,"chain-traces")
if __name__=="__main__":main()
