-- Q3. Opportunity sizing: how many extra orders if low-intent sessions
--     converted like "cuisine browse" sessions (users who know roughly what they want)?
WITH by_intent AS (
  SELECT intent, COUNT(*) AS sessions, AVG(order_completed) AS conv
  FROM sessions GROUP BY intent
),
benchmark AS (SELECT conv AS bench_conv FROM by_intent WHERE intent = 'cuisine_browse')
SELECT
  SUM(b.sessions)                                              AS low_intent_sessions,
  ROUND(100.0 * SUM(b.sessions) / (SELECT COUNT(*) FROM sessions), 1) AS pct_of_sessions,
  ROUND(100.0 * SUM(b.sessions * b.conv) / SUM(b.sessions), 1) AS current_conv,
  ROUND(100.0 * (SELECT bench_conv FROM benchmark), 1)         AS benchmark_conv,
  ROUND(SUM(b.sessions * ((SELECT bench_conv FROM benchmark) - b.conv)), 0) AS extra_orders,
  (SELECT SUM(order_completed) FROM sessions)                  AS current_orders
FROM by_intent b
WHERE b.intent IN ('vague_craving', 'exploration');
