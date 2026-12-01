# Case Study: Increasing Profitable Order Frequency at Zomato

> **"How can Zomato increase profitable food-order frequency among existing users without becoming overly dependent on discounts?"**

*Priyansh Gupta · IIT Ropar · Independent portfolio project, not affiliated with Zomato / Eternal*

---

## Executive Summary

Zomato (Eternal Ltd.) averaged **22.9M monthly transacting customers** and **₹10,769 Cr food delivery GOV** in Q1 FY26 (public filings). For a mature marketplace, the cheapest growth lever is getting existing users to order a little more often, as long as that growth isn't bought with discounts.

| | |
|---|---|
| **Problem** | Sessions that start without a clear intent ("vague craving", "exploring") convert worst: 11.0% vs 32.3% for reorders (synthetic data, Q2). |
| **Who** | **Occasional users**: 34.9% of users, 1.98 orders/month, ₹34 contribution per order, low discount use. |
| **Solution** | **Too Maaa Zooo (TMZ)**: pick a mood and a few constraints and get 5 ranked picks, each with a "why". Rule-based and explainable for v1. |
| **Success metric** | Incremental successful orders per eligible user per month, with guardrails on contribution per order, cancellations, late deliveries and restaurant concentration. |
| **Validation** | User-level A/B test, stratified by segment. Sized to detect a ~4% lift (≈9.5K users per arm). |
| **Business case** | Base scenario: 5M Occasional users × +0.2 orders/month, minus 25% cannibalisation ≈ **₹31 Cr/year** contribution. |

> **On the data.** Company figures are public. All behavioural analysis uses a **synthetic dataset I generated** (5,000 users, 45,784 successful orders over 4 months, 100,000 sessions). Its patterns come from documented assumptions in `src/data_generation.py`, so the analysis demonstrates the method I'd use on real data. It does not establish facts about Zomato.

---

## 1. Context

### 1.1 Company
Eternal Ltd. (formerly Zomato) runs food delivery (Zomato), quick commerce (Blinkit) and going-out (District). In FY25, consolidated revenue was ₹20,243 Cr with ₹527 Cr profit after tax.

### 1.2 Food delivery, Q1 FY26 (public)
- GOV: ₹10,769 Cr (+16% YoY)
- Adjusted revenue: ₹2,657 Cr (+18% YoY)
- Adjusted EBITDA: 5.0% of NOV (up from 3.9% a year earlier)
- Average monthly transacting customers: 22.9M

### 1.3 Strategic context
- Food delivery growth is moderating while Blinkit grows faster.
- Investors are focused on profitability, so discount-led growth is unattractive.
- Gold membership and personalisation features are already on the roadmap. TMZ extends intent-led discovery to every user.

---

## 2. Problem Discovery

### 2.1 Hypothesis tree
Nine possible reasons existing users don't order more, each tagged with how strong the evidence is today:

| Hypothesis | Status | Evidence today |
|---|---|---|
| **Lack of food intent** | Leading hypothesis | Observed browse-first UI + research; illustrated in synthetic data (Q2) |
| **Discovery friction** | Leading hypothesis | Observed product behaviour; prioritised by RICE |
| Choice overload | **Untested: needs an experiment** | Research is mixed: a 2010 meta-analysis of 50 experiments (Scheibehenne et al.) found an average effect near zero. Not modelled in the synthetic data. |
| Delivery friction | Real, but ops-owned | Illustrated in Q6; used as a guardrail |
| Price sensitivity | Plausible, out of scope | Owned by pricing; the solution avoids discount levers |
| Poor previous experience | Plausible | Needs complaint and rating data |
| Lack of reorder habit | Plausible, partly addressed | "My usuals" mode in the prototype |
| Restaurant availability | Lower priority | Needs supply data by area and time |
| Competition & alternatives | Context | Needs cross-app panel data |

**Why I don't claim choice overload.** It's an intuitive story ("300K restaurants is too many"), but the evidence is context-dependent, and the synthetic data can't test it. The honest position: it's a hypothesis the A/B test can probe (short curated list vs full feed). It isn't a finding.

### 2.2 Prioritisation (RICE + strategic fit)
Score = Reach × Impact × Confidence ÷ Effort × (Strategic fit ÷ 10), all on 1–10 scales. These are judgement calls, written down so they can be challenged.

| Problem | Reach | Impact | Confidence | Effort | Strategic fit | Score |
|---|---|---|---|---|---|---|
| **Discovery friction** | 9 | 8 | 7 | 5 | 9 | **90.7** |
| Reorder experience | 6 | 7 | 6 | 3 | 7 | 58.8 |
| Delivery reliability | 10 | 7 | 8 | 8 | 7 | 49.0 |
| Checkout pricing | 8 | 6 | 8 | 4 | 5 | 48.0 |
| Rating/review UX | 5 | 4 | 7 | 3 | 4 | 18.7 |
| Offers optimisation | 7 | 5 | 6 | 6 | 3 | 10.5 |
| Restaurant availability | 4 | 6 | 5 | 9 | 6 | 8.0 |

