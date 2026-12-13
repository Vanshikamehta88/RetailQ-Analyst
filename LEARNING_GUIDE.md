# Work through RetailIQ together

The goal is to understand the project and make it your own. Suggested five sessions, 60–90 minutes each. No advanced coding prerequisites beyond Pandas basics. Take longer if needed.

## Session 1 — Understand the dataset
Open the demo CSV in Excel. Identify invoice, product, quantity, price, date and customer. Calculate quantity × price by hand for a positive and a negative row. Run `analysis.py`; explain why returns reduce net sales, why missing customer IDs do not remove sales from revenue, and why identical lines are flagged rather than assumed duplicate. Find five excluded or questionable records on the real data, document the reason and decide whether to change the filter.

**Deliverable:** data dictionary and cleaning notes in your own words.

## Session 2 — Business KPIs and SQL
Calculate average order value = gross sales / distinct positive invoices. Repeat customer rate = identified customers with more than one purchase / identified purchasing customers. Open `outputs/demo/retail.db` in DB Browser for SQLite (optional) or use Python's sqlite3 module. Run the six queries one at a time. Explain GROUP BY, COUNT(DISTINCT), CASE, WITH and LAG. Cross-check net sales in the dashboard against SQL.

**Your task:** write a new query that ranks products by gross sales (stock_code). Explain why a high-sales product need not be profitable.

## Session 3 — RFM and retention
RFM means recency, frequency and monetary value. Customer A last purchased 120 days ago, spent £600 and had six orders. If £400 is the 75th percentile cutoff, A is high-value inactive. Customer B purchased 10 days ago and had five orders: repeat active. A cohort with 100 customers at month zero and 25 at month one has 25% month-one retention. Blank is unobservable; zero is no observed activity.

**Your task:** change the inactivity cutoff from 90 to 60 days in `customer_segments`, rerun, compare segment counts, and explain which cutoff you would recommend and why. Add a segment chart or table comparing the cutoffs. Keep both results in your own notes.

## Session 4 — Applied statistics and forecast
Hypothesis test: compare customer-level average order value distributions in the UK and elsewhere. Null hypothesis: distributions are equal. A p-value below 0.05 is evidence against the null under assumptions, not the probability the null is true. A large p-value does not establish equality. Report group size, medians and limitations. Do not claim an A/B test or a causal result.

Forecasting: a last-week baseline repeats the previous week; a four-week mean averages four recent weeks. If actuals are 100 and 140 and predictions are 110 and 120, errors are 10 and 20 in magnitude, MAE is 15 and RMSE is sqrt(250) ≈ 15.81. Train only on earlier dates. The held-out four weeks select a model, so describe its error as exploratory. The next four weeks are historical-relative projections, not forecasts for 2027.

**Your task:** add an eight-week average candidate and compare results. If the dataset has enough history, reserve an additional four-week final test after model selection. Explain which model wins and why. Do not choose the model simply because it sounds more advanced.

## Session 5 — Own the analysis
Run the official workbook. Record data counts, date ranges, a revenue/return check, three findings, two recommendations and two limitations. Add at least one original SQL query and one original enhancement. Capture your dashboard screenshot, update README with actual findings, and record a 90-second walkthrough. Have a friend ask you the interview questions below. Publish only verified results and acknowledge AI assistance as appropriate.

## Interview practice
1. How do gross and net sales differ?
2. Why did you retain transactions with no customer ID for revenue but not for customer analysis?
3. Why is first observed purchase not always the first real purchase?
4. What is the difference between customer segmentation and predicting churn?
5. Why use customer-level observations for the statistical test?
6. What does a p-value tell you, and what does it not tell you?
7. Why use a chronological holdout instead of a random split?
8. What is the difference between MAE and RMSE?
9. What does your SQL window function calculate?
10. Which recommendation would you make to management, and what additional information would you need?

## Resume after your own validation
Title: RetailIQ — Retail Sales & Customer Retention Analytics | Python, Pandas, SQL, Plotly (Streamlit if run and understood)

- Analyzed [verified number] historical retail transaction lines using Python and SQL to track net sales, returns and customer purchasing patterns.
- Applied rule-based RFM segmentation, cohort retention analysis and a statistical market comparison to investigate customer engagement.
- Compared simple weekly sales forecasting baselines using chronological validation, MAE and RMSE; visualized findings in an interactive dashboard.

Only use bullets that reflect work you personally performed and can defend. Do not claim deployment, predictive churn, K-means, a business impact or real retailer findings based on the practice data. Replace the bracketed count after inspecting the real audit. If you haven't done a module, omit it from the CV until you have.
