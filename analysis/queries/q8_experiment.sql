-- Q8. A/B test readout: orders per user, treatment vs control (4-week simulated test)
--     Variance is computed here; the confidence interval is finished in run_analysis.py
--     because SQLite has no built-in SQRT on all builds.
SELECT
  experiment_group,
  COUNT(*)                                            AS users,
  ROUND(AVG(orders), 3)                               AS avg_orders,
  AVG(orders * orders) - AVG(orders) * AVG(orders)    AS var_orders,
  ROUND(100.0 * AVG(converted), 1)                    AS conversion_rate,
  CAST(ROUND(AVG(gmv)) AS INTEGER)                    AS avg_gmv,
  ROUND(AVG(recommendation_clicks), 1)                AS avg_rec_clicks
FROM experiments
GROUP BY experiment_group;
