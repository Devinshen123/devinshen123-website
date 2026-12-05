"""Temporal holdout experiment for hourly Capital Bikeshare counts."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.inspection import permutation_importance
import sklearn

ROOT=Path(__file__).resolve().parents[1]
def main():
    df=pd.read_csv(ROOT/"data/hour.csv",parse_dates=["dteday"])
    assert len(df)==17379 and not df.isna().any().any()
    assert not df.duplicated(["dteday","hr"]).any()
    assert (df.casual+df.registered==df.cnt).all()
    df["trend_days"]=(df.dteday-pd.Timestamp("2011-01-01")).dt.days
    cats=["hr","weekday","mnth","weathersit","holiday","workingday"]
    numeric=["temp","hum","windspeed","trend_days"]
    features=cats+numeric
    early=df[df.dteday<"2012-04-01"]
    val=df[(df.dteday>="2012-04-01")&(df.dteday<"2012-07-01")]
    train=df[df.dteday<"2012-07-01"]
    test=df[df.dteday>="2012-07-01"]
    assert early.dteday.max()<val.dteday.min() and train.dteday.max()<test.dteday.min()
    def pipeline(kind,params):
        prep=ColumnTransformer([("category",OneHotEncoder(handle_unknown="ignore",sparse_output=False),cats),
                                ("continuous","passthrough",numeric)])
        if kind=="forest":
            model=RandomForestRegressor(n_estimators=250,random_state=20261205,n_jobs=4,**params)
        else:
            model=HistGradientBoostingRegressor(max_iter=250,early_stopping=False,
                      random_state=20261205,**params)
        return make_pipeline(prep,model)
    configs={"forest":[{"max_depth":d,"min_samples_leaf":l} for d in [12,None] for l in [2,5]],
             "boosting":[{"max_leaf_nodes":l,"learning_rate":r} for l in [15,31] for r in [.05,.1]]}
    trials=[];best={}
    for kind,grid in configs.items():
        for params in grid:
            m=pipeline(kind,params).fit(early[features],early.cnt)
            p=m.predict(val[features])
            trials.append({"model":kind,"params":json.dumps(params,sort_keys=True),
                           "validation_mae":mean_absolute_error(val.cnt,p),
                           "validation_rmse":root_mean_squared_error(val.cnt,p)})
        result=min((r for r in trials if r["model"]==kind),key=lambda r:r["validation_mae"])
        best[kind]=json.loads(result["params"])
    selected=min(trials,key=lambda r:r["validation_mae"])["model"]
    pred=pd.DataFrame({"date":test.dteday.dt.strftime("%Y-%m-%d"),"hour":test.hr,
                       "actual":test.cnt}).reset_index(drop=True)
    pred["training_mean"]=float(train.cnt.mean())
    # The same-hour/day-of-week benchmark uses only pre-July outcomes.
    by_hour=train.groupby(["hr","weekday"]).cnt.mean().to_dict()
    pred["hour_weekday_mean"]=[by_hour.get((r.hr,r.weekday),train.cnt.mean()) for r in test.itertuples()]
    fits={}
    for kind in configs:
        fits[kind]=pipeline(kind,best[kind]).fit(train[features],train.cnt)
        pred[kind]=fits[kind].predict(test[features])
    metrics=[]
    for col in ["training_mean","hour_weekday_mean","forest","boosting"]:
        metrics.append({"model":col,"n":len(test),"mae":mean_absolute_error(pred.actual,pred[col]),
                        "rmse":root_mean_squared_error(pred.actual,pred[col]),
                        "chosen_before_test":col==selected})
    importance=permutation_importance(fits[selected],test[features],test.cnt,
                 scoring="neg_mean_absolute_error",n_repeats=10,random_state=405,n_jobs=1)
    imp=pd.DataFrame({"feature":features,"mae_increase":importance.importances_mean,
                      "repeat_sd":importance.importances_std}).sort_values("mae_increase",ascending=False)
    out=ROOT/"results";out.mkdir(exist_ok=True)
    pd.DataFrame(trials).to_csv(out/"validation_trials.csv",index=False)
    pd.DataFrame(metrics).to_csv(out/"test_metrics.csv",index=False)
    pred.to_csv(out/"test_predictions.csv",index=False)
    imp.to_csv(out/"permutation_importance.csv",index=False)
    # Check unrecorded hours rather than filling them with invented zero rentals.
    timestamps=df.dteday+pd.to_timedelta(df.hr,unit="h")
    complete=pd.date_range(timestamps.min(),timestamps.max(),freq="h")
    missing=complete.difference(pd.DatetimeIndex(timestamps))
    pd.DataFrame({"unrecorded_hour":missing}).to_csv(out/"unrecorded_hours.csv",index=False)
    audit={"selected_model":selected,"selected_hyperparameters":best,"features":features,
           "early_rows":len(early),"validation_rows":len(val),"final_training_rows":len(train),
           "test_rows":len(test),"test_start":str(test.dteday.min().date()),"test_end":str(test.dteday.max().date()),
           "missing_hour_slots":len(missing),"data_sha256":hashlib.sha256((ROOT/"data/hour.csv").read_bytes()).hexdigest(),
           "sklearn":sklearn.__version__,"observed_weather_not_a_forecast":True,
           "excluded_target_components":["casual","registered"],"selection_metric":"validation MAE"}
    (out/"summary.json").write_text(json.dumps(audit,indent=2)+"\n")
    print(json.dumps(audit,indent=2),flush=True)
    print(pd.DataFrame(metrics).to_string(index=False),flush=True)
    print(imp.to_string(index=False),flush=True)
if __name__=="__main__":main()
