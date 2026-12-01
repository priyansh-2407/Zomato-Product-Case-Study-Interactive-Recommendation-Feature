"""
Too Maaa Zooo — Recommendation Engine (Python Reference Implementation)
======================================================================
Multi-signal restaurant recommendation scoring system.

⚠ SYNTHETIC DATA DISCLAIMER:
This engine operates on synthetic data for portfolio demonstration.
It does NOT represent Zomato's actual recommendation system.

Usage:
    from recommendation_engine import RecommendationEngine
    engine = RecommendationEngine(restaurants_df, user_profile)
    results = engine.recommend(mood='comfort', budget='b500', cuisine='North Indian')
"""

import math
from typing import Dict, List, Optional

import pandas as pd


# ------------------------------------------------------------------
# Configuration: kept identical to web/data.js (tests/test_recommender_parity.py checks this)
# ------------------------------------------------------------------
MOOD_CUISINE_MAP = {
    'comfort': {'North Indian': 0.9, 'Biryani': 0.85, 'Chinese': 0.7, 'Pizza': 0.6, 'South Indian': 0.7, 'Street Food': 0.65},
    'healthy': {'Healthy Bowls': 0.95, 'Cafe': 0.6, 'Japanese': 0.7, 'Continental': 0.65, 'South Indian': 0.5, 'Thai': 0.6},
    'spicy': {'North Indian': 0.8, 'Chinese': 0.75, 'Korean': 0.85, 'Thai': 0.8, 'Mexican': 0.75, 'Biryani': 0.7, 'Street Food': 0.7},
    'quick': {'Burgers': 0.9, 'Wraps & Rolls': 0.85, 'Pizza': 0.7, 'Street Food': 0.8, 'Chinese': 0.65, 'Cafe': 0.6},
    'light': {'Cafe': 0.85, 'Healthy Bowls': 0.8, 'Bakery': 0.7, 'Desserts': 0.6, 'Japanese': 0.65, 'South Indian': 0.55},
    'latenight': {'Pizza': 0.85, 'Burgers': 0.8, 'Chinese': 0.75, 'Biryani': 0.7, 'Street Food': 0.65, 'Wraps & Rolls': 0.6},
    'sharing': {'Pizza': 0.9, 'Chinese': 0.8, 'North Indian': 0.85, 'Biryani': 0.8, 'Mexican': 0.7, 'Italian': 0.65},
    'treat': {'Italian': 0.85, 'Japanese': 0.8, 'Continental': 0.75, 'Korean': 0.7, 'Bakery': 0.65, 'Desserts': 0.8, 'Premium': 0.9},
    'new': {'Japanese': 0.8, 'Korean': 0.85, 'Thai': 0.8, 'Mexican': 0.75, 'Continental': 0.7},
    'usuals': {},
    'trending': {},
}

BUDGET_OPTIONS = {
    'b200': {'max': 200},
    'b300': {'min': 200, 'max': 300},
    'b500': {'min': 300, 'max': 500},
    'b800': {'min': 500, 'max': 800},
    'b999': {'min': 800},
}
ETA_OPTIONS = {'e20': 20, 'e30': 30, 'e45': 45}
DISTANCE_OPTIONS = {'d2': 2, 'd5': 5, 'd8': 8}

DEFAULT_WEIGHTS = {
    'preference': 30, 'quality': 20, 'eta_reliability': 15, 'price_fit': 15,
    'distance': 10, 'availability': 10, 'novelty': 0,
}

# Discovery modes: the site uses labels, the Python API also accepts short names
DISCOVERY_ALIASES = {'usuals': 'My usuals', 'new': 'Something new', 'surprise': 'Surprise me'}


def _js_round1(x: float) -> float:
    """Round to 1 decimal the way JavaScript's Math.round(x * 10) / 10 does (half up)."""
    return math.floor(x * 10 + 0.5) / 10


def _clamp(x: float) -> float:
    return min(100.0, max(0.0, x))


class UserProfile:
    """A user's preferences and history (same fields as USER_PROFILES in web/data.js)."""

    def __init__(self, user_id: str = 'anonymous', preferred_cuisines: List[str] = None,
                 avg_order_value: float = 390, order_history: List[str] = None,
                 top_rated: Dict[str, int] = None, **_ignored):
        self.user_id = user_id
        self.preferred_cuisines = preferred_cuisines or []
        self.avg_order_value = avg_order_value
        self.order_history = order_history or []
        self.top_rated = top_rated or {}

    @classmethod
    def from_dict(cls, d: dict) -> 'UserProfile':
        return cls(user_id=d.get('id', 'anonymous'), **{k: v for k, v in d.items() if k != 'id'})


