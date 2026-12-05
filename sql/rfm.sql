-- Bind :as_of as an ISO date (inclusive) and :window_start as inclusive.
-- Recency is days since last completed positive purchase in the window.
-- Monetary is net event revenue in the same window, including refunds.
SELECT customer_id,
 CAST(julianday(:as_of) - julianday(MAX(CASE WHEN quantity>0 THEN event_date END)) AS INTEGER) AS recency_days,
 COUNT(DISTINCT CASE WHEN quantity>0 THEN order_id END) AS frequency,
 SUM(quantity*price_cents) AS monetary_cents
FROM order_lines
WHERE status='completed' AND event_date BETWEEN :window_start AND :as_of
GROUP BY customer_id
HAVING COUNT(DISTINCT CASE WHEN quantity>0 THEN order_id END)>0
ORDER BY customer_id;
