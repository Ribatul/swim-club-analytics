# Swim Club Analytics — Scarborough Summer Swimming Series

**Power BI v1 · Season Overview complete (1 of 4 pages)**

[**Download the Power BI report (.pbix)**](https://github.com/Ribatul/swim-club-analytics/raw/refs/heads/main/power-bi/Swim-Club-Analytics-v1.pbix) · [Open and refresh](docs/powerbi-setup.md)

Across four February 2024 meets, 85 swimmers competed in six divisions. Club organisers can filter the report by week, division and event to compare participation, review lane use and see who earned the most points. This portfolio project uses fictional swimmer and coach names.

[![Power BI Season Overview showing division standings, weekly entries and the swimmer leaderboard](power-bi/season-overview.png)](power-bi/season-overview.png)

Division **13F** led with **692 points**, 21 ahead of **15M**. Robinson Clark topped the individual standings with 75 points, one ahead of Katy Jones.

Each meet had 193 entries. Across the season, organisers assigned **772 of 960 lane slots (80.42%)**. Of those entries, 758 finished, five did not start and nine either did not finish or were disqualified.

[Power BI setup and checks](docs/powerbi-setup.md) · [DAX measures](power-bi/Measures.dax) · [SQL notebook](notebooks/analytics_showcase.ipynb)

### Report progress

| Page | Status |
|---|---|
| Season Overview | Complete · v1 editable report and preview available |
| Swimmer Performance | Planned |
| Coach & Division Analysis | Planned |
| Nomination & Data Quality Audit | Planned |

## What this project demonstrates

- **Data modelling** — 14-entity relational schema with referential integrity, CHECK constraints, and uniqueness rules that catch real data-entry errors.
- **Data engineering** — CSV extraction from a formula-heavy spreadsheet, silent cleaning fixes with full audit trail, idempotent one-command build.
- **Analytical SQL** — window functions (`LAG`, `DENSE_RANK`, `ROW_NUMBER`, running aggregates), CTE chains, anti-join gap analysis, and a reusable view layer that powers BI tools cleanly.
- **Power BI** — shared dimensions filter race results and nomination records. Season Overview uses DAX to calculate participation, lane assignment and standings.

---

## Quick start

Requires Python 3.9+ and the `openpyxl` package for the extraction step (the load step uses only Python's standard library).

```bash
# 1. Install the extractor's one dependency
pip install openpyxl

# 2. Re-extract CSVs from the source spreadsheet (optional — CSVs are committed)
python scripts/extract_from_xlsx.py path/to/source.xlsx data/

# 3. Build the SQLite database
python scripts/load_data.py

# Result: swim_club.db (~430 KB)
```

To inspect the database, use [DB Browser for SQLite](https://sqlitebrowser.org/) or any SQLite client.

---

## Repository layout

```
swim-club-analytics/
├── data/                               # Clean CSVs, one per entity
├── sql/
│   ├── 01_schema.sql                   # DDL — 14 tables with constraints
│   ├── 02_indexes.sql                  # Analytical-workload indexes
│   ├── 03_validation.sql               # Row counts + integrity checks
│   ├── 10_views.sql                    # 6 reusable views (dashboard layer)
│   └── 20_analytics.sql                # 12 advanced analytical queries
├── notebooks/
│   └── analytics_showcase.ipynb        # Narrated SQL walkthrough (renders on GitHub)
├── scripts/
│   ├── extract_from_xlsx.py            # Source → clean CSVs
│   └── load_data.py                    # CSVs → SQLite database
├── power-bi/                           # Screenshot, exporter, CSVs, Power Query and DAX
├── docs/
│   ├── design-notes.md                 # Schema decisions and data quality findings
│   ├── powerbi-setup.md                # Power BI v1 build and validation
│   └── erd-guide.md                    # Notes on the ERD
├── swim_club.db                        # Built database (after load)
└── README.md
```

---

## The SQL showcase

The best entry point is `notebooks/analytics_showcase.ipynb` — GitHub renders it inline so anyone can read the queries alongside their results without installing Jupyter. It covers:

- **Four business questions** explored in SQL (coach effectiveness, division leaderboards, swimmer trending, nomination-vs-actual)
- **Window function techniques**: `LAG`, `DENSE_RANK`, `ROW_NUMBER`, running aggregates with `ROWS BETWEEN UNBOUNDED PRECEDING`
- **CTE chains** to replace deeply-nested subqueries
- **Anti-join gap analysis** for the nomination data-quality finding

---

## Dataset at a glance

| Entity                         | Rows | Notes                                              |
|--------------------------------|-----:|----------------------------------------------------|
| Official                       |   13 |                                                    |
| Coach                          |    6 |                                                    |
| RoleType                       |    3 | Starter, Scrutineer, Results Official              |
| RacemeetInstance               |    4 | Weekly meets across Feb 2024                       |
| EventType                      |    5 | Freestyle, breaststroke, butterfly, backstroke, medley |
| LaneType                       |    8 | Lanes 1–8                                          |
| ResultType                     |   11 | 1st–8th place + DNS/DNF/DSQ                        |
| Division                       |    6 | Age 13/14/15 × Male/Female                         |
| Swimmer                        |   85 |                                                    |
| RacemeetEventInstance          |   20 | 5 events × 4 weeks                                 |
| RaceInstance                   |  120 | 30 races × 4 weeks                                 |
| RaceLaneInstance               |  960 | One row per lane per race                          |
| OfficialRacemeetRoleInstance   |   28 | Officials' weekly role assignments                 |
| NominationInstance             |  149 | Pre-race event sign-ups                            |

---

## Nomination reconciliation

Of 149 recorded swimmer and meet-event nominations, 136 matched a lane assignment and 13 had no assignment. A further 636 assigned pairs had no matching nomination. Late entries and gaps in record keeping are possible explanations. The records alone cannot establish the cause.

## Tech stack

SQLite · Python · Jupyter · Power Query · DAX · Power BI Desktop
