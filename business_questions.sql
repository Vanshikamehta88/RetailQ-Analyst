-- Run each query separately against outputs/real/retail.db (or outputs/demo/retail.db) (SQLite).
-- 1. What are gross sales, returns and net sales?
SELECT ROUND(SUM(CASE WHEN amount>0 THEN amount ELSE 0 END),2) AS gross_sales,
       ROUND(-SUM(CASE WHEN amount<0 THEN amount ELSE 0 END),2) AS returns,
       ROUND(SUM(amount),2) AS net_sales FROM transactions;
-- 2. Which months had the highest net sales?
SELECT month, ROUND(SUM(amount),2) AS net_sales FROM transactions
GROUP BY month ORDER BY net_sales DESC;
-- 3. Which countries generate the highest gross sales?
SELECT country, ROUND(SUM(amount),2) AS gross_sales FROM transactions
WHERE amount>0 GROUP BY country ORDER BY gross_sales DESC LIMIT 10;
-- 4. How many identified customers bought more than once?
WITH orders AS (SELECT customer, COUNT(DISTINCT invoice) AS order_count
FROM transactions WHERE amount>0 AND customer IS NOT NULL GROUP BY customer)
SELECT COUNT(*) AS known_customers, SUM(CASE WHEN order_count>1 THEN 1 ELSE 0 END) AS repeat_customers,
ROUND(100.0*AVG(CASE WHEN order_count>1 THEN 1.0 ELSE 0.0 END),2) AS repeat_pct FROM orders;
-- 5. Which segments contribute the most sales?
SELECT * FROM segments ORDER BY gross_sales DESC;
-- 6. Monthly growth using a window function. Boundary months may be partial.
WITH monthly AS (SELECT month,SUM(amount) AS net_sales FROM transactions GROUP BY month),
lagged AS (SELECT *, LAG(net_sales) OVER (ORDER BY month) AS previous FROM monthly)
SELECT month,ROUND(net_sales,2) AS net_sales,ROUND(100.0*(net_sales-previous)/NULLIF(previous,0),2) AS growth_pct FROM lagged ORDER BY month;
