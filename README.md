# COVID-19 Exploratory Data Analysis

The analysis looks at how reported COVID-19 cases, deaths and government restrictions changed during the first months of 2020. I wanted to understand how the timing of restrictions compared with the rise in reported cases, and how missing reports affected comparisons between countries.

## Cases and government restrictions

![Observed threshold crossings and sensitivity across 121 common country codes](docs/figures/threshold-timing.jpg)

I compared the date each country first recorded at least 100 cumulative cases with the date its stringency index first reached 50. Both dates must have a reported value below the threshold on the previous calendar day. This prevents a gap in reporting from being treated as a known crossing date.

| Timing of stringency 50 | Country codes |
| --- | ---: |
| Before 100 reported cases | 96 |
| On the same day | 6 |
| After 100 reported cases | 42 |
| Both dates available | 144 |

Across those 144 country codes, the median difference was five days earlier for the stringency threshold. Of the 187 country codes in the workbook, 39 had no recorded value reaching 100 cases during the period and one had an unbracketed case crossing. Nine did not record a stringency score of 50 or above.

I also compared case thresholds of 50, 100 and 200 with stringency thresholds of 40, 50 and 60. The heatmap holds the sample constant at 121 country codes with both dates available for all nine combinations. The median difference ranges from nine days earlier to three days later, depending on the thresholds. At 100 cases and stringency 50, the median is four days earlier on this common sample.

These comparisons describe reported timing. They do not establish when infections began, whether restrictions reduced transmission or whether a particular government responded quickly enough. Testing, population size, reporting delays and the composition of the stringency index differ across countries.

## Reporting coverage

![Daily number of country codes without complete case, death and policy reports](docs/figures/panel-coverage.jpg)

The [Oxford COVID-19 Government Response Tracker workbook](datasets/OxCGRT_summary.xlsx) covers 22 January to 10 May 2020, with 20,570 country-date rows across 187 country codes.

| Indicator | Missing values |
| --- | ---: |
| Cumulative reported cases | 110 |
| Cumulative reported deaths | 110 |
| Stringency index | 226 |
| Rows with at least one missing indicator | 336 |

There are 20,234 rows with all three indicators available. On any given day, 183 or 184 country codes have complete reports. Treating missing stringency scores as zero instead of leaving them missing changes the daily median by up to 2.78 index points. I keep missing scores separate from reported zeroes.

Daily case and death changes are calculated only when consecutive calendar-day reports exist. The workbook contains 20,274 valid changes for each outcome, including 23 negative case changes and 11 negative death changes. I retain these reporting revisions rather than converting them to zero.

## Run the analysis

Using Python 3.11:

```bash
python -m pip install -r requirements-analysis.txt
python -m unittest -v test_workbook_analysis
python workbook_analysis.py
```

The scripts write the figures and tables to `results/`. The [numerical summary](docs/timing-summary.json) contains the results shown above.

| Output | Contents |
| --- | --- |
| `threshold_crossings.csv` | Crossing dates, eligibility and signed differences by country and threshold pair |
| `threshold_sensitivity.csv` | Pair-specific and fixed-cohort median differences |
| `panel_coverage.csv`, `country_coverage.csv` | Complete reporting by date and country |
| `coverage.csv`, `stringency_sensitivity.csv` | Indicator coverage and zero-fill comparison |
| `summary.json`, `timing_summary.json` | Source checks and numerical results |
| `threshold_timing.png`, `panel_coverage.png` | Figures shown above |
| `coverage.png`, `stringency_sensitivity.png`, `rolling_cases.png` | Further reporting and time-series comparisons |

The [interactive policy and outcomes dashboard](https://github.com/LeonardLeo/COVID-19-Policy-and-Outcomes-Dashboard) uses a separate historical snapshot covering March to May 2020. It provides geographical comparisons and country-level exploration. Its source data and dates differ from this workbook.

Data source: Oxford COVID-19 Government Response Tracker (OxCGRT), historical workbook. This analysis is not current public-health surveillance.
