# A/B Experiment Design — Too Maaa Zooo

> Complete experiment design document for validating the Too Maaa Zooo hypothesis.

---

## 1. Hypothesis

**Product Hypothesis:** Adding an intent-based food discovery experience (Too Maaa Zooo) to Zomato's home screen will increase the number of successful food orders per eligible user per month, without negatively impacting contribution per order or delivery quality.

**Null Hypothesis (H₀):** TMZ has no effect on order frequency — treatment group orders at the same rate as control.

**Alternative Hypothesis (H₁):** TMZ increases order frequency — treatment group orders at a higher rate than control.

---

## 2. Experiment Setup

### 2.1 Groups

| Group | Experience | Allocation |
|-------|-----------|-----------|
| **Control** | Current Zomato discovery experience | 50% |
| **Treatment** | Current discovery + Too Maaa Zooo entry point on home screen | 50% |

### 2.2 Key Design Decisions

| Parameter | Decision | Rationale |
|-----------|----------|-----------|
| Randomization Unit | **User-level** | Must be user-level (not session) to capture frequency effects over time |
| Allocation | **50/50 split** | Maximizes statistical power for given sample size |
| Minimum Sample | **50,000 users per arm** | Required for 3-5% MDE at 80% power, 95% confidence |
| Duration | **4-6 weeks** | Captures full ordering cycles; avoids seasonality bias in short runs |
| Eligibility | Users with ≥1 order in last 90 days | Focus on active users with ordering behavior |
| Exclusions | New users (<7 days), users in other active experiments | Prevents contamination |

### 2.3 Randomization Details
- Hash-based assignment: `hash(user_id + experiment_id) % 2`
- Verified balance across: city, segment, age band, platform (iOS/Android), order history
- No re-randomization during experiment

---

## 3. Metrics

### 3.1 Primary Metric
**Incremental successful orders per eligible user per month**

Why this metric:
- Directly measures the business objective (frequency growth)
- "Successful" excludes cancelled orders
- Per-user normalization accounts for different treatment group sizes
- Monthly timeframe captures full ordering cycles

### 3.2 Secondary Metrics

| Metric | Purpose |
|--------|---------|
| Recommendation CTR | TMZ engagement quality |
| Restaurant view rate | Discovery → intent conversion |
| Menu view rate | Intent → selection conversion |
| Cart conversion rate | Selection → commitment |
| Checkout conversion rate | Commitment → payment |
| Order frequency (30d) | Core frequency metric |
| 30-day retention | Long-term engagement health |

### 3.3 Business Metrics

| Metric | Purpose |
|--------|---------|
| Contribution per user per month | Ensure profitable growth |
| Contribution per order | Per-transaction economics |
| Discount per order | Ensure not buying orders with discounts |

### 3.4 Guardrail Metrics

