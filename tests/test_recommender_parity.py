"""The Python reference engine must rank restaurants exactly like the prototype on the website."""
from conftest import parity_scenarios

import recommendation_engine as eng

WEIGHT_NAMES = {'preference': 'preference', 'quality': 'quality', 'etaReliability': 'eta_reliability',
                'priceFit': 'price_fit', 'distance': 'distance', 'availability': 'availability', 'novelty': 'novelty'}


def test_config_matches_website(js):
    c = js['config']
    assert c['mood_cuisine_map'] == eng.MOOD_CUISINE_MAP
    budgets = {b['id']: {k: b[k] for k in ('min', 'max') if k in b} for b in c['budget_options']}
    assert budgets == eng.BUDGET_OPTIONS
    assert {e['id']: e['max'] for e in c['eta_options']} == eng.ETA_OPTIONS
    assert {d['id']: d['max'] for d in c['distance_options']} == eng.DISTANCE_OPTIONS
    assert {WEIGHT_NAMES[k]: v for k, v in c['default_weights'].items()} == eng.DEFAULT_WEIGHTS


def test_scenario_profiles_exist(js):
    ids = {p['id'] for p in js['profiles']}
    assert {s['profile'] for s in parity_scenarios() if s.get('profile')} <= ids


def test_rankings_match_website(js):
    profiles = {p['id']: p for p in js['profiles']}
    scenarios = parity_scenarios()
    assert len(scenarios) == len(js['recommendations'])
    mismatches = []
    for sc, expected in zip(scenarios, js['recommendations']):
        user = eng.UserProfile.from_dict(profiles[sc['profile']]) if sc.get('profile') else None
        engine = eng.RecommendationEngine(js['restaurants'], user)
        args = {k: v for k, v in sc.items() if k != 'profile'}
        got = engine.recommend(**args, top_n=10, as_dataframe=False)
        got = [{'id': r['id'], 'score': r['final_score']} for r in got]
        if got != expected:
            mismatches.append((sc, expected[:3], got[:3]))
    assert not mismatches, f'{len(mismatches)} scenarios differ, first: {mismatches[0]}'


def test_scenarios_cover_every_mood_and_mode():
    sc = parity_scenarios()
    assert {s.get('mood') for s in sc} >= set(eng.MOOD_CUISINE_MAP)
    assert {s.get('discovery') for s in sc} >= {'My usuals', 'Something new', 'Surprise me'}
    assert {s.get('budget') for s in sc} >= set(eng.BUDGET_OPTIONS)


def test_diversity_rule_holds(js):
    """No more than 2 restaurants of one cuisine in any top 5, unless the user chose a cuisine."""
    by_id = {r['id']: r for r in js['restaurants']}
    for sc, recs in zip(parity_scenarios(), js['recommendations']):
        if sc.get('cuisine') not in (None, 'Any'):
            continue
        top5 = [by_id[r['id']]['cuisine'] for r in recs[:5]]
        if len(recs) > 5:
            assert max(top5.count(c) for c in set(top5)) <= 2, top5
