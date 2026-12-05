"""Independent arithmetic and split checks, without calling analysis helpers."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def main():
    raw=pd.read_csv(ROOT/"data/hour.csv",parse_dates=["dteday"])
    summary=json.loads((ROOT/"results/summary.json").read_text())
    assert hashlib.sha256((ROOT/"data/hour.csv").read_bytes()).hexdigest()==summary["data_sha256"]
    pred=pd.read_csv(ROOT/"results/test_predictions.csv")
    test=raw[raw.dteday>=pd.Timestamp("2012-07-01")]
    train=raw[raw.dteday<pd.Timestamp("2012-07-01")]
    assert len(test)==len(pred)==4376
    assert np.array_equal(test.cnt,pred.actual) and np.array_equal(test.hr,pred.hour)
    assert list(test.dteday.dt.strftime("%Y-%m-%d"))==list(pred.date)
    assert np.allclose(pred.training_mean,train.cnt.mean())
    group=train.groupby(["hr","weekday"]).cnt.mean()
    assert np.allclose(pred.hour_weekday_mean,[group.loc[(r.hr,r.weekday)] for r in test.itertuples()])
    for r in pd.read_csv(ROOT/"results/test_metrics.csv").itertuples():
        e=pred[r.model]-pred.actual
        assert np.isclose(np.abs(e).mean(),r.mae) and np.isclose(np.sqrt((e**2).mean()),r.rmse)
    trials=pd.read_csv(ROOT/"results/validation_trials.csv")
    assert summary["selected_model"]==trials.loc[trials.validation_mae.idxmin(),"model"]
    assert len(trials)==8 and not set(summary["features"])&{"cnt","casual","registered","instant"}
    assert len(train)==summary["final_training_rows"]
    full=pd.date_range("2011-01-01","2012-12-31 23:00",freq="h")
    found=pd.DatetimeIndex(raw.dteday+pd.to_timedelta(raw.hr,unit="h"))
    assert len(full.difference(found))==summary["missing_hour_slots"]==165
    result={"split_baselines_sample_counts_metrics_selection_and_data_hash":"passed",
            "test_rows":len(test),"unrecorded_hours_not_imputed":165}
    (ROOT/"results/checks.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
if __name__=="__main__":main()
