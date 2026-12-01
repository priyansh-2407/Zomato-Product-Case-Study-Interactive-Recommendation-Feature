// ============================================================
// GENERATED FILE: do not edit by hand.
// Produced by `python analysis/run_analysis.py`, which runs the SQL in
// analysis/queries/ against the synthetic CSVs in data/ (SQLite).
// Synthetic data: does not represent Zomato internal data.
// ============================================================

const SQL_RESULTS = {
  "q1_funnel": {
    "steps": [
      {
        "stage": "App Open (Sessions)",
        "count": 100000,
        "pct": 100.0
      },
      {
        "stage": "Restaurant Click",
        "count": 74734,
        "pct": 74.7
      },
      {
        "stage": "Menu View",
        "count": 64973,
        "pct": 65.0
      },
      {
        "stage": "Cart Created",
        "count": 28670,
        "pct": 28.7
      },
      {
        "stage": "Checkout Started",
        "count": 21810,
        "pct": 21.8
      },
      {
        "stage": "Order Completed",
        "count": 18846,
        "pct": 18.8
      }
    ]
  },
  "q2_intent": [
    {
      "intent": "vague_craving",
      "sessions": 24951,
      "orders": 2757,
      "conversion_rate": 11.0
    },
    {
      "intent": "exploration",
      "sessions": 9926,
      "orders": 1355,
      "conversion_rate": 13.7
    },
    {
      "intent": "deal_hunting",
      "sessions": 13041,
      "orders": 2145,
      "conversion_rate": 16.4
    },
    {
      "intent": "cuisine_browse",
      "sessions": 15176,
      "orders": 2704,
      "conversion_rate": 17.8
    },
    {
      "intent": "specific_dish",
      "sessions": 9961,
      "orders": 2186,
      "conversion_rate": 21.9
    },
    {
      "intent": "specific_restaurant",
      "sessions": 14935,
      "orders": 3822,
      "conversion_rate": 25.6
    },
    {
      "intent": "reorder",
      "sessions": 12010,
      "orders": 3877,
      "conversion_rate": 32.3
    }
  ],
  "q3_opportunity": {
    "low_intent_sessions": 34877,
    "pct_of_sessions": 34.9,
    "current_conv": 11.8,
    "benchmark_conv": 17.8,
    "extra_orders": 2102.0,
    "current_orders": 18846
  },
  "q4_segments": [
    {
      "segment": "Occasional",
      "users": 1746,
      "pct_base": 34.9,
      "orders_per_month": 1.98,
      "avg_aov": 390,
      "avg_discount": 13,
      "contribution_per_order": 34,
      "repeat_rate": 27.7
    },
    {
      "segment": "Churn-Risk",
      "users": 972,
      "pct_base": 19.4,
      "orders_per_month": 0.45,
      "avg_aov": 361,
      "avg_discount": 17,
      "contribution_per_order": 25,
      "repeat_rate": 8.0
    },
    {
      "segment": "Discount-Driven",
      "users": 786,
      "pct_base": 15.7,
      "orders_per_month": 2.95,
      "avg_aov": 329,
      "avg_discount": 28,
      "contribution_per_order": 9,
      "repeat_rate": 18.4
    },
    {
      "segment": "New",
      "users": 609,
      "pct_base": 12.2,
      "orders_per_month": 1.05,
      "avg_aov": 376,
      "avg_discount": 19,
      "contribution_per_order": 26,
      "repeat_rate": 22.0
    },
    {
      "segment": "Heavy",
      "users": 495,
      "pct_base": 9.9,
      "orders_per_month": 5.77,
      "avg_aov": 422,
      "avg_discount": 10,
      "contribution_per_order": 42,
      "repeat_rate": 52.8
    },
    {
      "segment": "Premium",
      "users": 392,
      "pct_base": 7.8,
      "orders_per_month": 4.45,
      "avg_aov": 558,
      "avg_discount": 7,
      "contribution_per_order": 69,
      "repeat_rate": 43.3
    }
  ],
  "q5_discount": [
    {
      "bucket": "Low (<20%)",
      "users": 876,
      "active_pct": 86.1,
      "at_risk_pct": 9.6,
      "churned_pct": 4.3
    },
    {
      "bucket": "Medium (20-40%)",
      "users": 2092,
      "active_pct": 60.0,
      "at_risk_pct": 23.9,
      "churned_pct": 16.1
    },
    {
      "bucket": "High (40-60%)",
      "users": 1222,
      "active_pct": 38.1,
      "at_risk_pct": 36.3,
      "churned_pct": 25.7
    },
    {
      "bucket": "Very High (60-80%)",
      "users": 386,
      "active_pct": 33.2,
      "at_risk_pct": 38.6,
      "churned_pct": 28.2
    },
    {
      "bucket": "Extreme (80%+)",
      "users": 424,
      "active_pct": 32.3,
      "at_risk_pct": 40.3,
      "churned_pct": 27.4
    }
  ],
  "q6_eta": {
    "late": {
      "delivery_status": "late",
      "orders": 4685,
      "repeat_rate": 19.0,
      "avg_rating": 3.05
    },
    "on_time": {
      "delivery_status": "on_time",
      "orders": 41099,
      "repeat_rate": 35.0,
      "avg_rating": 3.91
    }
  },
  "q7_economics": {
    "orders": 45784,
    "avg_order_value": 409,
    "avg_commission": 81.9,
    "avg_delivery_fee": 32.9,
    "avg_platform_fee": 10.0,
    "avg_revenue": 124.7,
    "avg_delivery_cost": 61.8,
    "avg_discount": 15.0,
    "avg_payment_cost": 7.4,
    "avg_refund": 4.0,
    "avg_support": 1.0,
    "avg_cost": 89.2,
    "avg_contribution": 35.6,
    "margin_pct": 8.7
  },
  "q8_experiment": {
    "control": {
      "users": 2486,
      "avg_orders": 2.327,
      "conversion_rate": 76.4,
      "avg_gmv": 967,
      "avg_rec_clicks": 0.0
    },
    "treatment": {
      "users": 2514,
      "avg_orders": 2.488,
      "conversion_rate": 79.0,
      "avg_gmv": 1023,
      "avg_rec_clicks": 4.6
    },
    "diff": 0.161,
    "rel_lift_pct": 6.9,
    "ci_low": 0.031,
    "ci_high": 0.291,
    "p_value": 0.0149,
    "significant": true,
    "n_needed_per_arm": 9452,
    "by_segment": [
      {
        "segment": "Churn-Risk",
        "control_orders": 0.43,
        "treatment_orders": 0.43,
        "control_users": 500,
        "treatment_users": 472,
        "lift_pct": 0.0
      },
      {
        "segment": "Discount-Driven",
        "control_orders": 3.07,
        "treatment_orders": 3.09,
        "control_users": 381,
        "treatment_users": 405,
        "lift_pct": 0.7
      },
      {
        "segment": "Heavy",
        "control_orders": 6.08,
        "treatment_orders": 6.19,
        "control_users": 238,
        "treatment_users": 257,
        "lift_pct": 1.8
      },
      {
        "segment": "New",
        "control_orders": 1.25,
        "treatment_orders": 1.34,
        "control_users": 314,
        "treatment_users": 295,
        "lift_pct": 7.2
      },
      {
        "segment": "Occasional",
        "control_orders": 1.98,
        "treatment_orders": 2.19,
        "control_users": 860,
        "treatment_users": 886,
        "lift_pct": 10.6
      },
      {
        "segment": "Premium",
        "control_orders": 4.46,
        "treatment_orders": 4.42,
        "control_users": 193,
        "treatment_users": 199,
        "lift_pct": -0.9
      }
    ],
    "adjusted_lift_pct": 4.0
  },
  "summary": {
    "sessions": 100000,
    "session_conversion": 18.8,
    "occasional_pct": 34.9,
    "occasional_orders_per_month": 1.98,
    "occasional_contribution": 34,
    "contribution_per_order": 35.6,
    "avg_order_value": 409,
    "vague_conversion": 11.0,
    "reorder_conversion": 32.3,
    "experiment_rel_lift": 6.9,
    "experiment_adjusted_lift": 4.0,
    "experiment_significant": true,
    "experiment_p_value": 0.0149
  }
};

