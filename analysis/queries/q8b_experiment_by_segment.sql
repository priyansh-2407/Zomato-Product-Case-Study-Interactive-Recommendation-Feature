-- Q8b. Where does the lift come from? Orders per user by segment and group
SELECT
  customer_segment AS segment,
  ROUND(AVG(CASE WHEN experiment_group = 'control'   THEN orders END), 2) AS control_orders,
  ROUND(AVG(CASE WHEN experiment_group = 'treatment' THEN orders END), 2) AS treatment_orders,
  SUM(experiment_group = 'control')   AS control_users,
  SUM(experiment_group = 'treatment') AS treatment_users
FROM experiments
GROUP BY customer_segment
ORDER BY customer_segment;
