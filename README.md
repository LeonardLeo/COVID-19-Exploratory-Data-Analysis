# COVID-19 Data Exploration and Visualisation – Coursework 1

An investigation of early COVID-19 reported cases, deaths and government-response stringency using Oxford COVID-19 Government Response Tracker (OxCGRT) data supplied for the MSc Applied Data Science programme at the University of Buckingham (2024).

## Analysis

The [original notebook](Analyzing_the_Impact_of_Covid-19.ipynb) and [Python solution](python_solutions/solution.py) explore how cumulative measures can be reshaped into daily time series. The work examines missing observations, differences in cumulative counts and negative corrections, then reproduces heatmaps, population and case/death comparisons, and scatter plots relating case/death ratios to policy stringency.

![Original heatmap](img/visualizations/heatmap.jpg)

The report discusses analytical choices and interpretation. The historical data concerns the early pandemic and is not current surveillance. Relationships between stringency and reported outcomes are observational and do not establish causal effects.

## Data and code

- `datasets/`: original OxCGRT spreadsheet summaries and cached API response.
- `python_solutions/`: original analysis and helper functions.
- `img/`: original visualisations and demonstration material.
- `report/`: submitted report.

The original code uses pandas, NumPy, Matplotlib, seaborn, SciPy, joblib and Excel support. Some scripts require specific working directories and use a saved Python object; only load trusted files. A reproducible redevelopment should use the tabular data directly, document missing-value decisions and keep revisions to cumulative counts visible.

## Related coursework

[COVID-19 Analysis and Dashboard – Coursework 2](https://github.com/LeonardLeo/Data-Exploration-and-Visualization-Coursework-2) extends the topic into interactive maps, policy comparisons and a Dash application. The two assignments are related but not interchangeable. A single maintained standalone COVID-19 application can incorporate appropriate analysis from both rather than creating duplicate portfolio repositories.
