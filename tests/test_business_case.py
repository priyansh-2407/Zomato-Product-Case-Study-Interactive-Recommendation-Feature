"""Business-case maths: the Python model, the website and the docs must agree."""
import os

import pytest

import unit_economics as ue
from conftest import ROOT


def test_scenarios_match_website(js):
    py = ue.UnitEconomicsModel().scenario_comparison()
    for name, site in js['scenarios'].items():
        assert py[name].net_incremental_orders == site['net_incremental_orders']
        assert py[name].annual_contribution == pytest.approx(site['annual_contribution'])


def test_base_case_value():
    s = ue.sensitivity_analysis()
    assert s['base_value'] == pytest.approx(5_000_000 * 0.2 * 0.75 * 34 * 12)


def test_sensitivity_matches_website(js):
    py = ue.sensitivity_analysis(js['summary']['occasional_contribution'])
    site = js['sensitivity']
    assert py['base_value'] == pytest.approx(site['baseValue'])
    assert py['break_even_lift'] == pytest.approx(site['breakEvenLift'])
    assert [r['key'] for r in py['rows']] == [r['key'] for r in site['rows']]
    for a, b in zip(py['rows'], site['rows']):
        assert a['low_value'] == pytest.approx(b['lowValue'])
        assert a['high_value'] == pytest.approx(b['highValue'])
    cfg = js['config']['sensitivity']
    assert cfg['base'] == ue.SENSITIVITY_BASE and cfg['annual_cost'] == ue.ANNUAL_COST
    assert [(r['key'], r['low'], r['high']) for r in cfg['ranges']] == [(k, lo, hi) for k, _, lo, hi in ue.SENSITIVITY_RANGES]


def test_break_even_is_well_below_target():
    assert ue.sensitivity_analysis()['break_even_lift'] < 0.2 / 5


@pytest.mark.parametrize('doc', ['README.md', 'docs/case-study.md'])
def test_docs_quote_the_computed_numbers(doc, js):
    text = open(os.path.join(ROOT, doc), encoding='utf-8').read()
    base_cr = round(js['scenarios']['base']['annual_contribution'] / 1e7)
    assert f'₹{base_cr} Cr' in text
    assert f"+{js['summary']['experiment_adjusted_lift']:.1f}%" in text
