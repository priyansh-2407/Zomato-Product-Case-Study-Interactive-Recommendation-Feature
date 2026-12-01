-- Q6. How much does a late delivery hurt repeat ordering? (guardrail metric)
SELECT
  CASE WHEN late_delivery = 1 THEN 'late' ELSE 'on_time' END AS delivery_status,
  COUNT(*)                                    AS orders,
  ROUND(100.0 * AVG(repeat_within_30_days), 1) AS repeat_rate,
  ROUND(AVG(rating), 2)                        AS avg_rating
FROM orders
WHERE successful_order = 1
GROUP BY delivery_status;
