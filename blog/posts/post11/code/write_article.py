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
image: figures/responses.png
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

def write11():
    root=ROOT
    s=json.loads((root/"results/summary.json").read_text())
    g=s["horizon_8"]["gdp"];c=s["horizon_8"]["cpi"]
    body=f"""An interest rate can rise because the economy is strengthening, because prices are accelerating, or because financial conditions unexpectedly tighten. Those stories have different implications for output. I used a small Bayesian structural vector autoregression to ask: after an unexpected 0.25-percentage-point rise in the short-term interest rate, what happens to real GDP?

This is a historical modeling exercise. The interest rate is the three-month Treasury bill yield, a market rate that reflects expectations and other influences. Its innovation is a proxy for a short-rate tightening shock, not a directly measured surprise Federal Reserve decision.

## Separate a surprise from a response

The [statsmodels macroeconomic dataset](https://www.statsmodels.org/stable/datasets/generated/macrodata.html) preserves a public-domain FRED snapshot collected in December 2009. I use real GDP, the consumer price index and the Treasury bill rate from 1960Q1 through 2007Q4. Ending before the financial crisis avoids the later near-zero-rate regime. The analysis uses this frozen historical vintage, not current revised observations.

The VAR lets each variable depend on two quarters of its own history and the histories of the other two. GDP and CPI enter as 100 times their logarithms; the rate stays in percent. Responses of the logged variables therefore approximate percentage differences from the no-shock path.

A reduced-form VAR can describe unexpected movements, but its residuals can move together. Their covariance alone cannot tell us whether an output surprise caused a rate response or the reverse. I add a recursive ordering: GDP first, CPI second, the rate last. The rate can respond within the quarter to output and price surprises; GDP and CPI cannot immediately respond to the identified rate shock.

That timing restriction is a strong assumption, especially at quarterly frequency. Cholesky decomposition implements it, and each draw's shock is scaled to raise the rate by 0.25 percentage points on impact. It does not identify every observed rate increase as an independent tightening.

## Estimate the uncertainty

Bayesian estimation combines prior beliefs with the data's likelihood to form a posterior distribution. My coefficient prior favors persistent own-variable dynamics and shrinks other lag effects toward zero, more strongly at longer lags. A separate inverse-Wishart prior covers the residual covariance. Both assumptions and their numerical settings are documented in the replication notes.

The joint posterior is inconvenient to summarize directly. A Gibbs sampler alternates coefficient draws conditional on the covariance and covariance draws conditional on the coefficients. Four chains start from different covariance scales; each discards 1,000 warm-up iterations and retains 3,000 draws.

![Representative coefficient and covariance traces from four chains. Numerical diagnostics cover all 27 monitored parameters.](figures/chain-traces.png){{#fig-chains fig-alt="Four overlapping chain traces for the interest-rate own-lag coefficient and residual variance show no persistent separation."}}

Across the 27 parameters, the largest rank-normalized R-hat is {s['max_rank_rhat']:.4f}; the smallest bulk effective sample size is about {s['min_bulk_ess']:,.0f}. These [diagnostics](https://mc-stan.org/rstan/reference/Rhat.html) support adequate mixing. They assess numerical sampling, not whether the economic identification is correct.

## Output falls, but prices complicate the story

![Posterior median responses and pointwise 90% credible intervals after the short-rate shock.](figures/responses.png){{#fig-responses fig-alt="GDP response becomes negative over subsequent quarters; CPI rises; the short rate starts 0.25 percentage points above baseline and declines gradually."}}

After eight quarters, the median GDP response is {g[1]:.2f}%, with a 90% credible interval from {g[0]:.2f}% to {g[2]:.2f}%. At four quarters the interval includes zero. Conditional on this model, the evidence for lower output is clearer after two years than after one.

The price response is less reassuring: the median CPI response after eight quarters is +{c[1]:.2f}%, and its interval remains above zero. This “price puzzle” warns that the small information set or recursive restrictions may be misclassifying responses to inflationary news as independent rate shocks.

In a sensitivity check, I moved the rate first, allowing output and prices to respond immediately. The eight-quarter GDP median became about -0.07%, with an interval crossing zero. The ordering therefore changes the strength of the conclusion even with the same posterior parameter draws.

About 21% of coefficient draws have an unstable companion matrix. I retained them in the finite-horizon intervals rather than silently changing the posterior, so long-run claims would be particularly unreliable. The exercise suggests delayed output weakness under explicit assumptions. The positive price response and sensitivity to identification prevent treating it as a clean causal estimate of a Federal Reserve rate hike.

[Code and data](https://github.com/Devinshen123/devinshen123-website/tree/main/blog/posts/post11) · [Complete replication package](replication-package.zip) · [Methods, priors and reproduction](README.md) · [Posterior responses](results/impulse_responses.csv) · [MCMC diagnostics](results/mcmc_diagnostics.csv)
"""
    title="What Does a 0.25-Point Short-Rate Shock Do to GDP?"
    (root/"index.qmd").write_text(front(title,"A Bayesian SVAR finds delayed output weakness and a price puzzle in a historical U.S. sample.","Bayesian inference, Macroeconomics")+body,encoding="utf-8")
    (root/"article.md").write_text("# "+title+"\n\n"+body,encoding="utf-8")

if __name__=="__main__":write11()
