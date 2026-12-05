# Blog Post 11: a Bayesian SVAR for a short-rate shock

Article by Defang Shen, with editable index.qmd / article.md, figures, complete input data and Gibbs posterior draws. [Published article](https://devinshen123.github.io/devinshen123-website/blog/posts/post11/). Website publication is separate from course submission.

## Reproduce

With Python 3.14:

```
python -m pip install -r requirements.txt
python code/analyze.py
python code/verify.py
python code/figures.py
```

No network or API key is required for analysis. Rebuild the article using code/write_article.py, then `quarto render index.qmd --to html`. HTML embeds figures and opens offline. Keep the folder intact to use local result-download links.

## Data

data/macrodata.csv is the 203-observation [statsmodels public-domain macrodata snapshot](https://www.statsmodels.org/stable/datasets/generated/macrodata.html), compiled by Skipper Seabold from FRED data collected December 15, 2009. It is not the latest FRED vintage. The analysis selects 1960Q1-2007Q4, 192 complete consecutive quarters; with two lags it estimates on 190 rows. The original candidate current-FRED download endpoints timed out; no fresh-vintage data were substituted or invented.

- realgdp: real GDP, billions of chained 2005 dollars, seasonally adjusted annual rate.
- cpi: end-of-quarter all-items urban CPI, 1982-84=100, seasonally adjusted.
- tbilrate: quarterly average of the monthly 3-month Treasury bill secondary-market rate, percent.

GDP and CPI enter as 100 log levels; the rate is in percentage points. All three columns are centered and scaled by sample means and standard deviations for estimation, then responses are mapped back to these units. Retrospective sample normalization is an estimation convenience, not a forecasting claim. Model log-level responses approximate percentage deviations, and concern the price level rather than the inflation rate. Source metadata and input checksum are in data/source.json.

## Model and posterior

Let Y = X B + E, with Gaussian rows of E having covariance Sigma. X has an intercept and two lags of the three variables, ordered GDP, CPI, Treasury rate. There is no deterministic time trend.

Priors in standardized units:

- Coefficients have an independent multivariate normal prior. Each equation's own first lag has mean 1; every other coefficient has mean 0.
- Intercept variance is 100. A coefficient for lag l has variance (.2/l)^2 for the equation's own variable, and (.2/l)^2 × .5^2 for a cross-variable lag.
- Sigma has an inverse-Wishart prior with degrees of freedom 5 and scale .1 I. This covariance prior is independent of the coefficient prior.

Vectorize B column-major. Let V0 be the diagonal coefficient prior variance, b0 its mean. The Gibbs conditional coefficient precision is:

```
P = kron(inv(Sigma), X'X) + inv(V0)
mu = inv(P) [vec(X'Y inv(Sigma)) + inv(V0)b0]
vec(B) | Sigma,Y ~ Normal(mu, inv(P))
Sigma | B,Y ~ InverseWishart(5+T, .1 I + (Y-XB)'(Y-XB))
```

Draw the normal using a Cholesky factor of the precision. Because B's prior is independent of Sigma, the covariance conditional's degrees of freedom do not add the number of regressors. Four chains use seeds 640011-640014 and covariance starting scales .1, .5, 1 and 2. Retain 3,000 draws after 1,000 warm-up draws per chain, without thinning. This is an actual alternating Gibbs chain, not independent draws relabeled MCMC.

Rank-normalized folded/split R-hat and bulk/tail effective sample sizes are calculated with ArviZ 1.3.0 for all 21 coefficients and 6 unique covariance entries. Representative traces supplement the numerical table. They assess posterior simulation, not structural validity.

## Structural identification and responses

For each posterior Sigma draw, use the lower Cholesky factor in the order GDP, CPI, rate. The last shock can move the rate immediately but GDP and CPI only at subsequent quarters. This assumes the rate can respond within the quarter to real-activity and price surprises, but the identified rate shock has no immediate real-activity/price effect. At quarterly frequency this is a particularly strong timing assumption. Treasury yields are a market proxy, not observed surprise FOMC decisions.

Normalize every draw's impact so the rate moves +.25 percentage points, then propagate its response with that draw's two-lag coefficient matrices through 16 quarters. Quantiles are pointwise 5th/50th/95th posterior percentiles, not frequentist confidence or predictive intervals. Independent Python checks verify 150 response draws using powers of the companion matrix.

No draw is discarded for instability. About 79% of the posterior coefficient draws have companion eigenvalues inside the unit circle; finite-horizon summaries include all draws. Unstable draws make extrapolations to arbitrarily long horizons inappropriate. Results/rate_first_sensitivity.csv reports a different recursive ordering (rate, GDP, CPI) using the same reduced-form posterior, isolating the effect of identification assumptions. The rate is always normalized to the same +.25 pp impact.

The positive CPI response is a price puzzle, a reason to question the small model's monetary interpretation. The model estimates a historically conditioned short-rate innovation and cannot establish a clean causal estimate of current Federal Reserve policy. No investment advice is inferred.

## References

- [Statsmodels dataset source and definitions](https://www.statsmodels.org/stable/datasets/generated/macrodata.html).
- [CPB technical background on Bayesian VAR priors and Gibbs estimation](https://www.cpb.nl/sites/default/files/publicaties/download/cpb-technical-background-document-bvar-models-used-cpb.pdf).
- [Stan R-hat and effective-sample-size diagnostics](https://mc-stan.org/rstan/reference/Rhat.html).
- [Federal Reserve discussion of limits to recursive monetary-policy identification](https://www.federalreserve.gov/pubs/ifdp/2002/720/).


## Release verification

Both analyses were rerun from an extracted review package and passed independent checks. Saved CSVs match the original runs within floating-point tolerance 1e-12. Publication checks are recorded in the release verification report. The downloadable ZIP includes frozen inputs, code, figures and results. Render the article separately with Quarto.