const SQL_QUERIES = [
  {
    "id": "q1",
    "category": "Funnel",
    "question": "Where do sessions drop off before an order?",
    "sql": "-- Q1. Where do sessions drop off on the way to an order?\nSELECT 'App Open (Sessions)' AS stage, 1 AS step, COUNT(*) AS sessions FROM sessions\nUNION ALL SELECT 'Restaurant Click', 2, SUM(restaurant_clicks > 0) FROM sessions\nUNION ALL SELECT 'Menu View',        3, SUM(menu_views > 0)        FROM sessions\nUNION ALL SELECT 'Cart Created',     4, SUM(cart_created)          FROM sessions\nUNION ALL SELECT 'Checkout Started', 5, SUM(checkout_started)      FROM sessions\nUNION ALL SELECT 'Order Completed',  6, SUM(order_completed)       FROM sessions\nORDER BY step;",
    "resultKey": "q1_funnel",
    "chartType": "funnel_bar",
    "finding": "Of 100,000 sessions, 74.7% click a restaurant and 18.8% end in an order. The largest single drop is Menu View → Cart Created (36.3 pp).",
    "interpretation": "Losses are spread across discovery (no click, no menu view) and decision (menu view without a cart). Checkout and payment lose comparatively little, so the problem sits before the cart, not in payments.",
    "decision": "Focus on the pre-cart discovery step. Checkout optimisation is a smaller lever."
  },
  {
    "id": "q2",
    "category": "Discovery",
    "question": "Do sessions without a clear intent convert less?",
    "sql": "-- Q2. Do sessions without a clear intent convert less?\nSELECT\n  intent,\n  COUNT(*)                                          AS sessions,\n  SUM(order_completed)                              AS orders,\n  ROUND(100.0 * SUM(order_completed) / COUNT(*), 1) AS conversion_rate\nFROM sessions\nGROUP BY intent\nORDER BY conversion_rate;",
    "resultKey": "q2_intent",
    "chartType": "intent_bar",
    "finding": "\"Vague craving\" sessions convert at 11.0% versus 32.3% for reorders, and they are the largest intent group (24,951 sessions).",
    "interpretation": "The current browse-first experience serves users who already know what they want. Note: in this synthetic dataset the gap is an input assumption (see src/data_generation.py, A6), so it illustrates the analysis rather than proving the gap exists at Zomato. Real session logs would be needed to confirm it.",
    "decision": "Design for low-intent sessions first, and verify the gap in real data during Phase 0 instrumentation."
  },
  {
    "id": "q3",
    "category": "Sizing",
    "question": "How big is the prize if low-intent sessions converted better?",
    "sql": "-- Q3. Opportunity sizing: how many extra orders if low-intent sessions\n--     converted like \"cuisine browse\" sessions (users who know roughly what they want)?\nWITH by_intent AS (\n  SELECT intent, COUNT(*) AS sessions, AVG(order_completed) AS conv\n  FROM sessions GROUP BY intent\n),\nbenchmark AS (SELECT conv AS bench_conv FROM by_intent WHERE intent = 'cuisine_browse')\nSELECT\n  SUM(b.sessions)                                              AS low_intent_sessions,\n  ROUND(100.0 * SUM(b.sessions) / (SELECT COUNT(*) FROM sessions), 1) AS pct_of_sessions,\n  ROUND(100.0 * SUM(b.sessions * b.conv) / SUM(b.sessions), 1) AS current_conv,\n  ROUND(100.0 * (SELECT bench_conv FROM benchmark), 1)         AS benchmark_conv,\n  ROUND(SUM(b.sessions * ((SELECT bench_conv FROM benchmark) - b.conv)), 0) AS extra_orders,\n  (SELECT SUM(order_completed) FROM sessions)                  AS current_orders\nFROM by_intent b\nWHERE b.intent IN ('vague_craving', 'exploration');",
    "resultKey": "q3_opportunity",
    "chartType": "opportunity_summary",
    "finding": "Low-intent sessions (vague craving + exploration) are 34.9% of traffic and convert at 11.8%. Lifting them to the 'cuisine browse' rate (17.8%) adds ~2,102 orders per 100,000 sessions (+11.2% orders).",
    "interpretation": "This is a ceiling, not a forecast: it assumes TMZ fully closes the gap to a moderately clear-intent session. The impact model later in the case uses a far more conservative lift.",
    "decision": "The opportunity is large enough to justify an experiment. Size the real lift with the A/B test, not this ceiling."
  },
  {
    "id": "q4",
    "category": "Segmentation",
    "question": "Which segment has profitable frequency headroom?",
    "sql": "-- Q4. Which segment has profitable frequency headroom?\n--     Orders cover a 4-month window, so orders per month = orders / users / 4.\nSELECT\n  u.customer_segment                                              AS segment,\n  COUNT(DISTINCT u.user_id)                                       AS users,\n  ROUND(100.0 * COUNT(DISTINCT u.user_id) / (SELECT COUNT(*) FROM users), 1) AS pct_base,\n  ROUND(1.0 * COUNT(o.order_id) / COUNT(DISTINCT u.user_id) / 4, 2) AS orders_per_month,\n  CAST(ROUND(AVG(o.order_value)) AS INTEGER)                    AS avg_aov,\n  CAST(ROUND(AVG(o.discount)) AS INTEGER)                       AS avg_discount,\n  CAST(ROUND(AVG(o.restaurant_commission + o.delivery_fee + o.platform_fee\n          - o.delivery_cost - o.payment_cost - o.discount - o.refund_cost - o.support_cost)) AS INTEGER) AS contribution_per_order,\n  ROUND(100.0 * AVG(o.repeat_within_30_days), 1)                  AS repeat_rate\nFROM users u\nLEFT JOIN orders o ON o.user_id = u.user_id AND o.successful_order = 1\nGROUP BY u.customer_segment\nORDER BY users DESC;",
    "resultKey": "q4_segments",
    "chartType": "segment_table",
    "finding": "Occasional users are the largest segment (34.9% of users) at 1.98 orders/month versus 5.77 for Heavy users. They earn ₹34 contribution per order versus ₹9 for Discount-Driven users.",
    "interpretation": "Occasional users already trust the platform and are not discount-led, so each extra order from them is profitable. Discount-Driven users order often but earn little per order.",
    "decision": "Target Occasional users. Moving them from 1.98 to ~2.2 orders/month is the success goal."
  },
  {
    "id": "q5",
    "category": "Retention",
    "question": "Does discount dependency go with weaker retention?",
    "sql": "-- Q5. Does discount dependency go with weaker retention?\nSELECT\n  CASE\n    WHEN discount_dependency < 0.2 THEN 'Low (<20%)'\n    WHEN discount_dependency < 0.4 THEN 'Medium (20-40%)'\n    WHEN discount_dependency < 0.6 THEN 'High (40-60%)'\n    WHEN discount_dependency < 0.8 THEN 'Very High (60-80%)'\n    ELSE 'Extreme (80%+)'\n  END                                                                          AS bucket,\n  COUNT(*)                                                                     AS users,\n  ROUND(100.0 * SUM(retention_status = 'Active')  / COUNT(*), 1)               AS active_pct,\n  ROUND(100.0 * SUM(retention_status = 'At Risk') / COUNT(*), 1)               AS at_risk_pct,\n  ROUND(100.0 * SUM(retention_status = 'Churned') / COUNT(*), 1)               AS churned_pct\nFROM users\nGROUP BY bucket\nORDER BY MIN(discount_dependency);",
    "resultKey": "q5_discount",
    "chartType": "discount_stacked",
    "finding": "86.1% of low-dependency users are active, versus 32.3% of users with 80%+ dependency.",
    "interpretation": "Correlation, not causation, and an input assumption in this synthetic data (A4). It mirrors the widely reported pattern that discount-acquired users churn when offers stop.",
    "decision": "Grow frequency through better discovery, not bigger discounts. Contribution per order is a guardrail in the A/B test."
  },
  {
    "id": "q6",
    "category": "Guardrail",
    "question": "How much does a late delivery hurt repeat ordering?",
    "sql": "-- Q6. How much does a late delivery hurt repeat ordering? (guardrail metric)\nSELECT\n  CASE WHEN late_delivery = 1 THEN 'late' ELSE 'on_time' END AS delivery_status,\n  COUNT(*)                                    AS orders,\n  ROUND(100.0 * AVG(repeat_within_30_days), 1) AS repeat_rate,\n  ROUND(AVG(rating), 2)                        AS avg_rating\nFROM orders\nWHERE successful_order = 1\nGROUP BY delivery_status;",
    "resultKey": "q6_eta",
    "chartType": "eta_comparison",
    "finding": "10.2% of orders arrive late. Their 30-day repeat rate is 19.0% versus 35.0% for on-time orders.",
    "interpretation": "Delivery reliability matters for retention. A recommender that pushes users toward unreliable restaurants could raise orders today and lower repeat rates later.",
    "decision": "ETA reliability gets 15% weight in ranking, and late-delivery rate is a guardrail metric."
  },
  {
    "id": "q7",
    "category": "Economics",
    "question": "What does one order earn?",
    "sql": "-- Q7. Per-order unit economics (successful orders)\nSELECT\n  COUNT(*)                                                     AS orders,\n  CAST(ROUND(AVG(order_value)) AS INTEGER)                     AS avg_order_value,\n  ROUND(AVG(restaurant_commission), 1)                         AS avg_commission,\n  ROUND(AVG(delivery_fee), 1)                                  AS avg_delivery_fee,\n  ROUND(AVG(platform_fee), 1)                                  AS avg_platform_fee,\n  ROUND(AVG(restaurant_commission + delivery_fee + platform_fee), 1) AS avg_revenue,\n  ROUND(AVG(delivery_cost), 1)                                 AS avg_delivery_cost,\n  ROUND(AVG(discount), 1)                                      AS avg_discount,\n  ROUND(AVG(payment_cost), 1)                                  AS avg_payment_cost,\n  ROUND(AVG(refund_cost), 1)                                   AS avg_refund,\n  ROUND(AVG(support_cost), 1)                                  AS avg_support,\n  ROUND(AVG(delivery_cost + payment_cost + discount + refund_cost + support_cost), 1) AS avg_cost,\n  ROUND(AVG(restaurant_commission + delivery_fee + platform_fee\n          - delivery_cost - payment_cost - discount - refund_cost - support_cost), 1) AS avg_contribution\nFROM orders\nWHERE successful_order = 1;",
    "resultKey": "q7_economics",
    "chartType": "economics_waterfall",
    "finding": "Average order ₹409: revenue ₹124.7 minus variable cost ₹89.2 = ₹35.6 contribution (8.7% of order value).",
    "interpretation": "Delivery cost (₹61.8) and discounts (₹15.0) are the largest costs. Discounts are the most controllable, which is why the solution avoids them.",
    "decision": "The business-impact model below uses this contribution per order."
  },
  {
    "id": "q8",
    "category": "Experiment",
    "question": "Did the (simulated) A/B test show a lift?",
    "sql": "-- Q8. A/B test readout: orders per user, treatment vs control (4-week simulated test)\n--     Variance is computed here; the confidence interval is finished in run_analysis.py\n--     because SQLite has no built-in SQRT on all builds.\nSELECT\n  experiment_group,\n  COUNT(*)                                            AS users,\n  ROUND(AVG(orders), 3)                               AS avg_orders,\n  AVG(orders * orders) - AVG(orders) * AVG(orders)    AS var_orders,\n  ROUND(100.0 * AVG(converted), 1)                    AS conversion_rate,\n  CAST(ROUND(AVG(gmv)) AS INTEGER)                    AS avg_gmv,\n  ROUND(AVG(recommendation_clicks), 1)                AS avg_rec_clicks\nFROM experiments\nGROUP BY experiment_group;\n\n-- Q8b. Where does the lift come from? Orders per user by segment and group\nSELECT\n  customer_segment AS segment,\n  ROUND(AVG(CASE WHEN experiment_group = 'control'   THEN orders END), 2) AS control_orders,\n  ROUND(AVG(CASE WHEN experiment_group = 'treatment' THEN orders END), 2) AS treatment_orders,\n  SUM(experiment_group = 'control')   AS control_users,\n  SUM(experiment_group = 'treatment') AS treatment_users\nFROM experiments\nGROUP BY customer_segment\nORDER BY customer_segment;",
    "resultKey": "q8_experiment",
    "chartType": "experiment_table",
    "finding": "Treatment users placed 2.488 orders vs 2.327 in control over 4 weeks: +6.9% (95% CI +0.031 to +0.291 orders/user, p = 0.015), statistically significant at 95%.",
    "interpretation": "The lift is concentrated in Occasional (+10.6%) and New (+7.2%) users, the segments TMZ targets. Adjusting for segment mix gives +4.0% rather than +6.9%: part of the headline lift came from the treatment arm randomly receiving a different mix of users. In the real test, stratify randomisation by segment (or use CUPED) and report the adjusted number.",
    "decision": "Detecting a 4.0% lift with 80% power needs ~9,452 users per arm. Run the real test at that scale for 4-6 weeks, with guardrails on contribution per order, cancellations and late deliveries."
  }
];
