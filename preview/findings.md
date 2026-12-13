# RetailIQ results — SYNTHETIC PRACTICE DATA

## Business metrics
- Gross sales: £1,198,435.72
- Returns: £29,491.03
- Net sales: £1,168,944.69
- Orders: 12,477
- Known customers: 590
- Average order value: £96.05
- Repeat customer rate: 97.8%
- Identified sales share: 90.3%

## Data quality
{'raw_rows': 31748, 'valid_rows': 31748, 'excluded_rows': 0, 'identical_rows_flagged': 12, 'missing_customer_rows': 3176}

## Market comparison
{'status': 'ok', 'UK customers': 428, 'Other customers': 162, 'UK median AOV': 96.7217672413793, 'Other median AOV': 94.64271241830065, 'p_value': 0.999784112473085}

## Forecast comparison
         model        MAE        RMSE
     Last week 2447.91000 2641.432651
4-week average 2529.54375 2709.047631

## Decisions to investigate
- Inspect high-value inactive customers before designing a retention pilot.
- Investigate market differences in order size and product mix; do not infer causality.
- Compare forecast error with operational tolerance before planning inventory.
- Synthetic data is not evidence of actual business performance.