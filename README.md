# COVID-19 Exploratory Data Analysis

A reproducible analysis of early reported COVID-19 cases, deaths and government-response stringency. The source is the historical Oxford COVID-19 Government Response Tracker workbook in `datasets/OxCGRT_summary.xlsx`.

The three source sheets are reshaped into country-date observations, checked for unique keys and joined without inventing missing values. Daily changes require consecutive reports and preserve negative reporting corrections. A sensitivity analysis contrasts observed-only median policy stringency with the hypothetical result of treating missing scores as zero. Zero filling is not used in the primary analysis: missing policy reports do not establish an absence of restrictions.

## Run

```bash
pip install -r requirements-analysis.txt
python -m unittest -v test_workbook_analysis
python workbook_analysis.py
```

The outputs contain reporting coverage, daily policy sensitivity, rolling case-change charts and a source fingerprint. The [standalone historical dashboard](https://github.com/LeonardLeo/COVID-19-Policy-and-Outcomes-Dashboard) complements this earlier workbook snapshot. The original notebook and Python files are retained.

Reported outcomes are not current surveillance or true infection incidence. Observational policy comparisons do not establish causal effects.
