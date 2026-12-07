# COVID-19 Exploratory Data Analysis

A reproducible analysis of early reported COVID-19 cases, deaths and government-response stringency. The source is the historical Oxford COVID-19 Government Response Tracker workbook in `datasets/OxCGRT_summary.xlsx`.

The three source sheets are reshaped into country-date observations, checked for unique keys and joined without inventing missing values. Daily changes require consecutive reports and preserve negative reporting corrections. A sensitivity analysis contrasts observed-only median policy stringency with the hypothetical result of treating missing scores as zero. Zero filling is not used in the primary analysis: missing policy reports do not establish an absence of restrictions.

## Run

```bash
pip install -r requirements-analysis.txt
python -m unittest -v test_workbook_analysis
python workbook_analysis.py
```

The outputs contain reporting coverage, daily policy sensitivity, rolling case-change charts and a source fingerprint. The [standalone historical dashboard](https://github.com/LeonardLeo/COVID-19-Policy-and-Outcomes-Dashboard) provides an interactive view of the historical data. The notebook and Python scripts contain the supporting analysis.

Reported outcomes are not current surveillance or true infection incidence. Observational policy comparisons do not establish causal effects.

## Verified findings

The [validated execution](https://github.com/LeonardLeo/COVID-19-Exploratory-Data-Analysis/actions/runs/47791143342) processed 20,570 country-date observations for 187 country codes over 110 days (22 January to 10 May 2020). There were 110 missing case reports, 110 missing death reports and 226 missing stringency observations.

The observed daily case and death series each contained 20,274 valid consecutive-day changes, including 23 negative case changes and 11 negative death changes. Treating unreported stringency as zero rather than leaving it missing changed the daily median by up to 2.78 index points. These revisions and sensitivities are retained explicitly in the outputs.

## Analytical figures

The [verified output bundle](https://github.com/LeonardLeo/COVID-19-Exploratory-Data-Analysis/actions/runs/47792169217/artifacts/16047411671) includes three full-resolution charts and the underlying coverage and sensitivity tables. The reporting coverage chart separates unavailable observations from zero counts; the sensitivity chart quantifies the consequences of an alternative missing-data treatment; the country time series uses seven consecutive daily changes and preserves reporting revisions.

The source workbook is a historical snapshot. For interactive country comparisons and geographical policy views, use the [maintained dashboard](https://github.com/LeonardLeo/COVID-19-Policy-and-Outcomes-Dashboard). The two snapshots cover different date ranges and should not be treated as identical datasets.
