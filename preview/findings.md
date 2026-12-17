# RetailIQ | Real-world analysis

**Dataset:** UCI Online Retail II (2009–2011). All values are historical GBP merchandise sales, not profit or current performance.

| Metric | Historical result |
|---|---:|
| Source transaction lines | 1,067,371 |
| Cross-sheet matching copies removed | 22,523 |
| Further merchandise-filter exclusions | 11,930 |
| Valid transaction lines analyzed | 1,032,918 |
| Gross merchandise sales | £19,699,784.97 |
| Returns | £719,656.34 |
| Net merchandise sales | £18,980,128.63 |
| Distinct positive-sale invoices | 39,516 |
| Identified purchasing customers | 5,852 |
| Identified repeat-customer rate | 72.4% |
| Average gross order value | £498.53 |

**Key findings:**
- 285 high-value inactive customers had £1,690,281.26 in historical gross spending. This is a candidate retention segment, not predicted revenue or profit.
- The United Kingdom accounted for 85.6% of gross merchandise sales. Median customer-level average order value was £271.28 in the UK and £392.59 elsewhere (Mann–Whitney U p = 4.14e-34). Different product and customer mixes may explain the association.
- 2011-11 was the highest full-month net-sales period at £1,432,731.70. Boundary months are excluded from this comparison.
- On the final four complete held-out weeks, the last-week baseline had MAE £41,771.22, versus £84,607.33 for the four-week average. This is an exploratory model-selection result, not a claim of production forecasting accuracy.

## Data-quality audit
- 1,067,371 input lines across the two worksheets. Their December 2010 overlap was independently checked; 22,523 matching copies were removed while retaining within-sheet repetitions.
- 11,930 other lines were excluded by the documented product-code, price, quantity, invoice and date rules.
- 11,814 remaining identical analysis lines were flagged and retained rather than assumed to be errors; some may be legitimate repeated items or may reflect duplication.
- 227,090 cleaned transaction lines have no customer ID. They contribute to revenue but not customer-specific metrics. Identified positive sales account for 86.9% of gross sales.
- Gross sales minus returns reconciles to net sales. All six SQL queries, cohort bounds, customer counts and forecast error calculations passed independent checks. Five automated regression tests passed.

## Customer retention and segmentation
- Repeat active: 2,174 customers. Rule: at most 90 days since last purchase and at least three positive invoices.
- First eligible cohort (2010-01): 21.5% purchased in its following month. Cohort entry means first observed purchase, not verified acquisition; blank cells are unobservable.
- Use the inactive segment to design a small controlled retention pilot. Measure incremental sales and margin against a control group rather than treating historical spending as future value.

## Forecast and statistical limitations
- Two constant-horizon baselines were compared against the last four complete weeks; the lower-MAE method was selected on that same holdout. A separate test and seasonal model would be necessary for a stronger forecast evaluation. The first projected week overlaps a partial final source week excluded from model fitting.
- Market comparison uses one observation per single-country customer (5,334 UK; 506 non-UK). The test concerns distributions; it does not establish causation or a difference in means.
- No margin, campaign cost or randomized experiment is available. Do not claim achieved profit, conversion uplift, churn prediction or causal effect.

## Attribution
Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The public source is transformed here into aggregate historical analytics.
