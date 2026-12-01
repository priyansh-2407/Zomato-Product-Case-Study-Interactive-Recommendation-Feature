"""
Run the SQL analysis end to end.

    python analysis/run_analysis.py

1. Loads the synthetic CSVs in data/ into an in-memory SQLite database.
2. Executes every query in analysis/queries/ exactly as written.
3. Saves each result to analysis/results/<query>.csv.
4. Writes web/sql-data.js, which the website reads. The SQL text shown on the
   site is read from the same .sql files, and every number in the "Finding"
   text is filled in from the query results, so the site cannot drift from
   the analysis.

Standard library only (sqlite3, csv, math): no database server needed.
"""

import csv
import json
import math
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
QUERIES = os.path.join(ROOT, 'analysis', 'queries')
RESULTS = os.path.join(ROOT, 'analysis', 'results')
SITE_JS = os.path.join(ROOT, 'web', 'sql-data.js')

TABLES = ['users', 'restaurants', 'orders', 'sessions', 'experiments']


# ---------------------------------------------------------------- loading
def _convert(value):
    if value == '':
        return None
    for cast in (int, float):
        try:
            return cast(value)
        except ValueError:
            pass
    return value


def load_database():
    con = sqlite3.connect(':memory:')
    con.row_factory = sqlite3.Row
    for table in TABLES:
        with open(os.path.join(DATA, f'{table}.csv'), newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = [[_convert(v) for v in row] for row in reader]
        con.execute(f'CREATE TABLE {table} ({", ".join(header)})')
        con.executemany(f'INSERT INTO {table} VALUES ({", ".join("?" * len(header))})', rows)
    con.commit()
    return con


WRITE_RESULTS = True  # build(write=False) turns this off so tests don't touch committed files


def run(con, name):
    with open(os.path.join(QUERIES, f'{name}.sql'), encoding='utf-8') as f:
        sql = f.read()
    rows = [dict(r) for r in con.execute(sql).fetchall()]
    if not WRITE_RESULTS:
        return sql.strip(), rows
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, f'{name}.csv'), 'w', newline='', encoding='utf-8') as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return sql.strip(), rows


def fmt_int(n):
    return f'{int(round(n)):,}'


