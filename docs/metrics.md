# Metrics & Instrumentation Plan: Too Maaa Zooo

How success is defined, what must not break, and exactly what to log so every number can be measured.

---

## 1. Metric tree

```
★ North star: successful orders per monthly transacting customer
│
├── Sessions per user per month ............ habit; not TMZ's main lever
│
├── Session → order conversion ............. where TMZ acts
│   ├── Low-intent session conversion ...... TARGET   (today 11.8% in the synthetic data, Q3)
│   └── Clear-intent session conversion .... PROTECT  (TMZ must not get in the way)
│
└── Profit per order ....................... growth must stay profitable
    ├── Contribution per order ............. GUARDRAIL (₹34 for Occasional users, Q4)
    └── Discount per order ................. GUARDRAIL (must not rise)
```

**Why this shape:** TMZ is designed to move one driver, conversion of sessions that start without a clear intent.
If orders per user rise because of discounts, or because clear-intent users are slowed down, the feature has failed
even if the headline number is up.

### Metric roles

| Role | Metric | Definition | Decision use |
|---|---|---|---|
| **North star** | Orders per MTC | Successful orders ÷ monthly transacting customers | Company-level health |
| **Primary (A/B)** | Incremental orders per eligible user | Orders/user/month, treatment − control, all orders (not only TMZ-attributed) | Launch decision |
| **Driver** | Low-intent session conversion | Orders ÷ sessions whose first action is scroll/browse without search or reorder | Is TMZ working where intended? |
| **Protect** | Clear-intent session conversion | Same, for search/reorder-first sessions | TMZ must not slow these users down |
| **Counter-metric** | Time to order | Seconds from session start to order placed | Should fall; if TMZ adds steps it fails its purpose |
| **Guardrails** | Contribution per order, discount per order, cancellation rate, late-delivery rate, restaurant HHI, non-TMZ conversion, p95 latency | See section 3 | Block launch if breached |

### TMZ feature funnel (diagnostic, not success)
These explain *why* the primary metric moved. They are never the success criterion on their own.

1. **Reach**: % of eligible sessions that see the TMZ entry point
2. **Open rate**: TMZ opens ÷ impressions
3. **Completion**: % of opens that pick a mood and see results
4. **Pick CTR**: % of result views with a restaurant tapped
5. **Order rate**: % of TMZ sessions ending in an order

> A high pick CTR with no change in orders per user means TMZ is redirecting orders, not creating them (cannibalisation).

---

## 2. Phase 0 event-tracking spec

Logged before TMZ is built. The first two events let us check the core assumption, that low-intent sessions convert worse, on real data. If that gap doesn't exist, the case changes before any build cost is spent.

| # | Event | Fires when | Key properties | Feeds |
|---|---|---|---|---|
| 1 | `app_session_start` | App opened, or foregrounded after 30 min | `session_id, user_id, segment, city, hour_of_day, entry_point` | Sessions per user |
| 2 | `session_first_action` | First meaningful action in a session | `first_action` (search \| scroll \| reorder \| filter \| tmz_open), `seconds_to_first_action, search_category` | Intent classification (validates Q2) |
| 3 | `experiment_exposure` | User first reaches a screen where TMZ could appear | `experiment_id, arm, stratum` (segment), `assignment_ts` | A/B analysis |
| 4 | `tmz_entry_impression` | TMZ entry card rendered on screen | `position, card_variant, viewport_visible_ms` | Reach |
| 5 | `tmz_opened` | User taps the TMZ entry point | `source` (home_card \| search_empty_state \| nav), `ms_since_session_start` | Open rate |
| 6 | `tmz_mood_selected` | User submits mood + constraints | `mood, budget, eta, diet, distance, discovery_mode, n_constraints` | Completion, mood mix |
| 7 | `tmz_results_shown` | Ranked picks displayed | `result_ids[], scores[], ranking_version, filters_relaxed, latency_ms` | Result quality, latency |
| 8 | `tmz_why_viewed` | "Why this?" opened on a pick | `restaurant_id, rank` | Explainability engagement |
| 9 | `tmz_pick_clicked` | User taps a recommended restaurant | `restaurant_id, rank, score` | Pick CTR, rank quality |
| 10 | `tmz_feedback` | "Not for me" or thumbs up/down on a pick | `restaurant_id, rank, reason` | Labels for learned ranking (Phase 2) |
| 11 | `order_placed` | Order confirmed (existing event, new properties) | `order_id, attribution_source` (tmz \| search \| home_feed \| reorder), `tmz_session, value, discount` | Primary metric, attribution, cannibalisation |
| 12 | `order_delivered` | Order delivered or cancelled | `order_id, delivered_late, delivery_minutes, cancelled` | Late-delivery and cancellation guardrails |
| 13 | `order_rated` | User rates the order | `order_id, rating, tmz_session` | Quality of TMZ picks vs baseline |

### Data-quality rules
- Every event carries `event_id` (for de-duplication), `user_id`, `session_id`, a client timestamp and a server timestamp.
- **Triggered exposure:** log `experiment_exposure` when a user first *could* see TMZ, not at app install. Users who never reach the home screen would otherwise dilute the measured effect.
- **Attribution is last-touch within the session**, but the primary metric uses *all* orders, so attribution rules can't inflate the result.
- `ranking_version` on every result lets us compare rule-based vs learned ranking later without re-instrumenting.
- Before launch, check event volumes against existing order counts. Gaps over 2% block the experiment.

---

## 3. Guardrail thresholds

| Guardrail | Breach threshold (treatment vs control) | Why it matters |
|---|---|---|
| Contribution per order | Falls by more than ₹2 | Growth must stay profitable |
| Discount per order | Rises by more than ₹2 | TMZ must not quietly become a discount channel |
| Cancellation rate | +0.5 pp | Bad picks show up as cancellations |
| Late-delivery rate | +1 pp | Q6: late orders repeat much less (19.0% vs 35.0%) |
| Restaurant concentration (HHI) | +10% | Ranking must not funnel demand to a few restaurants |
| Non-TMZ conversion | Falls by more than 2% relative | Signals TMZ is taking orders from other paths |
| p95 latency of results | > 800 ms | A slow picker defeats the purpose |

---

## 4. Sensitivity of the business case

Base case: 5M eligible Occasional users × +0.2 orders/month × (1 − 25% cannibalisation) × ₹34 × 12 = **₹30.6 Cr/year**.
Each row moves one input while the others stay at base (`src/unit_economics.py → sensitivity_analysis()`; the same
calculation drives the chart on the site).

| Input | Low → High | Annual contribution (₹ Cr) | Swing |
|---|---|---|---|
| Frequency lift | +0.1 → +0.3 | 15.3 → 45.9 | 30.6 |
| Eligible users | 3M → 8M | 18.4 → 49.0 | 30.6 |
| Contribution per order | ₹25 → ₹42 | 22.5 → 37.8 | 15.3 |
| Cannibalisation | 40% → 10% | 24.5 → 36.7 | 12.2 |

**Reading it:** the lift and the reach drive the answer. The A/B test pins down the lift, and the rollout plan sets the reach.
**Break-even:** with an assumed ₹3 Cr/year to build and run TMZ, it pays for itself at **+0.02 orders/user/month**,
about 1% more orders and a tenth of the target. The downside is limited; the experiment is about sizing the upside.

---

*Part of an independent portfolio case study. Synthetic data; not affiliated with Zomato / Eternal.*
