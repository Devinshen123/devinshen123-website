"""Generate static, downloadable article figures from saved estimates."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"svg.fonttype":"none"})
def save(f,name):
    for ext in ["png","svg"]:f.savefig(ROOT/"figures"/f"{name}.{ext}",dpi=180,facecolor="white")
    plt.close(f)
def main():
    scores=pd.read_csv(ROOT/"results/test_metrics.csv")
    fig,ax=plt.subplots(figsize=(8.6,3.7))
    fig.subplots_adjust(left=.30,right=.93,top=.75,bottom=.19)
    labels=["Training mean","Hour + weekday mean","Random forest","Gradient boosting"]
    colors=["#a5abb4","#a5abb4","#146a64","#a66b20"]
    ax.barh(labels,scores.mae,color=colors,height=.55);ax.invert_yaxis()
    ax.set_xlim(0,200)
    for y,x in enumerate(scores.mae):ax.text(x+2,y,f"{x:.1f}",va="center")
    ax.set_xlabel("Mean absolute error: rentals per recorded hour")
    ax.grid(axis="x",color="#e4e6ea");ax.set_axisbelow(True)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(length=0,pad=7)
    fig.text(.04,.92,"Weather-aware models improve on a calendar average",fontsize=16,weight="bold")
    fig.text(.04,.83,"Untouched test: July-December 2012, 4,376 recorded hours",fontsize=11,color="#555")
    save(fig,"model-errors")
    imp=pd.read_csv(ROOT/"results/permutation_importance.csv").head(5).iloc[::-1]
    names={"hr":"Hour of day","workingday":"Working day","temp":"Temperature","hum":"Humidity","weekday":"Day of week"}
    fig,ax=plt.subplots(figsize=(8.6,3.6))
    fig.subplots_adjust(left=.24,right=.94,top=.74,bottom=.19)
    ax.barh([names[k] for k in imp.feature],imp.mae_increase,color="#146a64",height=.55,
            xerr=imp.repeat_sd,capsize=3,error_kw={"elinewidth":1,"ecolor":"#273b40"})
    ax.set_xlabel("Increase in test MAE after shuffling one input")
    ax.set_xlim(0,150);ax.grid(axis="x",color="#e4e6ea");ax.set_axisbelow(True)
    ax.spines[["top","right","left"]].set_visible(False);ax.tick_params(length=0,pad=7)
    fig.text(.04,.92,"The rental clock matters more than any single weather input",fontsize=15,weight="bold")
    fig.text(.04,.83,"Random forest; average of 10 permutations, bars show repeat SD",fontsize=11,color="#555")
    save(fig,"importance")
if __name__=="__main__":main()
