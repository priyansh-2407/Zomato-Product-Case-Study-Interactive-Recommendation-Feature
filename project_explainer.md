# How Too Maaa Zooo Works: Explainer & Interview Prep

A guide to every moving part of this project, and how to talk about it honestly in interviews.

---

## 1. The one-paragraph pitch

> "I asked how Zomato could get existing users to order more often without leaning on discounts. I framed nine
> hypotheses, prioritised with RICE, and picked discovery friction for low-intent sessions. I targeted Occasional
> users because they're the largest, already engaged, and profitable per order. I designed Too Maaa Zooo, an
> intent-first entry point that returns five explained picks, wrote the PRD, prototyped it, designed a
> segment-stratified A/B test, and modelled the business case after cannibalisation, which comes to about ₹31 Cr a year
> in the base scenario. The behavioural analysis uses a synthetic dataset I built, so it shows the method rather than
> proving facts about Zomato."

---

## 2. Pipeline

```
src/data_generation.py  ──►  data/*.csv
                                 │
analysis/queries/*.sql  ──►  analysis/run_analysis.py  ──►  analysis/results/*.csv
                                                         └─►  web/sql-data.js  ──►  web/index.html (site)
```

- `data_generation.py` is **seeded** (`np.random.seed(42)`), so running it again gives identical CSVs.
- `run_analysis.py` loads the CSVs into **SQLite**, runs each `.sql` file exactly as written, and writes the results.
  The site shows the same SQL text and fills its "finding" sentences from the results, so nothing is hand-typed.
- `src/unit_economics.py` reads the segment results, so the Python model, site and docs all use the same numbers.

---

## 3. The synthetic data (and why it's honest)

The top of `src/data_generation.py` lists every behavioural assumption:

| Code | Assumption | Shows up in |
|---|---|---|
| A1 | Monthly order frequency by segment (e.g. Heavy 4–8, Occasional 1–3) | Q4 orders/month |
| A2 | AOV by segment; order value = 60% user AOV + 40% restaurant AOV | Q4 AOV |
| A3 | Discount dependency by segment | Q4 discounts, Q7 discount cost |
| A4 | P(active) falls with discount dependency | Q5 |
| A5 | 30-day repeat propensity by segment, rating, ETA reliability, lateness | Q4 repeat, Q6 |
| A6 | Click and cart rates by session intent (vague craving lowest, reorder highest) | Q1–Q3 |
| A7 | Experiment lift by segment (Occasional +8%, Heavy 0%, …) | Q8 |

Orders cover a **4-month window (Sep–Dec 2025)**, which is why orders/month = orders ÷ users ÷ 4.
Sessions are an **independent sample** of 100K sessions and are not linked one-to-one with orders.

**What's deliberately *not* in the data:** choice overload. Nothing makes conversion fall when more restaurants are
shown, because the data can't test it, and pretending otherwise would be circular.

---

## 4. The nine queries, and what to say about each

| # | Question | Result (synthetic) | What to say |
|---|---|---|---|
| Q1 | Where do sessions drop off? | 100% → 74.7% click → 65.0% menu → 28.7% cart → 21.8% checkout → 18.8% order | "The losses are before the cart. Payments aren't the problem." |
| Q2 | Do low-intent sessions convert less? | vague craving 11.0% vs reorder 32.3% | "That gap is an input assumption here. Step one at Zomato would be checking it in real logs." |
| Q3 | How big is the prize? | Low-intent = 34.9% of sessions; closing the gap to 'cuisine browse' (17.8%) = +2,102 orders per 100K sessions (+11.2%) | "That's a ceiling. The impact model uses a much smaller lift." |
| Q4 | Which segment? | Occasional: 34.9% of users, 1.98 orders/mo, ₹34 contribution; Discount-Driven ₹9 | "Largest and profitable per order. Growth there doesn't need discounts." |
| Q5 | Discounts vs retention | 86.1% active at low dependency vs 32.3% at 80%+ | "Correlation, and assumed. It mirrors the industry pattern." |
| Q6 | Late delivery | 10.2% late; repeat 19.0% vs 35.0% on time | "So ETA reliability is in the ranking and late rate is a guardrail." |
| Q7 | Unit economics | AOV ₹409, revenue ₹124.7, cost ₹89.2, contribution ₹35.6 (8.7%) | "Delivery and discounts are the big costs. Discounts are controllable." |
| Q8 | A/B readout | Raw +6.9% (p = 0.015) → **+4.0% segment-adjusted**; ~9,452 users/arm for 80% power | See section 6. |

SQL techniques to mention: CTEs (Q3), `UNION ALL` funnels (Q1), conditional aggregation like `SUM(x = 'y')` and `AVG(CASE …)` (Q5, Q8b),
`LEFT JOIN` with filters in the join (Q4), and computing variance in SQL (Q8).

---

## 5. The recommender

`web/app.js` (prototype) and `src/recommendation_engine.py` (Python reference) use the same logic:

1. **Filter:** availability, budget, ETA, distance, diet.
2. **Score** each restaurant 0–100 on 7 signals, then take the weighted average:
   preference 30%, quality 20%, ETA reliability 15%, price fit 15%, distance 10%, availability 10%, novelty 0–20%.
3. **Diversity rules:** at most 2 restaurants of the same cuisine in the top 5. New restaurants get a novelty boost
   in scoring. (The PRD's full design also reserves 10–15% of slots for new restaurants. The prototype approximates
   that through the novelty signal, so say so if asked.)
4. **Explain:** each pick lists the top reasons it scored well.

**Why rule-based, not ML?** "For v1 it's explainable, ships without training data, and gives a baseline to beat.
Once TMZ logs which picks users order, a learned ranker becomes worth building. That's Phase 2+ on the roadmap."

The prototype's 100 restaurants use invented, cuisine-matched names and a seeded random generator, so the same
inputs always give the same picks.

---

## 6. The experiment lesson (your best interview story)

The simulated test assigned users 50/50 **without** stratifying by segment. By chance, the treatment arm got a slightly
different mix of heavy and light users. Comparing raw averages gave **+6.9%**. Comparing within each segment and
re-weighting gave **+4.0%**. Most of the true effect sits in Occasional (+10.6%) and New (+7.2%) users, as designed,
while segments with no assumed effect show noise (Heavy +1.8%, Premium −0.9%).

**What to say:** "Raw lifts can be inflated by random imbalance. In the real test I'd stratify randomisation by
segment, or use CUPED with pre-period orders, pre-register the primary metric, and size the test for the adjusted
effect."

---

## 7. Business case

`net orders/month = eligible users × frequency lift × (1 − cannibalisation)`
`annual contribution = net orders × contribution per order × 12`

Base: 5M × 0.2 × 0.75 = 750K orders/month × ₹34 × 12 ≈ **₹30.6 Cr/year**
(Conservative ≈ ₹8 Cr, Upside ≈ ₹83 Cr.)

Why there's no LTV/CAC: TMZ serves *existing* users, so there's no acquisition cost to pay back.

---

## 8. Tough questions, honest answers

**"Isn't your analysis circular? You made up the data."**
"Yes, by design, and I say so on the site. The data shows the workflow I'd run. Every pattern is a documented
assumption, so nobody can mistake it for Zomato data. With real logs, the same SQL runs unchanged."

**"Why should I believe the intent gap exists?"**
"You shouldn't yet. That's why Phase 0 is instrumentation: tag session intent, then re-run Q2 and Q3. If the
gap isn't there, the case changes."

**"Isn't this just choice overload?"**
"It's related, but I don't claim it. The research is mixed. A 2010 meta-analysis of 50 experiments found an average
effect near zero. What I do claim is narrower: users without a clear intent are poorly served by a browse-first
feed. The experiment can test a curated short list against the full feed directly."

**"How do you know the orders are incremental?"**
"Measure total orders per user in treatment vs control, not orders that came through TMZ. Cannibalisation is
the gap between TMZ-attributed orders and true incremental orders."

**"What would make you kill it?"**
"Orders per user down vs control, contribution per order down, or a guardrail breaking: cancellations, late
deliveries or restaurant concentration. Those rules are written down before the test starts."

---

## 9. Metrics, sensitivity and tests (talking points)

- **Metric tree:** "TMZ should move one driver, low-intent session conversion, while clear-intent conversion,
  contribution per order and discounts stay flat. Feature metrics like pick CTR only explain the result; they're never the success criterion."
- **Instrumentation:** "Phase 0 logs `session_first_action` before anything is built, so we can check the intent gap on
  real data first. Exposure is logged when a user could first see TMZ, so the effect isn't diluted."
- **Sensitivity:** "Lift and reach dominate. Break-even is +0.02 orders/user/month, a tenth of the target, so the
  downside is small and the test is about sizing the upside."
- **Engineering:** "25 tests run in CI: the data regenerates byte-for-byte, the site's numbers match a fresh SQL run,
  and the Python and website recommenders rank identically across 68 scenarios. The site only deploys if they pass."

## 10. File map

| File | Purpose |
|---|---|
| `src/data_generation.py` | Seeded synthetic data with assumptions A1–A7 |
| `analysis/queries/*.sql` | The 9 queries |
| `analysis/run_analysis.py` | Runs the SQL, computes experiment stats, writes `web/sql-data.js` |
| `src/recommendation_engine.py` | Python reference of the ranking logic |
| `src/unit_economics.py` | Scenario model fed by the SQL results |
| `web/index.html`, `app.js`, `data.js`, `styles.css` | The interactive case study |
| `docs/` | Case study, PRD, metrics plan, experiment plan, algorithm, sources, interview prep |
| `tests/` | 25 pytest checks + `js_harness.js`, which runs the website's own JavaScript in Node |
