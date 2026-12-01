# Too Maaa Zooo: a Zomato Product Case Study

**How could Zomato get its Occasional users to order a little more often, without paying for it in discounts?**

An end-to-end product management case study: problem framing, SQL analysis, prioritisation, PRD, experiment design and readout, unit economics, and an interactive prototype.

[![Tests](https://github.com/priyansh-2407/Zomato-Procduct-Case-Study-Interactive-AI-Recommendation-Feature/actions/workflows/ci.yml/badge.svg)](https://github.com/priyansh-2407/Zomato-Procduct-Case-Study-Interactive-AI-Recommendation-Feature/actions/workflows/ci.yml)
[![Live case study](https://img.shields.io/badge/Live_case_study-Open_the_site-e23744?style=for-the-badge)](https://priyansh-2407.github.io/Zomato-Procduct-Case-Study-Interactive-AI-Recommendation-Feature/)

*By [Priyansh Gupta](https://linkedin.com/in/priyansh-gupta-0205612a4), IIT Ropar. Independent portfolio project, not affiliated with Zomato / Eternal.*

---

## The case in 60 seconds

| | |
|---|---|
| **Problem** | Sessions that start without a clear intent ("vague craving", "exploring") convert worst: 11.0% vs 32.3% for reorders. |
| **Who** | **Occasional users**: ~35% of users, ~2 orders/month, ₹34 contribution per order, low discount use. |
| **Solution** | **Too Maaa Zooo**: pick a mood and a few constraints and get 5 ranked picks, each with a "why". Rule-based and explainable for v1. |
| **Success metric** | Incremental successful orders per eligible user per month. Guardrails: contribution per order, cancellations, late deliveries, restaurant concentration. |
| **Validation** | Segment-stratified A/B test. A simulated readout shows a raw +6.9% lift that drops to **+4.0% after adjusting for segment mix**, and the real test is sized for it. |
| **Business case** | +0.2 orders/month on 5M Occasional users, after 25% cannibalisation, is worth **~₹31 Cr/year** in contribution (base scenario, illustrative). It breaks even at +0.02 orders/user/month, and frequency lift and reach drive most of the uncertainty. |

---

## What's in the repo

| Artifact | What it shows | Where |
|---|---|---|
| Interactive case study | The full story in PM order: summary → problem → users → evidence → solution → prototype → metrics → impact → roadmap | [`web/`](web/) · [live site](https://priyansh-2407.github.io/Zomato-Procduct-Case-Study-Interactive-AI-Recommendation-Feature/) |
| Written case study | The same case as a document | [`docs/case-study.md`](docs/case-study.md) |
| PRD | Goals, users, requirements, edge cases | [`docs/product-requirements.md`](docs/product-requirements.md) |
| Metrics & instrumentation | Metric tree, 13-event tracking spec, guardrail thresholds, sensitivity analysis | [`docs/metrics.md`](docs/metrics.md) |
| Experiment plan | Design, sample size, decision rules, simulated readout | [`docs/experiment.md`](docs/experiment.md) |
| SQL analysis | 9 queries + a runner that regenerates every number on the site | [`analysis/`](analysis/) |
| Ranking logic | Scoring model, diversity rules, edge cases | [`docs/algorithm.md`](docs/algorithm.md) · [`src/recommendation_engine.py`](src/recommendation_engine.py) |
| Synthetic data generator | Seeded, with every behavioural assumption listed | [`src/data_generation.py`](src/data_generation.py) |

---

## How the analysis works

```
src/data_generation.py   →  data/*.csv           (seeded synthetic data, assumptions A1–A7)
analysis/queries/*.sql   →  analysis/run_analysis.py (loads CSVs into SQLite, runs every query)
                         →  analysis/results/*.csv  +  web/sql-data.js  (the site reads this)
```

- **The SQL is real.** Every query shown on the site is read from `analysis/queries/` and executed in SQLite. The "finding" sentences are filled in from the query results, so the site can't drift from the analysis.
- **Reproducible.** Standard library only for the analysis; `numpy` + `pandas` for the generator.

```bash
pip install -r requirements.txt
python src/data_generation.py      # regenerate data/ (seeded, ~10s)
python analysis/run_analysis.py    # run all SQL, rewrite web/sql-data.js
python -m http.server --directory web 8000   # open http://localhost:8000
```

### Quality checks

25 automated tests run on every push ([GitHub Actions](.github/workflows/ci.yml)), and the live site only deploys if they pass:

- **Reproducibility:** regenerating the data from the seeded generator gives byte-identical files.
- **Analysis in sync:** the committed SQL results and `web/sql-data.js` match a fresh run of the queries, and the site shows the exact SQL files.
- **Data assumptions hold:** e.g. segment frequency order, retention falling with discount dependency, the intent gap.
- **Recommender parity:** the Python reference engine and the website's JavaScript rank restaurants identically across 68 scenarios (the test runs the site's own code in Node).
- **Business case:** Python and website maths agree (scenarios and sensitivity), and the README and case study quote the computed numbers.

```bash
pip install -r requirements.txt pytest
python -m pytest tests        # needs Node.js for the website parity tests
```

---

## Being honest about the data

- **Public data:** company figures (22.9M monthly transacting customers, ₹10,769 Cr food GOV, 5.0% adjusted EBITDA as % of NOV, all Q1 FY26) come from Eternal's filings.
- **Synthetic data:** all behavioural analysis uses a dataset I generated. Its patterns (segment frequency, intent conversion gaps, discount and retention, the experiment effect) are **explicit assumptions** listed at the top of `src/data_generation.py`. The SQL therefore *recovers* those assumptions. It demonstrates the analysis I'd run on real data, not facts about Zomato.
- **Choice overload is treated as a hypothesis, not a finding.** The research is mixed (a 2010 meta-analysis of 50 experiments found an average effect near zero), and the synthetic data doesn't model it. The experiment is how you'd find out.
- **The recommender is rule-based on purpose.** A weighted score over 7 signals plus diversity rules: explainable, and shippable without training data. Learned ranking is a later roadmap phase.

---

## Skills demonstrated

Problem framing · hypothesis trees · RICE prioritisation · metric trees and instrumentation specs · sensitivity analysis · SQL (CTEs, conditional aggregation, joins) · funnel and segment analysis · opportunity sizing · PRD writing · north-star and guardrail metrics · A/B test design, power analysis and readout (incl. stratification) · unit economics and cannibalisation · prototyping (HTML/JS)

---

## Repository structure

```
├── analysis/
│   ├── queries/          # q1_funnel.sql … q8b_experiment_by_segment.sql
│   ├── results/          # CSV output of each query
│   └── run_analysis.py   # runs the SQL, writes web/sql-data.js
├── data/                 # synthetic CSVs (users, orders, sessions, restaurants, experiments)
├── docs/                 # case study, PRD, metrics, experiment plan, algorithm, sources, interview prep
├── src/
│   ├── data_generation.py
│   ├── recommendation_engine.py
│   └── unit_economics.py
├── tests/                # pytest suite + js_harness.js (runs the site's code in Node)
└── web/                  # the interactive case study (static HTML/CSS/JS, Chart.js vendored)
```

---

*Uses publicly available information and clearly labelled synthetic data. No Zomato internal data was accessed. Not affiliated with Zomato / Eternal Ltd.*