Canonical thresholds live in [`metrics.md`](metrics.md#3-guardrail-thresholds). Any breach blocks launch until explained.

| Guardrail | Breach threshold (treatment vs control) | Action if breached |
|---|---|---|
| Contribution per order | Falls by more than ₹2 | Check whether picks skew to low-margin restaurants |
| Discount per order | Rises by more than ₹2 | Reduce weight on discounted restaurants |
| Cancellation rate | +0.5 pp | Investigate restaurant quality in picks |
| Late-delivery rate | +1 pp | Raise ETA-reliability weight |
| Restaurant concentration (HHI) | +10% | Tighten diversity constraints |
| Non-TMZ conversion | Falls by more than 2% relative | Cannibalisation review |
| p95 results latency | > 800 ms | Performance fix before scaling |

---

## 4. Statistical Design

### 4.1 Minimum Detectable Effect (MDE)

**Target MDE: 3-5% relative lift in orders per user**

Business justification (Occasional users, synthetic economics from SQL Q4):
```
3% lift × 1.98 orders/month × 5M eligible users ≈ 297K incremental orders/month
297K × ₹34 contribution                       ≈ ₹1.0 Cr/month ≈ ₹12 Cr/year
Engineering cost: ~₹2-3 Cr (one-time, assumption)
Payback: ~2-3 months → a 3% effect is worth detecting
```

### 4.2 Sample Size Calculation

The primary metric (orders per user) is a mean, not a proportion, so use the two-sample formula for means:
```
n per arm = 2 × (Z_α/2 + Z_β)² × σ² / δ²
```

With:
- α = 0.05 (Z = 1.96), power 80% (Z = 0.84)
- σ² = variance of orders per user over the test window
- δ = smallest lift worth detecting (absolute)

On the synthetic data (σ² from the simulated test, δ = the 4.0% segment-adjusted lift), this gives **~9,452 users per arm**
(computed in `analysis/run_analysis.py`). Real order data has heavier tails than the synthetic data, and we
also want reliable segment-level reads, so the plan is **~50,000 users per arm**. Re-estimate σ² from
Phase 0 instrumentation data before launch.

### 4.3 Duration Calculation

With 50K users per arm and ~20 sessions/user/month:
- Week 1-2: Ramp-up, initial engagement data
- Week 3-4: Sufficient data for primary metric significance
- Week 5-6: Confirm stability, check secondary metrics

**Minimum duration: 4 weeks | Recommended: 6 weeks**

### 4.4 Analysis Plan

1. **Primary analysis:** Two-sample t-test on orders/user/month (treatment vs control), with randomisation **stratified by segment** and a segment-adjusted estimate (or CUPED using pre-period orders)
2. **Confidence interval:** 95% CI on the difference
3. **Segmented analysis:** Break out by user segment, city, age band
4. **Heterogeneous treatment effects:** Check if TMZ works better for some segments
5. **Sensitivity analysis:** Vary MDE, check at different confidence levels

---

## 4.5 Simulated Readout (synthetic, SQL Q8)

| Group | Users | Orders/user (4 weeks) |
|---|---|---|
| Treatment | 2,514 | 2.488 |
| Control | 2,486 | 2.327 |

- Raw lift **+6.9%** (95% CI +0.031 to +0.291 orders/user, p = 0.015).
- **Segment-adjusted lift +4.0%.** Part of the raw lift came from the treatment arm randomly getting a different
  mix of heavy and light users. This is why the real test stratifies by segment.
- Lift by segment: Occasional +10.6%, New +7.2%, Heavy +1.8%, Discount-Driven +0.7%, Churn-Risk 0%, Premium −0.9%.
  With ~400-900 users per segment per arm, these are noisy. Use them for direction only.

---

## 5. Decision Framework

### 5.1 Go / No-Go Criteria

| Outcome | Action |
|---------|--------|
| Primary metric significant positive, guardrails pass | **Ship TMZ** to all eligible users |
| Primary metric positive but not significant | Extend experiment 2 more weeks; if still not significant, iterate |
| Primary metric positive but guardrail(s) breached | Investigate root cause, fix, re-run |
| Primary metric null | Analyze secondary metrics for learning; iterate on product |
| Primary metric significantly negative | **Kill TMZ**; write postmortem |

### 5.2 Cannibalization Check

Even if orders increase in treatment:
```
True incremental = Total orders(treatment) - Total orders(control)
TMZ-attributed orders = Orders directly from TMZ flow
Cannibalization = TMZ-attributed - True incremental
Cannibalization rate = Cannibalization / TMZ-attributed
```

If cannibalization > 50%, the feature is mostly redirecting existing orders, not creating new ones.

---

## 6. Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Novelty effect inflates early results | Run for full 6 weeks; check trend over time |
| Network effects between users | User-level randomization; check for spillover |
| Seasonal confounds | Run across stable period; compare same-period YoY |
| Multiple testing inflation | Pre-register primary metric; adjust secondary for FDR |
| Segment interaction effects | Pre-register key segments for subgroup analysis |

---

## 7. Post-Experiment

### 7.1 If Successful
1. Gradual rollout: 10% → 25% → 50% → 100%
2. Monitor guardrails during rollout
3. Begin Phase 2 (personalized ranking) development
4. Set up long-term tracking dashboard

### 7.2 If Unsuccessful
1. Deep-dive into engagement funnel (where did users drop?)
2. Qualitative research: 10-15 user interviews
3. Identify specific failure mode
4. Iterate product and re-test

---

*This experiment design is part of a portfolio case study. No actual Zomato experiment was conducted.*
