-- Q5. Does discount dependency go with weaker retention?
SELECT
  CASE
    WHEN discount_dependency < 0.2 THEN 'Low (<20%)'
    WHEN discount_dependency < 0.4 THEN 'Medium (20-40%)'
    WHEN discount_dependency < 0.6 THEN 'High (40-60%)'
    WHEN discount_dependency < 0.8 THEN 'Very High (60-80%)'
    ELSE 'Extreme (80%+)'
  END                                                                          AS bucket,
  COUNT(*)                                                                     AS users,
  ROUND(100.0 * SUM(retention_status = 'Active')  / COUNT(*), 1)               AS active_pct,
  ROUND(100.0 * SUM(retention_status = 'At Risk') / COUNT(*), 1)               AS at_risk_pct,
  ROUND(100.0 * SUM(retention_status = 'Churned') / COUNT(*), 1)               AS churned_pct
FROM users
GROUP BY bucket
ORDER BY MIN(discount_dependency);
