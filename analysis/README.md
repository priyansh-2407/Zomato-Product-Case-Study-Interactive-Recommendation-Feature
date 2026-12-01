# SQL Analysis

Nine queries that answer the product questions in the case study. They run against the synthetic CSVs in `data/` using SQLite (Python standard library, no database server needed).

```bash
python analysis/run_analysis.py
```

This loads `data/*.csv` into an in-memory SQLite database, runs every file in `queries/`, saves each result to `results/<query>.csv`, and writes `web/sql-data.js` for the website. The SQL shown on the site is read from these files, and the "finding" text is filled in from the results.

| Query | Product question | Technique |
|---|---|---|
| `q1_funnel.sql` | Where do sessions drop off before an order? | `UNION ALL` funnel, conditional `SUM` |
| `q2_intent.sql` | Do sessions without a clear intent convert less? | `GROUP BY`, conversion rate |
| `q3_opportunity.sql` | How big is the prize if low-intent sessions converted better? | CTEs, benchmark comparison, sizing |
| `q4_segments.sql` | Which segment has profitable frequency headroom? | `LEFT JOIN`, per-order contribution |
| `q5_discount_retention.sql` | Does discount dependency go with weaker retention? | `CASE` bucketing, distribution |
| `q6_late_delivery.sql` | How much does a late delivery hurt repeat ordering? | Guardrail comparison |
| `q7_unit_economics.sql` | What does one order earn? | Revenue and cost decomposition |
| `q8_experiment.sql` | Did the simulated A/B test show a lift? | Means and variance (CI finished in Python) |
| `q8b_experiment_by_segment.sql` | Where does the lift come from? | Pivot with conditional `AVG` |

`run_analysis.py` also computes the confidence interval, p-value, a **segment-adjusted lift** (removes lift caused by random imbalance in segment mix between arms) and the **sample size** needed per arm for 80% power.

> **Remember:** the data is synthetic, so these queries recover the assumptions in `src/data_generation.py` (A1–A7). They show the workflow, not facts about Zomato.