**Decision:** discovery friction for low-intent sessions. It touches most sessions and can be solved inside the product team's own surface, without discounts. Delivery reliability has more reach but sits with operations, so it becomes a guardrail. Reorder experience is a strong second bet.

---

## 3. Evidence (SQL on synthetic data)

All queries are in `analysis/queries/` and run with `python analysis/run_analysis.py` (SQLite, standard library only).

### 3.1 Funnel (Q1)
| Stage | Sessions | % of opens | Drop |
|---|---|---|---|
| App open | 100,000 | 100% | — |
| Restaurant click | 74,734 | 74.7% | −25.3 pp |
| Menu view | 64,973 | 65.0% | −9.7 pp |
| Cart created | 28,670 | 28.7% | **−36.3 pp** |
| Checkout started | 21,810 | 21.8% | −6.9 pp |
| Order completed | 18,846 | 18.8% | −3.0 pp |

Losses concentrate before the cart (no click, or a menu view without a decision). Checkout and payment lose comparatively little.

### 3.2 Intent (Q2) and opportunity sizing (Q3)
| Intent | Sessions | Conversion |
|---|---|---|
| vague_craving | 24,951 | **11.0%** |
| exploration | 9,926 | 13.7% |
| deal_hunting | 13,041 | 16.4% |
| cuisine_browse | 15,176 | 17.8% |
| specific_dish | 9,961 | 21.9% |
| specific_restaurant | 14,935 | 25.6% |
| reorder | 12,010 | 32.3% |

Low-intent sessions (vague craving + exploration) are **34.9%** of traffic and convert at **11.8%**. Lifting them to the "cuisine browse" rate (17.8%) would add ~**2,102 orders per 100K sessions (+11.2%)**. That's a ceiling, not a forecast. It justifies running an experiment.

### 3.3 Segments (Q4)
Orders cover a 4-month window, so orders/month = orders ÷ users ÷ 4.

| Segment | % users | Orders/mo | AOV | Discount/order | Contribution/order | 30-day repeat |
|---|---|---|---|---|---|---|
| **Occasional** | **34.9%** | **1.98** | **₹390** | **₹13** | **₹34** | **27.7%** |
| Churn-Risk | 19.4% | 0.45 | ₹361 | ₹17 | ₹25 | 8.0% |
| Discount-Driven | 15.7% | 2.95 | ₹329 | ₹28 | ₹9 | 18.4% |
| New | 12.2% | 1.05 | ₹376 | ₹19 | ₹26 | 22.0% |
| Heavy | 9.9% | 5.77 | ₹422 | ₹10 | ₹42 | 52.8% |
| Premium | 7.8% | 4.45 | ₹558 | ₹7 | ₹69 | 43.3% |

**Target: Occasional users.** They're the largest segment, already engaged, and profitable per order. Discount-Driven users order more often but earn ₹9 per order.

### 3.4 Why not discounts? (Q5) And the delivery guardrail (Q6)
- 86.1% of low-discount-dependency users are active vs 32.3% at 80%+ dependency (correlation; an input assumption in the synthetic data).
- Late orders (10.2% of orders) have a 19.0% 30-day repeat rate vs 35.0% for on-time orders. So ETA reliability gets 15% ranking weight, and late-delivery rate is a guardrail.

---

## 4. Solution: Too Maaa Zooo

> "You don't need to know what you want. We do."

### 4.1 Flow
1. User opens TMZ from the home screen and picks a mood (11 options).
2. Optionally sets budget, cuisine, ETA, diet, distance and discovery mode.
3. A rule-based scoring model ranks restaurants and applies diversity rules.
4. The top 5 are shown, each with a "why this?" explanation.
5. Order, rate, and feedback updates the user's preferences.

### 4.2 Ranking (v1: rule-based on purpose)
Weighted score over 7 signals: personal preference 30%, quality 20%, ETA reliability 15%, price fit 15%, distance 10%, availability 10%, novelty 0–20% (exploration modes).

Why rule-based first: it's explainable, ships without training data, and gives the team a baseline. Learned ranking comes in a later phase, once TMZ has logged feedback to learn from.

### 4.3 Guardrails built into ranking
- The top 5 can't all share one cuisine or price segment.
- 10–15% of slots go to new or under-exposed restaurants.
- Exposure caps per restaurant; restaurant concentration (HHI) is monitored.

### 4.4 Edge cases
New user (no history), new restaurant (no orders), no preference, and "surprise me". See `docs/product-requirements.md`.

---

## 5. Metrics & Experiment

