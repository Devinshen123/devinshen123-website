"""Rebuild this article from saved analysis results."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def front(title,description,category):
    return f'''---
title: "{title}"
description: "{description}"
author: "Defang Shen"
date: 2026-12-05
categories: [{category}]
draft: false
image: figures/model-errors.png
resources:
  - README.md
  - results/*.csv
  - replication-package.zip
format:
  html:
    toc: false
    embed-resources: false
---

'''

def write10():
    root=ROOT
    m=pd.read_csv(root/"results/test_metrics.csv").set_index("model")
    s=json.loads((root/"results/summary.json").read_text())
    f=lambda k:f"{m.loc[k,'mae']:.1f}"
    reduction=100*(1-m.loc["forest","mae"]/m.loc["hour_weekday_mean","mae"])
    body=f"""A bike-sharing operator expects the morning commute to be busy. But how useful is the usual number of rentals for that hour and day of the week? I tested whether a model using calendar information and observed weather could improve that estimate for Washington, D.C.'s Capital Bikeshare.

The comparison concerns total rentals across the system in each recorded hour. It does not predict which station will run out of bikes. Weather is measured during the hour, so this is a conditional demand-estimation exercise. Deploying it before the hour would require weather forecasts and a separate check of their accuracy.

## Learn from earlier hours

The [UCI Bike Sharing dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset), contributed by Hadi Fanaee-T, contains 17,379 hourly observations from 2011 and 2012. The outcome is the number of rentals. I used hour, weekday, month, holidays and working-day status, plus temperature, humidity, wind speed, weather category and a calendar trend.

Two columns, registered and casual rentals, add up exactly to the outcome. Including them would reveal the answer to the model, so I excluded both. I also found 165 hourly slots absent from the full two-year calendar. I left those slots unfilled and evaluated only recorded hours, rather than inventing zero demand.

Randomly mixing early and late observations would make the exercise less like estimating future demand. Instead, I fitted candidate models on data before April 2012 and compared them on April through June. July through December stayed untouched until the final evaluation.

The algorithms were a random forest, which averages many decision trees, and gradient boosting, which builds trees sequentially to correct errors. I tried four settings for each, varying leaf size and tree depth for the forest, and learning rate and leaf count for boosting. Validation mean absolute error selected the forest before I opened the test results. Both selected models were then refitted on all 13,003 pre-July observations.

## How much did the errors shrink?

![Mean absolute errors on the same 4,376 recorded test hours. The model was chosen on an earlier validation period.](figures/model-errors.png){{#fig-errors fig-alt="Errors are 177.4 rentals for the training mean, 107.4 for the same-hour weekday average, 54.7 for random forest, and 64.5 for gradient boosting."}}

The calendar benchmark predicts the training average for the same hour and weekday. On the test period, it missed by {f('hour_weekday_mean')} rentals per hour on average. The random forest reduced that to {f('forest')}, a {reduction:.0f}% reduction. Boosting scored {f('boosting')}, while predicting one overall training average scored {f('training_mean')}.

Large misses still matter when allocating resources. Root mean squared error, which gives those misses more weight, was {m.loc['forest','rmse']:.1f} for the forest and {m.loc['boosting','rmse']:.1f} for boosting. Both measures favored the forest in this held-out period. An average error of roughly 55 rentals remains substantial, however, particularly if the system's busiest hours are the main operational concern.

The comparison does not isolate the value of weather alone. The forest also captures interactions, such as hour with working-day status, that an hour-weekday average may miss. A calendar-only forest would be needed to measure weather's incremental predictive contribution. A planner could use that additional comparison to decide whether collecting weather information is worth the effort.

## What information was the forest using?

![The five most influential inputs by permutation importance. Whiskers show variation across ten shuffles, not confidence intervals.](figures/importance.png){{#fig-importance fig-alt="Shuffling hour increases MAE by about 134 rentals; working-day status and temperature each increase it by about 30, followed by humidity and weekday."}}

To investigate the chosen model, I shuffled one test input at a time and measured how much its error increased. Hour was dominant: scrambling it added about 134 rentals to MAE. Working-day status and temperature each added roughly 30, and humidity added about 18.

These comparisons describe what this fitted forest uses. They do not estimate what changing temperature would cause, and correlated calendar inputs can share information. I did not use the importance results to retune the model on the test set.

For this task, I would keep the random forest: it won the validation comparison and delivered the smallest test errors. The result supports using calendar and weather information together for these recorded hours. It does not establish performance in another city, with forecast weather, or after rental habits change. Those are the next checks required before using its estimates to move bikes.

[Code and data](https://github.com/Devinshen123/devinshen123-website/tree/main/blog/posts/post10) · [Complete replication package](replication-package.zip) · [Methods and reproduction](README.md) · [Test results](results/test_metrics.csv) · [Importance estimates](results/permutation_importance.csv)
"""
    title="Can We Estimate Hourly Bike Rentals Better Than a Calendar Average?"
    (root/"index.qmd").write_text(front(title,"A temporal holdout compares two tree models with simple rental-demand benchmarks.","Machine learning, Urban transport")+body,encoding="utf-8")
    (root/"article.md").write_text("# "+title+"\n\n"+body,encoding="utf-8")

if __name__=="__main__":write10()
