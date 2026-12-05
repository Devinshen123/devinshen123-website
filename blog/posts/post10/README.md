# Blog Post 10: estimating hourly bike demand

English article: index.qmd / article.md (editable); the rendered website is under docs/blog/posts/post10. Article by Defang Shen. [Published article](https://devinshen123.github.io/devinshen123-website/blog/posts/post10/). Course submission is separate from website publication.

## Reproduce

Install Python 3.14, then from this folder:

```
python -m pip install -r requirements.txt
python code/analyze.py
python code/verify.py
python code/figures.py
```

The frozen input is already included. All analysis scripts locate data relative to their own folder. To regenerate article prose from recalculated numbers, use the included code/write_article.py. Render with Quarto: `quarto render index.qmd --to html`. The website uses linked figure files; keep figures/ beside a locally rendered HTML page. Local CSV and README links require the complete extracted folder.

## Data and attribution

Hadi Fanaee-T, *Bike Sharing*, UCI Machine Learning Repository, DOI [10.24432/C5W894](https://doi.org/10.24432/C5W894). [UCI source](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset). Dataset describes Capital Bikeshare, Washington, D.C., 2011-2012. The UCI catalog lists CC BY 4.0; retain this attribution when sharing. Associated work: Fanaee-T and Gama, *Event labeling combining ensemble detectors and background knowledge*, DOI 10.1007/s13748-013-0040-3.

data/hour.csv is the original hourly input, 17,379 observations. Readme.txt describes units and sources. Source URL, retrieval time and archive hash are in data/bike-source.json. No raw data edits or missing-hour filling were performed. The 165 absent date/hour combinations are listed in results/unrecorded_hours.csv; they are unrecorded hours, not known zero-demand records. Numbers concern total system rentals, not station availability. Temperature is normalized by 41 Celsius, humidity by 100 and wind speed by 67 as documented by the provider. The analysis uses these original scales.

## Temporal design

- Early fitting: before April 1, 2012, 10,821 hours.
- Hyperparameter validation: April 1-June 30, 2012, 2,182 hours.
- Final refit: all observations before July 1, 2012, 13,003 hours.
- Final test: July 1-December 31, 2012, 4,376 hours, identical across models.
- Select both model settings and the preferred algorithm by validation MAE, before seeing test results. Four settings per algorithm; no repeated test-driven search.
- Random forest: 250 trees; depth 12 or unlimited; minimum leaf count 2 or 5. HistGradientBoostingRegressor: 250 iterations; 15 or 31 leaves; learning rate .05 or .1; automatic early stopping disabled.
- Categorical inputs: hour, weekday, month, weather category, holiday and working-day status. One-hot encoder fits only on training rows and ignores unknown categories. Continuous inputs: normalized temperature, humidity, wind speed and days since January 1, 2011.
- Exclude cnt (outcome), registered and casual (they sum to cnt), record ID, year and redundant apparent temperature. No outcome lags are used.
- Benchmarks: fixed training mean and training mean for the same hour/weekday pair. All test baselines are computed from pre-July data only.
- MAE measures average absolute error in rentals/hour; RMSE penalizes larger errors. Test permutation importance is an explanation after selection, not another tuning criterion. Ten repeated shuffles per original input; repeat SD is not a confidence interval. Calendar inputs are correlated, so importances are not causal shares.
- Observed hourly weather is supplied with the outcome data. This is conditional estimation, not an evaluated advance forecast. These models do not identify weather's separate contribution relative to a calendar-only forest. Trend cannot extrapolate outside the training range in a tree model.

Results, chosen settings, hashes, versions and split counts are saved in results/. code/verify.py independently recalculates baselines and errors from source rows and checks the time boundary, target-component exclusion, selection and absent hours. Figures and article were reviewed locally.


## Release verification

Both analyses were rerun from an extracted review package and passed independent checks. Saved CSVs match the original runs within floating-point tolerance 1e-12. Publication checks are recorded in the release verification report. The downloadable ZIP includes frozen inputs, code, figures and results. Render the article separately with Quarto.
