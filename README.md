# AEDS 6400 Blog

Quarto website published through GitHub Pages from `main` / `docs`.

- [Blog Post 1](https://devinshen123.github.io/devinshen123-website/blog/posts/post1/): interpreting p-values.
- [Blog Post 2](https://devinshen123.github.io/devinshen123-website/blog/posts/post2/): R web scraping and data analyst skill mentions.
- [Blog Post 3](https://devinshen123.github.io/devinshen123-website/blog/posts/post3/): weighted IPUMS CPS visualizations of education and employment.
- [Blog Post 4](https://devinshen123.github.io/devinshen123-website/blog/posts/post4/): new-home prices and modeled mortgage payments. See [replication instructions](blog/posts/post4/README.md).
- [Blog Post 5](https://devinshen123.github.io/devinshen123-website/blog/posts/post5/): maps of median rent and rent burdens in Los Angeles County. See [data, Python code, and replication instructions](blog/posts/post5/README.md).

- [Blog Post 6](https://devinshen123.github.io/devinshen123-website/blog/posts/post6/): matching mothers and adult children with SQL, comparing annual and averaged earnings, and checking income-measurement age. See [the tutorial and replication instructions](blog/posts/post6/README.md).

For Blog Post 2's code, data, results, and replication instructions, see [the project README](blog/posts/post2/README.md).

For Blog Post 3's R code, aggregate results, IPUMS data instructions, and weighting method, see [its project README](blog/posts/post3/README.md). Raw CPS microdata are excluded from this public repository.

To build the site, install Quarto and run `quarto render` from this directory. Blog Post 2 also needs R plus `knitr` and `rmarkdown` for its inline results; use the package installation instructions in its README. Rendering does not scrape websites.

Blog Post 4's saved analysis uses Node.js 18 or later and no npm packages. Its article reads the saved figures, so rendering does not download data. Run its analysis separately as described in the project README.

Blog Post 5's analysis uses Python and GeoPandas, with pinned packages in its project folder. Both maps and the comparison chart are generated from saved official Census data; the article's numerical results are inserted programmatically. Rendering uses the saved figures and does not download data.

Blog Post 6 uses Python with SQLite and statsmodels. Its acquisition script retrieves the official NLSY79 records for local analysis; the public companion notebook contains executed queries and aggregate figures. See its README for source downloads and pinned dependencies.

Blog Post 7 compares the extra cost of 15 gallons of regular gasoline in California with the U.S. average for 2020-2025. See [the interactive article](https://devinshen123.github.io/devinshen123-website/blog/posts/post7/) and [the code, EIA data and replication instructions](blog/posts/post7/README.md). Its saved-input build needs only Python and Node.js; Plotly.js is vendored locally.

Blog Post 8 uses three simulation experiments to explain bootstrap distributions, confidence-interval coverage, rejection regions, and p-values. All bottle fills are simulated. See [the article](https://devinshen123.github.io/devinshen123-website/blog/posts/post8/) and [the Python code, executed notebook, and replication instructions](blog/posts/post8/README.md).

Blog Post 9 compares a stock-return model with and without momentum relative to SPY. See [the article](https://devinshen123.github.io/devinshen123-website/blog/posts/post9/) and [the R code, results, and replication instructions](blog/posts/post9/README.md).


Blog Post 10 compares two machine-learning algorithms and simple benchmarks for hourly bike rentals. See [the article](https://devinshen123.github.io/devinshen123-website/blog/posts/post10/) and [code, frozen UCI data and reproduction steps](blog/posts/post10/README.md).

Blog Post 11 estimates a Bayesian SVAR of GDP, prices and the short-term Treasury bill rate using historical data. See [the article](https://devinshen123.github.io/devinshen123-website/blog/posts/post11/) and [code, posterior draws, identification assumptions and replication steps](blog/posts/post11/README.md).
