# Local rubric review

This checklist records analytical evidence and does not guarantee an instructor score. Website publication and course submission are separate actions.

| Item | Local evidence | Location |
| --- | --- | --- |
| 1 | Specific question and motivation | article.md opening |
| 2 | Clear methods and interpretation | article.md; README.md |
| 3 | Evidence-based conclusion and limits | article.md final paragraphs |
| 4 | Source attribution and readable figures | README.md; data/*source.json; figures/ |
| 5 | Organized reproduction package | code/, data/, results/, figures/; README.md |
| 6 | Program-generated results and independent arithmetic checks | code/analyze.py; code/verify.py; results/checks.json |
| 7 | Variables, question and reduced-form identification problem | article.md; README.md |
| 8 | Recursive identification, priors, likelihood, posterior and Gibbs sampling | article.md; README.md |
| 9 | Estimated model and four-chain diagnostics | results/posterior_draws.npz; results/mcmc_diagnostics.csv |
| 10 | Posterior impulse responses, 90% credible intervals and economic interpretation | results/impulse_responses.csv; figures/responses.png; article.md |

Word counts (prose and inclusive counting scope): see results/word_counts.json. Both inclusive totals fall within 600–800 words.

Known limits: Historical data vintage; Treasury bill rate is a proxy; recursive ordering sensitivity and price puzzle; 21% unstable posterior draws retained in finite-horizon summaries.