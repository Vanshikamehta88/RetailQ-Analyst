# RetailIQ

### Retail Sales, Customer Retention & Forecasting Analytics

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

RetailIQ is an end-to-end retail analytics project that converts historical transaction data into business insights for sales performance monitoring, customer retention and revenue planning. It combines data validation, SQL-based analysis, RFM segmentation, cohort retention, statistical inference and interpretable sales forecasting.

**[Interactive dashboard](preview/dashboard.html)** · **[Business findings](preview/findings.md)** · **[Validation results](preview/validation_checks.json)**

The standalone dashboard contains the published historical results and can be viewed offline in a browser after downloading the HTML file.

## Analytical results

Based on UCI Online Retail II, December 2009–December 2011. All monetary values represent historical merchandise sales in GBP.

| Metric | Result |
| --- | ---: |
| Source transaction lines | 1,067,371 |
| Valid transaction lines | 1,032,918 |
| Gross merchandise sales | £19,699,784.97 |
| Returns | £719,656.34 |
| Net merchandise sales | £18,980,128.63 |
| Positive-sale invoices | 39,516 |
| Identified purchasing customers | 5,852 |
| Repeat customer rate (identified customers) | 72.4% |
| Average gross order value | £498.53 |

### Business insights

- **Retention:** 285 high-value inactive customers account for £1.69M in historical gross spending, identifying a candidate segment for a controlled reactivation pilot.
- **Market performance:** the UK contributes 85.6% of gross sales. Customer-level median average order value is £271.28 in the UK and £392.59 in other markets (Mann–Whitney U, p = 4.14 × 10⁻³⁴). This is an association, not evidence of causality.
- **Peak sales month:** November 2011 records the highest full-month net sales at £1.43M in the observed period.
- **Forecast evaluation:** the last-week baseline outperforms the four-week moving average on the selected four-week holdout (MAE £41,771 vs £84,607). Results are exploratory rather than production accuracy estimates.

## Analytical workflow

| Stage | Implementation |
| --- | --- |
| Data preparation | Schema normalization, cross-sheet overlap reconciliation, merchandise filtering |
| Commercial intelligence | Revenue, returns, order value and market performance |
| Customer segmentation | Rule-based recency, frequency and monetary analysis |
| Retention | Monthly first-observed-purchase cohorts |
| Statistical inference | Customer-level market comparison using Mann–Whitney U |
| Forecasting | Last-week and four-week average baselines, chronological holdout, MAE and RMSE |
| Reporting | Interactive Plotly dashboard, Streamlit interface and aggregate exports |
| SQL | Six business queries using aggregation, CTEs and window functions |

**Stack:** Python, Pandas, NumPy, SciPy, SQL, SQLite, Plotly and Streamlit.

## Data quality and validation

The two annual worksheets contain overlapping transactions. The import removes 22,523 matching cross-sheet copies while preserving repeated lines within individual sheets. A further 11,930 records are excluded by the documented merchandise and validity filters. Missing customer identifiers remain in revenue calculations but are excluded from customer-level metrics.

The real-data pipeline has been executed; revenue reconciliation, SQL results, cohort bounds, customer counts and forecast errors were independently checked. Five automated regression tests cover the implementation. See [validation checks](preview/validation_checks.json) and [methodology](LEARNING_GUIDE.md) for details.

## Repository structure

```text
RetailIQ/
├── analysis.py              # Data pipeline and analytical methods
├── app.py                   # Streamlit dashboard
├── business_questions.sql   # Business intelligence queries
├── data/                    # Original UCI workbook and attribution
├── preview/                 # Published dashboard and aggregate results
├── tests/                   # Automated regression checks and test fixtures
├── requirements.txt         # Python dependencies
└── LICENSE                  # MIT license for project code
```

## Run and reproduce

Python 3.11 or 3.12 is recommended. From the repository root, install dependencies and launch the application:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The application defaults to bundled historical aggregates; the source workbook is not required for viewing results. The standalone HTML dashboard has been browser-validated. The Streamlit runtime has not been independently verified.

The original [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) workbook is included in `data/online_retail_II.xlsx` (45.6 MB). See [dataset documentation](data/README.md) for provenance, schema and licensing. To reproduce the full analysis from the bundled workbook, execute:

```bash
python analysis.py
python -m pytest -q
```

The pipeline exports an HTML dashboard, CSV summaries, a findings report and a local SQLite database. The original workbook is tracked in the repository. Generated outputs and the local database are excluded from version control. Synthetic regression-test data resides in `tests/fixtures/` and is never used for published results.

## Scope and limitations

Cohorts reflect first observed purchase rather than confirmed acquisition. RFM segments are heuristic, not churn predictions. Market comparisons may be confounded by customer and product mix. Forecasts use a short historical holdout also used for model selection; they do not predict current sales. The project does not estimate realized campaign uplift, profit or causal business impact. Further methodological details are in [LEARNING_GUIDE.md](LEARNING_GUIDE.md).

## Attribution and license

Dataset: Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Published analytics are transformations of this source; RetailIQ is not affiliated with the retailer or UCI.

Project code is licensed under the [MIT License](LICENSE). The dataset and third-party components retain their respective licenses. The initial implementation was developed with AI assistance; individual contributions should be credited accurately.