def _normalise_restaurant(r: dict) -> dict:
    """Accept both the site's restaurant format and data/restaurants.csv rows."""
    r = dict(r)
    r.setdefault('id', r.get('restaurant_id'))
    r.setdefault('name', r.get('restaurant_name'))
    if 'available' not in r:
        r['available'] = float(r.get('availability', 1)) > 0.5
    if 'eta_total' not in r:
        r['eta_total'] = r.get('avg_prep_time', 0) + r.get('avg_delivery_time', 0)
    for key in ('is_new', 'is_trending'):
        r.setdefault(key, False)
    for key in ('veg', 'non_veg', 'vegan'):
        r.setdefault(key, True)
    return r


class RecommendationEngine:
    """Multi-signal, rule-based restaurant ranking. A line-for-line port of the prototype in web/app.js."""

    DEFAULT_WEIGHTS = DEFAULT_WEIGHTS

    def __init__(self, restaurants, user: Optional[UserProfile] = None):
        rows = restaurants.to_dict('records') if isinstance(restaurants, pd.DataFrame) else list(restaurants)
        self.restaurants = [_normalise_restaurant(r) for r in rows]
        self.user = user
        self.weights = dict(DEFAULT_WEIGHTS)

    def set_weights(self, **kwargs):
        for key, value in kwargs.items():
            if key in self.weights:
                self.weights[key] = value

    # ---------------------------------------------------------- scoring
    def score(self, r: dict, context: dict, weights: dict) -> dict:
        u = self.user
        s = {}

        pref = 50.0
        if u is not None and u.preferred_cuisines:
            if r['cuisine'] in u.preferred_cuisines:
                pref += 30
            if r['id'] in u.order_history:
                pref += 15
            if u.top_rated.get(r['id']):
                pref += u.top_rated[r['id']] * 3
        mood = context.get('mood')
        if mood in MOOD_CUISINE_MAP:
            pref += MOOD_CUISINE_MAP[mood].get(r['cuisine'], 0) * 25
        s['preference'] = _clamp(pref)

        s['quality'] = _clamp(r['rating'] / 5 * 100)
        s['eta_reliability'] = _clamp(r['eta_reliability'] * 100)

        price = 70.0
        opt = BUDGET_OPTIONS.get(context.get('budget'))
        if opt:
            aov = r['avg_order_value']
            lo, hi = opt.get('min'), opt.get('max')
            if hi and aov <= hi:
                price = 95
            elif lo and hi and lo <= aov <= hi:
                price = 90
            elif lo and not hi and aov >= lo:
                price = 85
            else:
                target = hi or lo or 500
                price = max(20, 90 - abs(aov - target) / 5)
        if u is not None and u.avg_order_value:
            price = max(price - abs(r['avg_order_value'] - u.avg_order_value) / 10, 20)
        s['price_fit'] = _clamp(price)

        dist = 100 - r['distance'] * 10
        max_d = DISTANCE_OPTIONS.get(context.get('distance'))
        if max_d is not None:
            dist = 95 - r['distance'] * 5 if r['distance'] <= max_d else max(10, 50 - (r['distance'] - max_d) * 15)
        s['distance'] = _clamp(dist)

        s['availability'] = 95 if r['available'] else 10

        nov = 50.0
        if u is not None and u.order_history is not None:
            nov = 20 if r['id'] in u.order_history else 85
        if r['is_new']:
            nov += 15
        if r['is_trending']:
            nov += 10
        s['novelty'] = _clamp(nov)

        total = sum(weights.values())
        final = sum(s[k] * weights[k] for k in s) / total if total > 0 else 0
        return {'scores': s, 'final_score': _js_round1(final)}

    # ---------------------------------------------------------- pipeline
    def _filter_candidates(self, context: dict) -> List[dict]:
        c = list(self.restaurants)

        def keep(filtered):  # a filter only applies if it leaves at least 3 restaurants
            return filtered if len(filtered) >= 3 else c

        if context.get('cuisine') and context['cuisine'] != 'Any':
            c = keep([r for r in c if r['cuisine'] == context['cuisine']])
        if context.get('eta') in ETA_OPTIONS:
            c = keep([r for r in c if r['eta_total'] <= ETA_OPTIONS[context['eta']]])
        diet = context.get('diet')
        if diet and diet != 'No preference':
            field = {'Vegetarian': 'veg', 'Non-vegetarian': 'non_veg', 'Vegan': 'vegan'}.get(diet)
            if field:
                c = keep([r for r in c if r[field]])
        if context.get('distance') in DISTANCE_OPTIONS:
            c = keep([r for r in c if r['distance'] <= DISTANCE_OPTIONS[context['distance']]])
        return [r for r in c if r['available']]

    def _adjust_weights(self, context: dict) -> dict:
        w = dict(self.weights)
        mode = DISCOVERY_ALIASES.get(context.get('discovery'), context.get('discovery'))
        if mode == 'Something new':
            w['novelty'] = max(w['novelty'], 20)
            w['preference'] = max(w['preference'] - 10, 5)
        elif mode == 'My usuals':
            w['preference'] += 15
            w['novelty'] = 0
        elif mode == 'Surprise me':
            w['novelty'] = 30
            w['preference'] = 10
        return w

    @staticmethod
    def _apply_diversity(ranked: List[dict], top_n: int = 10) -> List[dict]:
        if len(ranked) <= 5:
            return ranked
        result = [ranked[0]]
        counts = {ranked[0]['cuisine']: 1}
        for r in ranked[1:]:
            if len(result) >= min(top_n, len(ranked)):
                break
            n = counts.get(r['cuisine'], 0)
            if (len(result) < 5 and n >= 2) or n >= 3:  # max 2 per cuisine in top 5, 3 in top 10
                continue
            counts[r['cuisine']] = n + 1
            result.append(r)
        for r in ranked:  # top up if the constraints were too strict
            if len(result) >= top_n:
                break
            if r not in result:
                result.append(r)
        return result

    def recommend(self, mood=None, budget=None, cuisine=None, eta=None, diet=None,
                  distance=None, discovery=None, top_n: int = 10, as_dataframe: bool = True):
        context = {'mood': mood, 'budget': budget, 'cuisine': cuisine, 'eta': eta,
                   'diet': diet, 'distance': distance, 'discovery': discovery}
        candidates = self._filter_candidates(context)
        weights = self._adjust_weights(context)
        scored = [{**r, **self.score(r, context, weights)} for r in candidates]
        scored.sort(key=lambda r: -r['final_score'])  # stable, like Array.prototype.sort
        ranked = self._apply_diversity(scored)[:top_n]
        return pd.DataFrame(ranked) if as_dataframe else ranked

    def explain(self, restaurant, context: dict) -> List[str]:
        """Generate human-readable explanation for a recommendation."""
        reasons = []
        if self.user is None:
            return ["Popular in your area with good ratings and reliability."]
        
        if restaurant['cuisine'] in self.user.preferred_cuisines:
            reasons.append(f"You frequently order {restaurant['cuisine']} food.")
        
        if abs(restaurant['avg_order_value'] - self.user.avg_order_value) < 100:
            reasons.append(
                f"Your typical order is ₹{self.user.avg_order_value}. "
                f"This fits at ₹{restaurant['avg_order_value']}."
            )
        
        if restaurant['eta_reliability'] >= 0.85:
            reasons.append(
                f"Delivers on time {int(restaurant['eta_reliability'] * 100)}% of the time."
            )
        
        if restaurant['rating'] >= 4.2:
            reasons.append(
                f"Highly rated at {restaurant['rating']}★ from {restaurant['review_count']} reviews."
            )
        
        if restaurant['distance'] <= 3:
            reasons.append(f"Very close at {restaurant['distance']} km.")
        
        if not reasons:
            reasons.append("Popular in your area with good ratings and reliability.")
        
        return reasons


