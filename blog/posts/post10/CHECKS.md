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
| 7 | Two ML algorithms and simple benchmarks | results/test_metrics.csv |
| 8 | Chronological training, validation and test; no test tuning | README.md; results/validation_trials.csv |
| 9 | Common held-out MAE and RMSE | results/test_metrics.csv; code/verify.py |
| 10 | Permutation importance and validation-based selection | results/permutation_importance.csv; results/summary.json |

Word counts (prose and inclusive counting scope): see results/word_counts.json. Both inclusive totals fall within 600–800 words.

Known limits: Observed weather is not an advance forecast; missing hours are not zero-filled; results do not identify causal weather effects.