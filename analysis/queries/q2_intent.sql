-- Q2. Do sessions without a clear intent convert less?
SELECT
  intent,
  COUNT(*)                                          AS sessions,
  SUM(order_completed)                              AS orders,
  ROUND(100.0 * SUM(order_completed) / COUNT(*), 1) AS conversion_rate
FROM sessions
GROUP BY intent
ORDER BY conversion_rate;
