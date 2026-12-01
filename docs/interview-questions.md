# Interview Questions & Answers — Too Maaa Zooo

> 30+ likely interview questions with concise, strong answers.
> Prepared for PM campus recruitment at Zomato / Eternal.

---

## Strategic & Business Questions

### 1. Why Zomato?

Zomato/Eternal operates at the intersection of consumer behavior, logistics, and marketplace economics. Food delivery has achieved product-market fit but now faces the harder challenge of profitable growth — the shift from "acquiring users" to "increasing value per user." With 22.9M monthly transacting users and 300K+ restaurants, even small improvements create massive business impact. The rebranding to Eternal and multi-vertical expansion (Blinkit, District) makes this an exciting time to think about core food delivery optimization.

### 2. Why order frequency as the key lever?

Order frequency has the highest combination of business impact and product solvability:
- **Acquiring new users** costs ₹200-300 CAC — expensive with diminishing returns
- **Increasing AOV** often means raising prices — consumer backlash risk
- **Increasing frequency** grows GMV without proportional CAC spend
- For 22.9M MTU, even +0.1 orders/user/month = 2.29M incremental orders/month

### 3. Why not GMV instead of frequency?

GMV can grow through price inflation or AOV manipulation, neither of which creates genuine user value. Frequency better captures whether we're solving a real user need. I use contribution per user as a guardrail to ensure frequency growth is profitable, not discount-driven.

### 4. Why discovery friction over delivery reliability?

Both matter, but:
- Delivery reliability is primarily an **operations/logistics** problem, requiring heavy infrastructure investment
- Discovery friction is a **product** problem, directly solvable through UX and algorithm changes
- In the synthetic analysis, low-intent sessions are ~35% of traffic and convert at 11.8%; closing even part of the gap is a large opportunity (a ceiling of +11% orders, Q3). Real session data is needed to confirm the gap.
- Delivery reliability improvements have **diminishing returns** once you reach 90%+ on-time

### 5. Why target occasional users specifically?

They're the "movable middle": ~35% of users at ~2 orders/month (synthetic, Q4):
- **Heavy users** (5.8/month): little frequency headroom
- **Discount-driven**: poor unit economics (₹9 contribution/order)
- **Churn-risk**: need reactivation, not a discovery feature
- **Occasional users**: proven platform value, ₹390 AOV, ₹34 contribution/order, low discount use

### 6. Why now?

- Food delivery growth is moderating while Blinkit scales
- Investor focus shifting to profitability → frequency growth without discounts is strategically critical
- Zomato already offers personalisation features in Gold → TMZ extends intent-led discovery to every user
- Competition from ONDC forcing value differentiation beyond price

---

## Product Questions

### 7. Why "Too Maaa Zooo"? Why this name?

The name captures the universal moment of "I want to eat but I don't know what." It sounds like a natural expression of vague food intent — playful but memorable. The branding is conversational because the product translates an informal, fuzzy craving into a concrete recommendation. Playfulness ≠ childishness; the underlying system is sophisticated.

### 8. How does the product work?

1. User selects a mood/intent (11 options: Comfort Food, Healthy, Spicy, etc.)
2. Optionally fine-tunes with budget, cuisine, ETA, diet, distance
3. Recommendation engine generates personalized, ranked results
4. Each result explains WHY it was recommended
5. User feedback improves future recommendations

### 9. What would you build first?

**Phase 0: Instrumentation** (2-3 weeks) — Without proper event logging, we can't measure anything.
Then **Phase 1: Rule-based MVP** (4-6 weeks) — Simple intent cards + basic filtering. This validates the core hypothesis before investing in ML.

### 10. What would you remove if forced to cut scope?

Remove: "Surprise me" mode, algorithm explainability toggle, simplify to 3 budget tiers.
Keep: Mood → filters → personalized results (core loop), "Why this?" explanation (builds trust).

### 11. How would restaurants react?

