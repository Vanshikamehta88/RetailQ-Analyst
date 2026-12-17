# RetailIQ | Analytical methodology

## Data preparation

The source comprises two annual worksheets from UCI Online Retail II. The import matches overlapping copies across worksheets by occurrence count, preserving within-sheet repetitions. It then validates invoice, date, price, quantity and merchandise codes. The five-digit stock-code policy may exclude legitimate unusual products; inspect exclusions before commercial use. Remaining identical analysis lines are flagged rather than automatically removed. Positive merchandise transactions contribute to gross sales; signed returns reduce net sales. Missing customer IDs are retained for revenue but excluded from customer analytics.

## Commercial metrics and SQL

| Metric | Definition |
| --- | --- |
| Gross sales | Positive merchandise quantity multiplied by unit price |
| Returns | Absolute value of negative merchandise sales |
| Net sales | Gross sales less returns |
| Average order value | Gross sales divided by distinct positive-sale invoices |
| Repeat customer rate | Identified purchasing customers with more than one invoice, divided by identified purchasing customers |

Six SQL queries in `business_questions.sql` reproduce commercial and operational metrics through grouping, conditional aggregation, CTEs and the LAG window function. Published outputs are available in `preview/sql_results.json`.

## Customer segmentation

RFM uses recency (days since last observed purchase), frequency (distinct positive invoices), and monetary value (gross spend). The high-value inactive segment has recency greater than 90 days and monetary value at or above the top-quartile threshold. Repeat active customers have recency of at most 90 days and at least three orders. These business rules support prioritization; they are not a predictive churn model or customer lifetime value estimate.

## Cohort retention

Customers are grouped by the month of their first observed purchase. Retention at each offset is the number of original cohort members with a purchase in that month divided by the cohort size. The first and last calendar months are excluded conservatively; future-unobservable cells are blank. A zero denotes an observed month with no returning customers. First observed purchase does not necessarily represent acquisition.

## Statistical comparison

The market comparison uses one average order value per identified single-country customer, comparing UK customers against pooled non-UK customers using the Mann–Whitney U test. The null hypothesis concerns equal distributions. Report group sizes, medians and p-value together. The result does not establish a difference in means or causal impact; market composition and product mix are potential confounders.

## Forecast evaluation

Weekly net sales are aggregated into complete weekly bins. Two constant-horizon baselines repeat the last observed week or the average of the last four weeks. Both are evaluated on the final four complete weeks using mean absolute error (MAE) and root mean squared error (RMSE). The lower-MAE baseline is selected using the same holdout, so its error is exploratory. A separate test period and uncertainty estimates would be needed for stronger forecasting claims. The first projected week overlaps a partial final source week excluded from model fitting. Projections are historical-relative, not current forecasts.

## Decision support

Use segmentation to prioritize a controlled retention pilot, investigate order-value differences with product and customer mix data, and compare forecast errors with operational tolerances. The scenario calculator assumes one order per responding customer and estimates hypothetical gross sales only. No campaign cost, margin or experimental outcome is present; incremental revenue and profit cannot be inferred.

## Validation and provenance

See `preview/validation_checks.json`, `preview/summary.json` and `preview/findings.md` for published checks, audit counts, and the full interpretation. The historical source data is UCI Online Retail II, licensed CC BY 4.0; the source citation appears in the README. The software is MIT licensed, and third-party materials retain their own licenses.