- **North star:** successful food orders per monthly transacting customer.
- **Primary metric (test):** incremental successful orders per eligible user per month.
- **Guardrails:** contribution per order, cancellation rate, refund rate, late-delivery rate, restaurant HHI.
- **Design:** user-level 50/50, **stratified by segment**, 4–6 weeks.
- **Metric tree, 13-event tracking spec and guardrail thresholds:** see [`metrics.md`](metrics.md).

### Simulated readout (Q8, synthetic)
| | Users | Orders/user (4 wks) |
|---|---|---|
| Treatment | 2,514 | 2.488 |
| Control | 2,486 | 2.327 |

- Raw lift **+6.9%** (p = 0.015), but the **segment-adjusted lift is +4.0%**. Part of the raw lift came from the treatment arm randomly getting a different mix of heavy and light users.
- The lift is concentrated in Occasional (+10.6%) and New (+7.2%) users, the segments TMZ targets.
- Detecting a 4% lift with 80% power needs **~9,452 users per arm**.

**Takeaway for the real test:** stratify randomisation, pre-register the primary metric, and report the adjusted estimate.

### Decision rules (agreed before the test)
- **Launch:** significant lift in orders/user, positive incremental contribution, cannibalisation < 40%, guardrails stable.
- **Iterate:** engagement up but orders flat, or orders up but contribution down.
- **Kill:** orders down vs control, or a guardrail breaks.

---

## 6. Unit Economics & Business Impact

### 6.1 Per order (Q7, synthetic)
Average order ₹409. Revenue ₹124.7 (commission ₹81.9 + delivery fee ₹32.9 + platform fee ₹10). Variable cost ₹89.2 (delivery ₹61.8 + discount ₹15.0 + payment ₹7.4 + refunds ₹4.0 + support ₹1.0). **Contribution ₹35.6 (8.7% of order value).** Occasional users: ₹34 per order.

### 6.2 Scenarios
Inputs: Occasional users at 1.98 orders/month, ₹34 contribution per order.

| Scenario | Eligible users | Freq. lift | Cannibalisation | Net orders/month | Annual contribution |
|---|---|---|---|---|---|
| Conservative | 3M | +0.1 | 35% | 195K | ~₹8 Cr |
| **Base** | **5M** | **+0.2** | **25%** | **750K** | **~₹31 Cr** |
| Upside | 8M | +0.3 | 15% | 2.04M | ~₹83 Cr |

### 6.3 Sensitivity
Moving one input at a time: frequency lift (+0.1 → +0.3) and reach (3M → 8M users) each swing the result by ₹30.6 Cr.
Contribution per order (₹25 → ₹42) swings it ₹15.3 Cr, and cannibalisation (40% → 10%) ₹12.2 Cr.
With an assumed ₹3 Cr/year to build and run TMZ, it **breaks even at +0.02 orders/user/month**, a tenth of the target.
The downside is small; the experiment's job is to size the upside.

---

## 7. Roadmap

| Phase | Duration | Focus | Gate to next phase |
|---|---|---|---|
| P0: Instrumentation | 2–3 weeks | Event logging, intent tagging, funnel tracking | Baseline metrics live |
| P1: Rule-based MVP | 4–6 weeks | Intent cards, filters, rule-based ranking | A/B test launched |
| P2: Personalised ranking | 6–8 weeks | Order history, "why this?" | +5% order frequency vs control |
| P3: Context-aware | 6–8 weeks | Time, weather, occasion | Session-to-order +8% |
| P4: Real-time | 8–10 weeks | Live availability, dynamic ETA | Late-delivery rate down |
| P5: Predictive | 10–12 weeks | Pre-session craving prediction | Notification-to-order > 3% |

---

## 8. Risks

| Risk | Mitigation |
|---|---|
| Low adoption of the new entry point | Test placement and prominence; measure reach, not just CTR |
| Cannibalisation > 50% | Measure total orders per user, not TMZ-attributed orders |
| Filter bubble / popularity bias | Diversity rules, exploration slots, HHI guardrail |
| Novelty effect fades | Track retention for 8+ weeks after exposure |
| Recommending unreliable restaurants | ETA reliability weight + late-delivery guardrail |

---

## 9. What I'd ask for on day one at Zomato

1. Session-level intent signals (search terms, filters used, time to first action). Is the intent gap real?
2. Conversion by session intent and by user segment. Re-run Q2–Q4 on real data.
3. Existing recommendation exposure and CTR. What's the baseline to beat?
4. Customer-level contribution margin. Validate the segment economics.
5. Past discovery experiments. What has already been tried?

---

## 10. Takeaways

1. The problem isn't restaurant supply. It's decision support for users without a clear intent.
2. For a mature marketplace, frequency growth among existing users beats acquisition.
3. Separate findings from hypotheses. Choice overload is intuitive but unproven, so test it.
4. Read experiments carefully. Raw lifts can be inflated by random imbalance; stratify and adjust.
5. Cannibalisation decides the business case. Measure total orders, not feature-attributed orders.
