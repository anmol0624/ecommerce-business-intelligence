-- Order-grain monthly business performance, delivered GMV excludes freight.
SELECT month, COUNT(*) AS orders, SUM(delivered_gmv) AS delivered_gmv,
       SUM(delivered_gmv) / NULLIF(SUM(delivered),0) AS avg_delivered_order_value
FROM order_facts GROUP BY month ORDER BY month;
-- Compare delivery lateness by customer state (minimum 100 eligible deliveries).
SELECT state, SUM(delivery_eligible) AS eligible, SUM(late) AS late,
       ROUND(100.0*SUM(late)/NULLIF(SUM(delivery_eligible),0),2) AS late_pct
FROM order_facts GROUP BY state HAVING SUM(delivery_eligible)>=100 ORDER BY late_pct DESC;
-- Product category delivered merchandise value.
SELECT category, ROUND(SUM(gmv),2) AS delivered_gmv, SUM(units) AS items
FROM category_kpis GROUP BY category ORDER BY delivered_gmv DESC LIMIT 10;
-- Review score by timeliness (eligible delivered orders with review).
SELECT late, COUNT(*) AS reviewed, ROUND(AVG(review_score),2) AS avg_review
FROM order_facts WHERE delivery_eligible=1 AND review_score IS NOT NULL GROUP BY late;
-- Customer repeat order rate: distinct delivered customers, not order IDs.
SELECT COUNT(*) AS delivered_customers, SUM(CASE WHEN n>1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0*SUM(CASE WHEN n>1 THEN 1 ELSE 0 END)/COUNT(*),2) AS repeat_pct
FROM (SELECT customer_unique_id, COUNT(*) AS n FROM order_facts WHERE delivered=1 GROUP BY customer_unique_id);