# ---------------------------------------------------------------- analysis
def build(write=True):
    """Run every query. Returns (site_js, results, queries). Writes files only if write=True."""
    global WRITE_RESULTS
    WRITE_RESULTS = write
    con = load_database()
    out_results, out_queries = {}, []

    # Q1 funnel ---------------------------------------------------------
    sql, rows = run(con, 'q1_funnel')
    total = rows[0]['sessions']
    steps = [{'stage': r['stage'], 'count': r['sessions'], 'pct': round(100 * r['sessions'] / total, 1)}
             for r in rows]
    drops = [(steps[i - 1]['stage'], steps[i]['stage'], round(steps[i - 1]['pct'] - steps[i]['pct'], 1))
             for i in range(1, len(steps))]
    biggest = max(drops, key=lambda d: d[2])
    out_results['q1_funnel'] = {'steps': steps}
    out_queries.append({
        'id': 'q1', 'category': 'Funnel', 'question': 'Where do sessions drop off before an order?',
        'sql': sql, 'resultKey': 'q1_funnel', 'chartType': 'funnel_bar',
        'finding': (f"Of {fmt_int(total)} sessions, {steps[1]['pct']}% click a restaurant and "
                    f"{steps[-1]['pct']}% end in an order. The largest single drop is "
                    f"{biggest[0]} → {biggest[1]} ({biggest[2]} pp)."),
        'interpretation': ('Losses are spread across discovery (no click, no menu view) and decision (menu view '
                           'without a cart). Checkout and payment lose comparatively little, so the problem sits '
                           'before the cart, not in payments.'),
        'decision': 'Focus on the pre-cart discovery step. Checkout optimisation is a smaller lever.',
    })

    # Q2 intent ---------------------------------------------------------
    sql, rows = run(con, 'q2_intent')
    out_results['q2_intent'] = rows
    conv = {r['intent']: r for r in rows}
    vague, reorder = conv['vague_craving'], conv['reorder']
    out_queries.append({
        'id': 'q2', 'category': 'Discovery', 'question': 'Do sessions without a clear intent convert less?',
        'sql': sql, 'resultKey': 'q2_intent', 'chartType': 'intent_bar',
        'finding': (f"\"Vague craving\" sessions convert at {vague['conversion_rate']}% versus "
                    f"{reorder['conversion_rate']}% for reorders, and they are the largest intent group "
                    f"({fmt_int(vague['sessions'])} sessions)."),
        'interpretation': ('The current browse-first experience serves users who already know what they want. '
                           'Note: in this synthetic dataset the gap is an input assumption (see '
                           'src/data_generation.py, A6), so it illustrates the analysis rather than proving the gap '
                           'exists at Zomato. Real session logs would be needed to confirm it.'),
        'decision': 'Design for low-intent sessions first, and verify the gap in real data during Phase 0 instrumentation.',
    })

    # Q3 opportunity sizing --------------------------------------------
    sql, rows = run(con, 'q3_opportunity')
    opp = rows[0]
    out_results['q3_opportunity'] = opp
    uplift_pct = round(100 * opp['extra_orders'] / opp['current_orders'], 1)
    out_queries.append({
        'id': 'q3', 'category': 'Sizing', 'question': 'How big is the prize if low-intent sessions converted better?',
        'sql': sql, 'resultKey': 'q3_opportunity', 'chartType': 'opportunity_summary',
        'finding': (f"Low-intent sessions (vague craving + exploration) are {opp['pct_of_sessions']}% of traffic and "
                    f"convert at {opp['current_conv']}%. Lifting them to the 'cuisine browse' rate "
                    f"({opp['benchmark_conv']}%) adds ~{fmt_int(opp['extra_orders'])} orders per "
                    f"{fmt_int(total)} sessions (+{uplift_pct}% orders)."),
        'interpretation': ('This is a ceiling, not a forecast: it assumes TMZ fully closes the gap to a moderately '
                           'clear-intent session. The impact model later in the case uses a far more conservative lift.'),
        'decision': 'The opportunity is large enough to justify an experiment. Size the real lift with the A/B test, not this ceiling.',
    })

    # Q4 segments --------------------------------------------------------
    sql, rows = run(con, 'q4_segments')
    out_results['q4_segments'] = rows
    seg = {r['segment']: r for r in rows}
    occ, heavy, dd = seg['Occasional'], seg['Heavy'], seg['Discount-Driven']
    out_queries.append({
        'id': 'q4', 'category': 'Segmentation', 'question': 'Which segment has profitable frequency headroom?',
        'sql': sql, 'resultKey': 'q4_segments', 'chartType': 'segment_table',
        'finding': (f"Occasional users are the largest segment ({occ['pct_base']}% of users) at "
                    f"{occ['orders_per_month']} orders/month versus {heavy['orders_per_month']} for Heavy users. "
                    f"They earn ₹{occ['contribution_per_order']} contribution per order versus "
                    f"₹{dd['contribution_per_order']} for Discount-Driven users."),
        'interpretation': ('Occasional users already trust the platform and are not discount-led, so each extra order '
                           'from them is profitable. Discount-Driven users order often but earn little per order.'),
        'decision': f"Target Occasional users. Moving them from {occ['orders_per_month']} to ~{round(occ['orders_per_month'] + 0.2, 1)} orders/month is the success goal.",
    })

    # Q5 discount vs retention ------------------------------------------
    sql, rows = run(con, 'q5_discount_retention')
    out_results['q5_discount'] = rows
    low, high = rows[0], rows[-1]
    out_queries.append({
        'id': 'q5', 'category': 'Retention', 'question': 'Does discount dependency go with weaker retention?',
        'sql': sql, 'resultKey': 'q5_discount', 'chartType': 'discount_stacked',
        'finding': (f"{low['active_pct']}% of low-dependency users are active, versus {high['active_pct']}% of users "
                    f"with 80%+ dependency."),
        'interpretation': ('Correlation, not causation, and an input assumption in this synthetic data (A4). It mirrors '
                           'the widely reported pattern that discount-acquired users churn when offers stop.'),
        'decision': 'Grow frequency through better discovery, not bigger discounts. Contribution per order is a guardrail in the A/B test.',
    })

    # Q6 late delivery ----------------------------------------------------
    sql, rows = run(con, 'q6_late_delivery')
    eta = {r['delivery_status']: r for r in rows}
    out_results['q6_eta'] = eta
    late_share = round(100 * eta['late']['orders'] / (eta['late']['orders'] + eta['on_time']['orders']), 1)
    out_queries.append({
        'id': 'q6', 'category': 'Guardrail', 'question': 'How much does a late delivery hurt repeat ordering?',
        'sql': sql, 'resultKey': 'q6_eta', 'chartType': 'eta_comparison',
        'finding': (f"{late_share}% of orders arrive late. Their 30-day repeat rate is {eta['late']['repeat_rate']}% "
                    f"versus {eta['on_time']['repeat_rate']}% for on-time orders."),
        'interpretation': ('Delivery reliability matters for retention. A recommender that pushes users toward '
                           'unreliable restaurants could raise orders today and lower repeat rates later.'),
        'decision': 'ETA reliability gets 15% weight in ranking, and late-delivery rate is a guardrail metric.',
    })

    # Q7 unit economics ----------------------------------------------------
    sql, rows = run(con, 'q7_unit_economics')
    econ = rows[0]
    econ['margin_pct'] = round(100 * econ['avg_contribution'] / econ['avg_order_value'], 1)
    out_results['q7_economics'] = econ
    out_queries.append({
        'id': 'q7', 'category': 'Economics', 'question': 'What does one order earn?',
        'sql': sql, 'resultKey': 'q7_economics', 'chartType': 'economics_waterfall',
        'finding': (f"Average order ₹{econ['avg_order_value']}: revenue ₹{econ['avg_revenue']} minus variable cost "
                    f"₹{econ['avg_cost']} = ₹{econ['avg_contribution']} contribution ({econ['margin_pct']}% of order value)."),
        'interpretation': (f"Delivery cost (₹{econ['avg_delivery_cost']}) and discounts (₹{econ['avg_discount']}) are the "
                           'largest costs. Discounts are the most controllable, which is why the solution avoids them.'),
        'decision': 'The business-impact model below uses this contribution per order.',
    })

    # Q8 experiment ---------------------------------------------------------
    sql, rows = run(con, 'q8_experiment')
    g = {r['experiment_group']: r for r in rows}
    c, t = g['control'], g['treatment']

    def sample_var(r):  # population variance from SQL -> sample variance
        return r['var_orders'] * r['users'] / (r['users'] - 1)

    diff = t['avg_orders'] - c['avg_orders']
    se = math.sqrt(sample_var(t) / t['users'] + sample_var(c) / c['users'])
    ci_low, ci_high = diff - 1.96 * se, diff + 1.96 * se
    z = diff / se
    p_value = math.erfc(abs(z) / math.sqrt(2))
    rel_lift = 100 * diff / c['avg_orders']
    # users per arm needed to detect the (segment-adjusted) lift with 80% power at 95% confidence
    pooled_var = (sample_var(t) + sample_var(c)) / 2
    significant = p_value < 0.05
    sql_b, rows_b = run(con, 'q8b_experiment_by_segment')
    for r in rows_b:
        r['lift_pct'] = round(100 * (r['treatment_orders'] - r['control_orders']) / r['control_orders'], 1) \
            if r['control_orders'] else None
    # Segment-adjusted (stratified) lift: weight each segment's difference by its share of all users,
    # which removes any lift that comes only from random imbalance in segment mix between arms.
    n_all = sum(r['control_users'] + r['treatment_users'] for r in rows_b)
    adj_diff = sum((r['treatment_orders'] - r['control_orders']) * (r['control_users'] + r['treatment_users']) / n_all
                   for r in rows_b)
    adj_base = sum(r['control_orders'] * (r['control_users'] + r['treatment_users']) / n_all for r in rows_b)
    adj_lift = 100 * adj_diff / adj_base
    n_needed = math.ceil(2 * (1.96 + 0.84) ** 2 * pooled_var / adj_diff ** 2) if adj_diff else None
    ranked = sorted([r for r in rows_b if r['lift_pct'] is not None], key=lambda r: r['lift_pct'], reverse=True)
    out_results['q8_experiment'] = {
        'control': {k: c[k] for k in ('users', 'avg_orders', 'conversion_rate', 'avg_gmv', 'avg_rec_clicks')},
        'treatment': {k: t[k] for k in ('users', 'avg_orders', 'conversion_rate', 'avg_gmv', 'avg_rec_clicks')},
        'diff': round(diff, 3), 'rel_lift_pct': round(rel_lift, 1),
        'ci_low': round(ci_low, 3), 'ci_high': round(ci_high, 3),
        'p_value': round(p_value, 4), 'significant': significant,
        'n_needed_per_arm': n_needed, 'by_segment': rows_b, 'adjusted_lift_pct': round(adj_lift, 1),
    }
    verdict = ('statistically significant at 95%' if significant else
               'not statistically significant at 95%')
    out_queries.append({
        'id': 'q8', 'category': 'Experiment', 'question': 'Did the (simulated) A/B test show a lift?',
        'sql': sql + '\n\n' + sql_b, 'resultKey': 'q8_experiment', 'chartType': 'experiment_table',
        'finding': (f"Treatment users placed {t['avg_orders']} orders vs {c['avg_orders']} in control over 4 weeks: "
                    f"{rel_lift:+.1f}% (95% CI {ci_low:+.3f} to {ci_high:+.3f} orders/user, p = {p_value:.3f}), "
                    f"{verdict}."),
        'interpretation': (f"The lift is concentrated in {ranked[0]['segment']} ({ranked[0]['lift_pct']:+.1f}%) and "
                           f"{ranked[1]['segment']} ({ranked[1]['lift_pct']:+.1f}%) users, the segments TMZ targets. "
                           f"Adjusting for segment mix gives {adj_lift:+.1f}% rather than {rel_lift:+.1f}%: part of the "
                           'headline lift came from the treatment arm randomly receiving a different mix of users. '
                           'In the real test, stratify randomisation by segment (or use CUPED) and report the adjusted number.'),
        'decision': (f"Detecting a {adj_lift:.1f}% lift with 80% power needs ~{fmt_int(n_needed)} users per arm. "
                     'Run the real test at that scale for 4-6 weeks, with guardrails on contribution per order, '
                     'cancellations and late deliveries.'),
    })

    # Headline numbers other site sections reuse -------------------------
    summary = {
        'sessions': total,
        'session_conversion': steps[-1]['pct'],
        'occasional_pct': occ['pct_base'],
        'occasional_orders_per_month': occ['orders_per_month'],
        'occasional_contribution': occ['contribution_per_order'],
        'contribution_per_order': econ['avg_contribution'],
        'avg_order_value': econ['avg_order_value'],
        'vague_conversion': vague['conversion_rate'],
        'reorder_conversion': reorder['conversion_rate'],
        'experiment_rel_lift': round(rel_lift, 1),
        'experiment_adjusted_lift': round(adj_lift, 1),
        'experiment_significant': significant,
        'experiment_p_value': round(p_value, 4),
    }
    out_results['summary'] = summary

    js = ('// ============================================================\n'
          '// GENERATED FILE: do not edit by hand.\n'
          '// Produced by `python analysis/run_analysis.py`, which runs the SQL in\n'
          '// analysis/queries/ against the synthetic CSVs in data/ (SQLite).\n'
          '// Synthetic data: does not represent Zomato internal data.\n'
          '// ============================================================\n\n'
          f'const SQL_RESULTS = {json.dumps(out_results, indent=2, ensure_ascii=False)};\n\n'
          f'const SQL_QUERIES = {json.dumps(out_queries, indent=2, ensure_ascii=False)};\n')
    if write:
        with open(SITE_JS, 'w', encoding='utf-8') as f:
            f.write(js)
    return js, out_results, out_queries


def main():
    js, results, queries = build(write=True)
    print(f'Ran {len(os.listdir(QUERIES))} queries → {RESULTS}')
    print(f'Wrote {SITE_JS}')
    for q in queries:
        print(f"\n[{q['id']}] {q['question']}\n  {q['finding']}")


if __name__ == '__main__':
    main()
