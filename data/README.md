# Online Retail II dataset

The original `online_retail_II.xlsx` workbook is included unchanged for reproducibility.

| Property | Description |
| --- | --- |
| Source | UCI Machine Learning Repository |
| Coverage | December 2009 to December 2011 |
| Source rows | 1,067,371 across two worksheets |
| File size | 45,622,278 bytes |
| Currency | GBP |
| License | CC BY 4.0 |

## Schema

| Column | Meaning |
| --- | --- |
| Invoice | Transaction identifier; C prefix indicates cancellation |
| StockCode | Product identifier |
| Description | Product description |
| Quantity | Units on the transaction line |
| InvoiceDate | Transaction timestamp |
| Price | Unit price in GBP |
| Customer ID | Customer identifier, sometimes missing |
| Country | Customer country |

The original file is not modified. The analysis reconciles matching cross-sheet records, applies merchandise and validity filters and preserves missing customer identifiers for revenue metrics. Derived results are published in `preview/`.

SHA-256: `bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980`

## Attribution

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

The dataset is distributed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The workbook is redistributed without changes; the published analytical results are derived transformations. The repository MIT license applies to project code, not the dataset.
