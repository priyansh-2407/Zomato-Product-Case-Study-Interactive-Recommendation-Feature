-- Q4. Which segment has profitable frequency headroom?
--     Orders cover a 4-month window, so orders per month = orders / users / 4.
SELECT
  u.customer_segment                                              AS segment,
  COUNT(DISTINCT u.user_id)                                       AS users,
  ROUND(100.0 * COUNT(DISTINCT u.user_id) / (SELECT COUNT(*) FROM users), 1) AS pct_base,
  ROUND(1.0 * COUNT(o.order_id) / COUNT(DISTINCT u.user_id) / 4, 2) AS orders_per_month,
  CAST(ROUND(AVG(o.order_value)) AS INTEGER)                    AS avg_aov,
  CAST(ROUND(AVG(o.discount)) AS INTEGER)                       AS avg_discount,
  CAST(ROUND(AVG(o.restaurant_commission + o.delivery_fee + o.platform_fee
          - o.delivery_cost - o.payment_cost - o.discount - o.refund_cost - o.support_cost)) AS INTEGER) AS contribution_per_order,
  ROUND(100.0 * AVG(o.repeat_within_30_days), 1)                  AS repeat_rate
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id AND o.successful_order = 1
GROUP BY u.customer_segment
ORDER BY users DESC;
