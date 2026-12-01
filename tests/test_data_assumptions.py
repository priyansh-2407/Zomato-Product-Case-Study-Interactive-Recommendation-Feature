"""The synthetic data must actually show the assumptions documented in src/data_generation.py."""
import os

import pandas as pd
import pytest

from conftest import ROOT

DATA = os.path.join(ROOT, 'data')


@pytest.fixture(scope='module')
def d():
    return {t: pd.read_csv(os.path.join(DATA, f'{t}.csv')) for t in ('users', 'orders', 'sessions', 'experiments', 'restaurants')}


def test_sizes(d):
    assert len(d['users']) == 5000
    assert len(d['sessions']) == 100_000
    assert len(d['restaurants']) == 500
    assert len(d['experiments']) == 5000
    assert 40_000 < len(d['orders']) < 55_000


def test_a1_segment_frequency_order(d):
    ok = d['orders'][d['orders'].successful_order == 1].merge(d['users'][['user_id', 'customer_segment']], on='user_id')
    per_month = ok.groupby('customer_segment').size() / d['users'].customer_segment.value_counts() / 4
    assert per_month['Heavy'] > per_month['Premium'] > per_month['Discount-Driven'] > per_month['Occasional'] \
        > per_month['New'] > per_month['Churn-Risk']
    assert 1.5 < per_month['Occasional'] < 2.5


def test_a2_premium_spends_most_discount_driven_least(d):
    ok = d['orders'][d['orders'].successful_order == 1].merge(d['users'][['user_id', 'customer_segment']], on='user_id')
    aov = ok.groupby('customer_segment').order_value.mean()
    assert aov.idxmax() == 'Premium' and aov.idxmin() == 'Discount-Driven'


def test_a4_retention_falls_with_discount_dependency(d):
    u = d['users']
    buckets = pd.cut(u.discount_dependency, [-1, .2, .4, .6, .8, 2])
    active = u.assign(a=u.retention_status == 'Active').groupby(buckets, observed=True).a.mean().tolist()
    assert all(x >= y for x, y in zip(active, active[1:])), active


def test_a6_intent_gap(d):
    conv = d['sessions'].groupby('intent').order_completed.mean()
    assert conv.idxmin() == 'vague_craving' and conv.idxmax() == 'reorder'
    assert 0.15 < d['sessions'].order_completed.mean() < 0.22  # realistic session conversion


def test_delivery_and_ratings_realistic(d):
    o = d['orders']
    assert 0.05 < o.late_delivery.mean() < 0.15
    assert 3.5 < o.rating.mean() < 4.2
    late = o.groupby('late_delivery').repeat_within_30_days.mean()
    assert late[1] < late[0]


def test_orders_inside_window_and_after_signup(d):
    o = d['orders']
    assert o.order_date.min() >= '2025-09-01' and o.order_date.max() <= '2025-12-31'
    new = o.merge(d['users'][['user_id', 'signup_date', 'customer_segment']], on='user_id')
    new = new[new.customer_segment == 'New']
    assert (new.order_date >= new.signup_date).all()


def test_no_unused_misleading_columns(d):
    assert 'recommendation_exposed' not in d['sessions'].columns
    assert 'restaurants_shown' not in d['sessions'].columns
