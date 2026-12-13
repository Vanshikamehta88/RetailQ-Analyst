# RetailIQ | Analyst Edition

**Customer segmentation, retention and sales forecasting**

A portfolio learning project for an aspiring data analyst. The goal is to turn retail transactions into business recommendations, not to build a production service. The supplied baseline is AI-assisted; independently validate and extend it, and describe your own contributions accurately when publishing or interviewing.

## Start here (5 minutes)

Open `preview/dashboard.html` in a browser. The charts work offline. The bundled practice data are **synthetic**, generated deterministically in the earlier RetailIQ starter, not sampled from any retailer. They include intentionally repeated lines and missing customer IDs.

## Run locally

Use Python 3.11 or 3.12. Open this folder in VS Code and use its terminal:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python analysis.py
python -m pytest -q
```

If PowerShell activation is blocked, use `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\python.exe analysis.py` instead. On macOS/Linux activate with `source .venv/bin/activate`.

Open `outputs/demo/dashboard.html`. To start the optional interactive app:

```bash
python -m streamlit run app.py
```

## Use real data before adding results to your CV

Download [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) from its official page (Daqing Chen, 2012, DOI: 10.24432/C5CG6D; CC BY 4.0 per repository). Extract the workbook into `data/` and rename it `online_retail_II.xlsx`. The source has 1,067,371 reported transaction lines, not unique orders or customers. The script reads both sheets and applies its documented merchandise filters. Do not claim the full count was analyzed until the audit confirms it.

```bash
python analysis.py --data data/online_retail_II.xlsx --out outputs/real --source-label "UCI Online Retail II | historical data"
```

Open `outputs/real/dashboard.html` and `findings.md`. Review the exclusion counts, country names, sample rows and figures. The real workbook and Streamlit runtime have not been tested in the original delivery environment. The bundled demo pipeline, HTML generation, and SQL passed four automated tests there. GBP assumes the UCI currency convention; do not use different-currency files without adapting the labels. Do not publish raw customer identifiers or the SQLite database.

## What it demonstrates

| Business question | Technique |
|---|---|
| How are sales changing? | Monthly net sales; gross sales and returns reconciliation |
| Who are the valuable inactive customers? | RFM features and understandable rules |
| Are customers returning? | Monthly first-observed-purchase cohort retention |
| Do customer order-value distributions differ by market? | Mann–Whitney U test, median values and sample counts |
| What might next month's weekly sales look like? | Last-week vs four-week average forecast, chronological holdout, MAE and RMSE |
| Can I reproduce results with SQL? | GROUP BY, CASE, CTE and LAG window function |

## Files

- `analysis.py` — data cleaning, analytics, chart creation, SQLite and CSV exports. Read one function at a time.
- `app.py` — optional Streamlit dashboard and hypothetical campaign calculator.
- `business_questions.sql` — six independent queries against the generated SQLite database.
- `data/demo.csv` — synthetic practice dataset.
- `preview/dashboard.html` and `preview/findings.md` — example outputs, labelled synthetic.
- `LEARNING_GUIDE.md` — guided sessions, interview questions, and personal contribution checklist.
- `tests/` — four automated checks.

## Methodology and limitations

- Gross merchandise sales count positive quantities; net sales subtract signed returns. Non-merchandise codes and malformed records are excluded. The five-digit product code rule may exclude legitimate unusual products: inspect excluded codes before using this policy commercially. Exact duplicates are flagged, not removed without evidence. Verify invoice identifiers are globally unique across workbook sheets. Customer metrics use identified positive sales only, gross spend is not lifetime value or profit.
- RFM = recency (days since last observed purchase), frequency (distinct positive invoices), monetary (gross spend). High-value inactive = over 90 days since purchase and spend in the top quartile by threshold; repeat active = at most 90 days and at least three orders. Rules are illustrative, not a churn model; test alternate cutoffs.
- Cohorts use first observed purchase, not verified acquisition. First and last calendar months are excluded conservatively. Future-unobservable cells are blank; zero means observed non-return. Monthly sales charts include partial boundary months.
- Market comparison uses one average order value per single-country identified customer; UK vs pooled non-UK. Mann–Whitney tests distributions, not mean differences; association is not causation. Multiple countries, product mix and order composition may confound it.
- Weekly forecast holds out the last four complete weeks and compares two constant-horizon baselines. The same holdout is used for selection, so its errors are exploratory, not an unbiased final test. No prediction intervals or seasonal claims. The next four complete weeks are relative to the historical dataset, not today.
- Scenario calculator assumes one order per responding customer. It estimates hypothetical gross sales, not incremental revenue or profit.

## Publishing

Complete the guide, add your own findings and verified enhancements, then create a new empty GitHub repository. Run `git init`, `git add .`, `git commit -m "Initial RetailIQ analysis"`, `git branch -M main`, `git remote add origin YOUR_REPOSITORY_URL`, `git push -u origin main`. Verify the files in GitHub. Replace the placeholder URL with your own repository URL. If needed, GitHub Desktop is an easier alternative. The bundled demo is safe to share; real raw data and generated databases are ignored. Add a data citation and a short contribution statement to your README.
