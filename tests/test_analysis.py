"""The committed SQL results and the website data must match a fresh run of the SQL."""
import csv
import io
import os
import re
import json

import run_analysis
from conftest import ROOT


def test_site_data_is_up_to_date():
    js, _, _ = run_analysis.build(write=False)
    with open(os.path.join(ROOT, 'web', 'sql-data.js'), encoding='utf-8') as f:
        assert f.read() == js, 'web/sql-data.js is stale: run python analysis/run_analysis.py'


def test_committed_query_results_are_up_to_date():
    run_analysis.WRITE_RESULTS = False
    con = run_analysis.load_database()
    for fname in sorted(os.listdir(run_analysis.QUERIES)):
        name = fname[:-4]
        _, rows = run_analysis.run(con, name)
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator='\r\n')
        w.writeheader()
        w.writerows(rows)
        with open(os.path.join(run_analysis.RESULTS, f'{name}.csv'), newline='', encoding='utf-8') as f:
            assert f.read() == buf.getvalue(), f'{name}.csv is stale'


def test_site_shows_the_exact_sql_files():
    _, _, queries = run_analysis.build(write=False)
    shown = '\n\n'.join(q['sql'] for q in queries)
    for fname in os.listdir(run_analysis.QUERIES):
        with open(os.path.join(run_analysis.QUERIES, fname), encoding='utf-8') as f:
            assert f.read().strip() in shown, fname


def test_experiment_statistics_are_coherent():
    _, r, _ = run_analysis.build(write=False)
    e = r['q8_experiment']
    assert e['ci_low'] < e['diff'] < e['ci_high']
    assert 0 < e['p_value'] < 1
    assert e['significant'] == (e['p_value'] < 0.05) == (e['ci_low'] > 0)
    assert e['adjusted_lift_pct'] < e['rel_lift_pct']  # the documented imbalance lesson
    assert e['n_needed_per_arm'] > e['control']['users']  # the simulation was under-powered for 4%


def test_funnel_is_monotonic():
    _, r, _ = run_analysis.build(write=False)
    counts = [s['count'] for s in r['q1_funnel']['steps']]
    assert counts == sorted(counts, reverse=True)