Positively, if it drives orders. Key concern is fairness. Mitigation:
- Transparent ranking criteria
- Restaurant dashboard showing recommendation exposure
- Diversity constraints preventing systematic disadvantage
- New restaurant promotion slots (10-15% reserved)

---

## Algorithm Questions

### 12. How does the recommendation algorithm work?

Multi-stage pipeline:
1. **Candidate generation** — filter by cuisine affinity, location, availability
2. **Eligibility filtering** — open, deliverable, quality threshold
3. **Personalized scoring** — 7 dimensions (preference 30%, quality 20%, ETA reliability 15%, price fit 15%, distance 10%, availability 10%, novelty if applicable)
4. **Diversity constraints** — prevent cuisine/price/chain concentration
5. **Final ranking** — weighted combination → transparent score

### 13. Why these specific weights?

They reflect a hypothesis about what drives **successful orders** (not just clicks):
- **Preference (30%)**: Personal relevance is the strongest predictor of satisfaction
- **Quality (20%)**: Protects against poor experiences
- **ETA Reliability (15%)**: Delivery promise is a key trust signal
- These are starting weights — I would validate through A/B testing

### 14. How would you validate the weights?

- Multi-arm bandit testing with different weight configurations
- Measure **conversion-to-order**, not just CTR
- Build supervised model predicting successful orders from restaurant features
- Compare model's learned feature importance against hand-tuned weights

### 15. How do you solve the cold start problem?

**New users:** Location + time-of-day + popular restaurants + stated preferences during onboarding.
**New restaurants:** Quality signals (rating, prep time, cuisine) + exploration slots with guaranteed exposure.

### 16. How do you avoid popularity bias?

Three mechanisms:
1. **Exposure caps** — no restaurant gets >X% of total impressions
2. **Diversity constraints** — top 5 can't all be same cuisine/chain/price
3. **Exploration slots** — reserved positions for new/underrepresented restaurants
Plus HHI monitoring as a guardrail metric.

### 17. How do you handle conflicting preferences?

When "Healthy" mood + "Under ₹200" budget has limited overlap, the algorithm finds the best available match through weighted scoring. We show WHY results might differ: "We found the best healthy options in your budget range." Transparency prevents frustration.

---

## Data & Analytics Questions

### 18. What if recommendations increase clicks but not orders?

This means recommendations are "interesting but not actionable." I'd analyze the drop-off point (restaurant view → menu → cart → checkout). Possible causes: too novel, wrong price point, or menu doesn't match expectation. This is exactly why our primary metric is **orders**, not CTR.

### 19. What if orders increase but contribution falls?

We're buying orders with company money (discounts). Check discount-per-order in treatment vs control. May add a minimum contribution floor to recommendations. **Contribution per order is an explicit guardrail metric.**

### 20. How do you measure cannibalization?

Two approaches:
1. In A/B test: measure **total orders** per user (not just TMZ-attributed). Difference vs control = true incremental lift.
2. Analyze whether TMZ orders replace orders from existing discovery paths (direct search, reorder).

### 21. How do you calculate LTV?

`LTV = Contribution/order × Orders/month × Expected lifetime (months)`

Using contribution (not revenue) because it reflects actual economic value after variable costs. Discount future contributions to present value.

### 22. Why doesn't the business case use LTV/CAC?

TMZ targets *existing* users, so there is no acquisition cost to pay back. The right lens is incremental contribution:
extra orders × contribution per order, after removing cannibalised orders. LTV/CAC matters for acquisition features, not this one.

---

## Experimentation Questions

### 23. How would you design the A/B test?

- **Randomization:** User-level (not session, to capture frequency effects)
- **Split:** 50/50
- **Sample:** ~50K users per arm (synthetic variance says ~9.5K for a 4% lift; real data has heavier tails and we want segment reads)
- **Stratify** randomisation by segment and report the segment-adjusted lift
- **Primary metric:** Incremental successful orders/user/month (MDE: 3-5%)
- **Duration:** 4-6 weeks
- **Guardrails:** Cancellation, refund, late delivery, restaurant concentration

