# Swim Club Analytics in Power BI Desktop

The reporting package extends the existing Google Sheets and Oracle APEX project through its checked-in CSVs, Python loader, SQLite views and Jupyter notebook. The source is [Ribatul/swim-club-analytics at 77fe272](https://github.com/Ribatul/swim-club-analytics/tree/77fe272b9c374626ed72fec1e8a139dc2351cb23). The original workbook and live APEX environment were outside the available snapshot. The checked-in CSVs already contain the documented extraction fixes for ID padding, duplicate nominations and duplicate lane assignments.

## Open the saved report

Open [Swim-Club-Analytics-v1.pbix](../power-bi/Swim-Club-Analytics-v1.pbix) in Power BI Desktop to explore the imported data. Select **Total Points** in the leaderboard until the highest score appears first.

To refresh, download the repository and extract it. In **Home → Transform data → Edit parameters**, set `DataFolder` to the full local path of `power-bi/tables`. Apply changes and refresh. The assembly instructions below are for rebuilding the report from scratch.

## Semantic model

| Table | Grain and unique key | Rows | SQLite source |
|---|---|---:|---|
| DimMeet | One meet per `meet_id` | 4 | RacemeetInstance |
| DimEvent | One event type per `event_id` | 5 | EventType |
| DimDivision | One division per `division_id` | 6 | Division |
| DimSwimmer | One swimmer per `swimmer_id` | 85 | v_swimmer_dim |
| FactLane | One scheduled lane slot per `lane_slot_id` | 960 | RaceLaneInstance, race/event keys and v_race_results |
| FactNominationAudit | One observed swimmer × meet-event pair per `swimmer_id` + `meet_event_id` | 785 | v_nomination_audit with event and swimmer keys |

Create all eight active relationships below. Set cardinality to one-to-many and cross-filter direction to Single, from dimension to fact. Each destination cell is a separate relationship.

| One side | Many side | Many side |
|---|---|---|
| DimMeet[meet_id] | FactLane[meet_id] | FactNominationAudit[meet_id] |
| DimEvent[event_id] | FactLane[event_id] | FactNominationAudit[event_id] |
| DimDivision[division_id] | FactLane[division_id] | FactNominationAudit[division_id] |
| DimSwimmer[swimmer_id] | FactLane[swimmer_id] | FactNominationAudit[swimmer_id] |

The facts share dimensions without a direct relationship to each other. FactLane uses the race division. The audit uses the swimmer's recorded division because nominations are for a meet-event. These divisions agree for all assigned lanes in the current data. If swimmers change divisions in a future season, review that assumption before reporting division-level audit results.

The model includes four meets from 3–23 February 2024. `meet_date` is the event date for both facts. Nomination submission dates and official staffing are outside this report scope. DimMeet serves as a meet slicer. It has four dates, so the report uses date or competition week directly without calendar time intelligence. Use fictional swimmer and coach names for display and IDs for relationships. The same coach ID can group multiple divisions if assignments change in a future extract.

## Assemble the report

1. Clone this repository and open the power-bi folder. Open a blank Power BI Desktop report and save it as `Swim Club Analytics.pbix`.
2. In **File → Options and settings → Options → Current File → Data Load**, disable automatic relationship detection and Auto date/time if enabled. In **Home → Transform data**, open Power Query. Choose **Manage Parameters → New Parameter** and make `DataFolder` a required Text parameter set to the absolute path of the `power-bi/tables` directory.
3. Open `Power-Query.txt`. Use **New Source → Blank Query → Advanced Editor** to create the `LoadCsv` function from its block. Create the six table queries the same way, using the exact names in the file. Right-click the six queries and verify **Enable load** is selected. The function and parameter serve as import helpers. Select **Close & Apply**.
4. In **Modeling → Manage relationships → New**, create the eight links listed above. In Model view, hide fact join keys and raw numeric fields from report view once the measures are added. Keep the fact audit status visible. Set DimMeet[competition_week] to **Don't summarize**. Use DimMeet[meet_date] directly whenever selecting the date field, instead of the date hierarchy.
5. Create each measure from [Measures.dax](../power-bi/Measures.dax) separately under FactLane. Format Lane Assignment Rate as a percentage with two decimals.
6. Recreate [Season Overview](../power-bi/season-overview.png) using the fields below. 

| Visual | Fields |
|---|---|
| Slicers | DimMeet competition_week, DimDivision division_label, DimEvent event_name |
| Cards | Total Points, Entries, Finishes, Lane Assignment Rate |
| Horizontal bars | Division label by Total Points, descending |
| Columns | Entries by competition week, ascending |
| Leaderboard | DimSwimmer swimmer_label, Entries, Finishes, Wins, Total Points. Filter Entries above zero and sort by Total Points descending. |

The swimmer label adds IDs to duplicate names so all 85 swimmers remain distinct. Each assigned lane counts as an entry, including DNS, DNF and DSQ. A finish requires a ranked result.

## Checks

With filters cleared, expect 4,008 points, 772 entries, 758 finishes, 120 wins and 80.42% lane assignment. Select week 1 to check for 1,000 points, 193 entries and 189 finishes.

## Refresh

Run from the repository root, then refresh in Power BI Desktop.

```sh
python scripts/load_data.py
python power-bi/export_powerbi.py swim_club.db power-bi/tables
```