# ============================================================
# DEMO USAGE
# ============================================================
if __name__ == '__main__':
    print("=" * 60)
    print("TOO MAAA ZOOO — Recommendation Engine Demo")
    print("=" * 60)
    print()
    print("⚠ This operates on synthetic data for portfolio demonstration.")
    print()
    
    # Load restaurant data
    import os
    data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'restaurants.csv')
    
    if os.path.exists(data_path):
        restaurants = pd.read_csv(data_path)
    else:
        print("Restaurant data not found. Run data_generation.py first.")
        print(f"Expected path: {data_path}")
        exit(1)
    
    # Create a sample user profile
    user = UserProfile(
        user_id='demo_user',
        preferred_cuisines=['North Indian', 'Chinese', 'Biryani'],
        avg_order_value=390,
        order_history=['R0001', 'R0003', 'R0010'],
        top_rated={'R0001': 5, 'R0003': 4},
    )
    
    # Initialize engine
    engine = RecommendationEngine(restaurants, user)
    
    # Run recommendation
    results = engine.recommend(
        mood='comfort',
        budget='b500',
        cuisine='North Indian',
        eta='e30',
        top_n=5
    )
    
    print("Top 5 Recommendations:")
    print("-" * 60)
    for rank, (_, r) in enumerate(results.iterrows(), start=1):
        print(f"  #{rank} {r['restaurant_name']}")
        print(f"     Cuisine: {r['cuisine']} | Rating: {r['rating']} | "
              f"₹{r['avg_order_value']} | {r['distance']}km")
        print(f"     Score: {r['final_score']}")
        
        # Explain
        reasons = engine.explain(r, {'mood': 'comfort', 'budget': 'b500'})
        for reason in reasons:
            print(f"     → {reason}")
        print()
