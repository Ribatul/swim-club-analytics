# Swim Club Analytics

I built a database and an interactive report for the Scarborough Summer Swimming Series to help club organisers check race entries, track lane use and compare swimmer results. The project covers 85 swimmers across six divisions and 120 races over four weeks in February 2024. Swimmer and coach names are fictional.

## Why the records needed checking

The spreadsheet listed event registrations, lane assignments and race results separately. A swimmer could register for an event, receive a lane and still miss the start. Counting any one of those records as a completed swim would give organisers the wrong participation figures.

I also found the same swimmer listed in two lanes of the same backstroke race in each of the four weeks. I corrected the duplicate assignments and kept the empty lanes in the database so the club could still measure how much capacity it used.

## How I built it

1. **Prepared the data.** I used Python to standardise swimmer IDs and remove duplicate entries from the spreadsheet export.
2. **Designed the database.** I linked swimmers, events, races and results across 14 SQLite tables. I added rules to prevent two swimmers sharing a lane or one swimmer occupying two lanes in the same race.
3. **Analysed the season.** I used SQL to match registrations to lane assignments, calculate standings and compare weekly results. I documented the queries and their results in a Jupyter notebook.
4. **Built the report.** I exported six tables from SQLite, loaded them through Power Query and wrote DAX measures for entries, finishes, points and lane use. I checked the report totals against the SQL results.

## What I found

| Question | Finding |
|---|---|
| How much race capacity did the club use? | Organisers assigned 772 of 960 lane slots (80.42%), leaving 188 available. |
| How many entries led to a finish? | 758 of 772. Five entries were marked “did not start”. Nine were disqualifications or incomplete swims. |
| Did registrations match lane assignments? | Of 149 recorded registrations, 136 matched an assignment and 13 had no lane. A further 636 assignments had no matching registration. |
| Which division led the standings? | The 13-year-old girls’ division (13F) earned 692 points, 21 ahead of the 15-year-old boys’ division (15M). |

The registration gap is the first issue I’d investigate with the club. I’d check how officials recorded late entries and whether the spreadsheet included every registration before using it to plan the next meet.

## Season Overview in Power BI

The first report page is complete. Select a week, division or event to see how participation, lane use and the swimmer leaderboard change.

[![Season Overview with lane use, division points, weekly participation and swimmer results](power-bi/season-overview.png)](power-bi/season-overview.png)

[Download the editable Power BI report (.pbix)](https://github.com/Ribatul/swim-club-analytics/raw/refs/heads/main/power-bi/Swim-Club-Analytics-v1.pbix) · [Open and refresh the report](docs/powerbi-setup.md)

Three further pages are planned for individual swimmer performance, coach and division comparisons, and registration checks.

## Explore the analysis

[SQL notebook with results](notebooks/analytics_showcase.ipynb) · [Database design and data quality decisions](docs/design-notes.md) · [SQL queries](sql/20_analytics.sql) · [DAX measures](power-bi/Measures.dax)

<details>
<summary>Rebuild the database and reporting tables</summary>

The cleaned CSV files are included. From the repository root, run these commands with Python 3.9 or later.

```bash
python scripts/load_data.py
python power-bi/export_powerbi.py swim_club.db power-bi/tables
```

The first command builds `swim_club.db`. The second refreshes the six CSV files used by Power BI. See the [schema](sql/01_schema.sql), [validation checks](sql/03_validation.sql) and [reporting views](sql/10_views.sql) for the underlying logic.

</details>
