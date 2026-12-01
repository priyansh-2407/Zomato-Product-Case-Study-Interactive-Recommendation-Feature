-- Q7. Per-order unit economics (successful orders)
SELECT
  COUNT(*)                                                     AS orders,
  CAST(ROUND(AVG(order_value)) AS INTEGER)                     AS avg_order_value,
  ROUND(AVG(restaurant_commission), 1)                         AS avg_commission,
  ROUND(AVG(delivery_fee), 1)                                  AS avg_delivery_fee,
  ROUND(AVG(platform_fee), 1)                                  AS avg_platform_fee,
  ROUND(AVG(restaurant_commission + delivery_fee + platform_fee), 1) AS avg_revenue,
  ROUND(AVG(delivery_cost), 1)                                 AS avg_delivery_cost,
  ROUND(AVG(discount), 1)                                      AS avg_discount,
  ROUND(AVG(payment_cost), 1)                                  AS avg_payment_cost,
  ROUND(AVG(refund_cost), 1)                                   AS avg_refund,
  ROUND(AVG(support_cost), 1)                                  AS avg_support,
  ROUND(AVG(delivery_cost + payment_cost + discount + refund_cost + support_cost), 1) AS avg_cost,
  ROUND(AVG(restaurant_commission + delivery_fee + platform_fee
          - delivery_cost - payment_cost - discount - refund_cost - support_cost), 1) AS avg_contribution
FROM orders
WHERE successful_order = 1;