### 24. How would you choose MDE?

MDE = the smallest effect worth acting on. 3% lift × 1.98 orders/month × 5M users ≈ 297K incremental orders/month × ₹34 ≈ ₹1.0 Cr/month (~₹12 Cr/year). Against a ~₹2-3 Cr build cost that pays back in 2-3 months, so a 3-5% MDE is reasonable.

### 25. What if the experiment fails?

Understand WHY:
- **Low engagement** with TMZ → iterate on UI/UX
- **High engagement, no conversion** lift → improve algorithm
- **High cannibalization** → rethink value proposition

An experiment that generates clear learning is never a failure.

---

## Competitive & Strategic Questions

### 26. How does this compare with Swiggy?

Swiggy has discovery features but no explicit intent-based entry point. TMZ's differentiation: explicit intent capture (mood + constraints) generates stronger signals than passive browsing. If TMZ works, Swiggy would likely copy → speed of execution matters.

### 27. How could Zomato monetize TMZ?

1. **Premium placement** for restaurants (labeled as sponsored)
2. **Gold-exclusive** in Phase 1 → drive subscriptions
3. **Brand partnerships** (e.g., "Comfort Food" mood sponsored by a brand)
4. **Long-term:** Reduced discount dependency = monetization through frequency

### 28. What data would you need that you don't have?

Most critically:
- **Search query intent classification** — what % of sessions start with vague intent?
- **Recommendation exposure logs** — current baseline CTR
- **Customer-level contribution margin** — validate unit economics

### 29. What would you do in your first 30 days as PM?

- **Week 1-2:** Deep-dive into discovery funnel. Shadow support calls. Interview 10-15 users.
- **Week 2-3:** Build data dashboard on discovery-to-order conversion, segment by intent.
- **Week 3-4:** Write opportunity one-pager with sizing. Get alignment from eng & design.
- **Day 30:** Present scoped MVP proposal with clear success metrics.

### 30. What metrics would make you kill TMZ?

Kill signals:
1. TMZ engagement <5% of eligible sessions after 4 weeks
2. Negative impact on overall order frequency in treatment group
3. Significant increase in cancellation or refund rates
4. Restaurant concentration HHI increasing >20%

---

## Additional Questions

### 31. How do you prevent over-personalization?

Diversity constraints + exploration slots + monitoring cuisine variety per user. If a user only sees North Indian restaurants, we inject exploration. Long-term: measure "discovery breadth" as a product health metric.

### 32. What about restaurant partner dissatisfaction?

Transparent criteria, dashboard for restaurants to see their recommendation exposure, fair rotation policies, and dedicated new restaurant promotion slots. Treat restaurants as a key stakeholder, not just supply.

### 33. How would you think about TMZ on different platforms (web vs app)?

App-first because:
- Higher engagement signals (location, time, order history)
- Push notification integration for re-engagement
- Better touch interaction for mood selection
Web can be a simplified version for discovery, with full experience on app.

---

## Resume Bullets

Honest versions that match what the repository shows:

- **Product:** Built an end-to-end PM case study on Zomato food delivery: framed the problem with a 9-hypothesis tree, prioritised 7 problem areas with RICE, and wrote a PRD for an intent-first discovery feature with an interactive prototype.
- **Analytics:** Wrote 9 SQL queries (SQLite) on a synthetic dataset I generated (5K users, ~46K orders, 100K sessions) to map the funnel, segment users and size the opportunity at a +11% order ceiling from low-intent sessions.
- **Experimentation:** Designed a segment-stratified A/B test and built a simulated readout; showed a raw +6.9% lift fell to +4.0% after adjusting for segment mix, and sized the test accordingly.
- **Business:** Modelled unit economics (₹34 contribution/order for the target segment) and a cannibalisation-adjusted impact of ~₹31 Cr/year (base scenario, illustrative).
