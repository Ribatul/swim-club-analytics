"""Export reporting tables from the database built by scripts/load_data.py."""
import argparse
import csv
from pathlib import Path
import sqlite3

# Type annotations drive the generated Power Query import.
TABLES = {
    "DimMeet": (
        "meet_id:text meet_date:date competition_week:int",
        """SELECT racemeetInstanceID, racemeetDate, weekOfCompetition
           FROM RacemeetInstance ORDER BY racemeetDate, racemeetInstanceID""",
    ),
    "DimEvent": (
        "event_id:text event_name:text stroke:text distance_m:int",
        """SELECT eventTypeID, eventDescription, strokeType, distancePerLeg * numberOfLegs
           FROM EventType ORDER BY eventTypeID""",
    ),
    "DimDivision": (
        "division_id:text division_label:text age_group:int gender:text coach_id:text coach_name:text",
        """SELECT divisionID, age || gender, age, gender, d.coachID, c.firstName || ' ' || c.lastName
           FROM Division d JOIN Coach c ON d.coachID=c.coachID ORDER BY divisionID""",
    ),
    "DimSwimmer": (
        "swimmer_id:text swimmer_name:text swimmer_label:text age:int gender:text",
        """SELECT swimmerID, swimmer_name,
                  CASE WHEN COUNT(*) OVER (PARTITION BY swimmer_name) > 1
                       THEN swimmer_name || ' (' || swimmerID || ')' ELSE swimmer_name END,
                  age, gender FROM v_swimmer_dim ORDER BY swimmerID""",
    ),
    "FactLane": (
        "lane_slot_id:text race_id:text meet_event_id:text meet_id:text event_id:text "
        "division_id:text swimmer_id:text lane_number:int lane_status:text result:text "
        "points:int time_seconds:number is_finished:int",
        """SELECT l.raceLaneInstanceID, r.raceInstanceID, e.racemeetEventInstanceID,
                  e.racemeetInstanceID, e.eventTypeID, r.divisionID, l.swimmerID,
                  t.laneNumber,
                  CASE WHEN l.swimmerID IS NULL THEN 'Unassigned'
                       ELSE 'Assigned' END,
                  v.positionResult, v.points,
                  CASE WHEN v.completed_flag = 1 AND v.time_seconds > 0
                       THEN v.time_seconds END,
                  CASE WHEN v.positionResult IN
                      ('1st','2nd','3rd','4th','5th','6th','7th','8th')
                       THEN 1 ELSE 0 END
           FROM RaceLaneInstance l
           JOIN RaceInstance r USING (raceInstanceID)
           JOIN RacemeetEventInstance e USING (racemeetEventInstanceID)
           JOIN LaneType t USING (laneTypeID)
           LEFT JOIN v_race_results v USING (raceLaneInstanceID)
           ORDER BY l.raceLaneInstanceID""",
    ),
    "FactNominationAudit": (
        "meet_event_id:text swimmer_id:text meet_id:text event_id:text division_id:text "
        "audit_status:text",
        """SELECT a.racemeetEventInstanceID, a.swimmerID, e.racemeetInstanceID,
                  e.eventTypeID, s.divisionID,
                  CASE a.status
                      WHEN 'Nominated and raced' THEN 'Nominated and assigned'
                      WHEN 'Nominated but did not race' THEN 'Nominated without assignment'
                      WHEN 'Raced but did not nominate' THEN 'Assigned without nomination'
                  END
           FROM v_nomination_audit a
           JOIN RacemeetEventInstance e USING (racemeetEventInstanceID)
           JOIN v_swimmer_dim s USING (swimmerID)
           ORDER BY a.racemeetEventInstanceID, a.swimmerID""",
    ),
}
KEYS = {
    "DimMeet": ("meet_id",),
    "DimEvent": ("event_id",),
    "DimDivision": ("division_id",),
    "DimSwimmer": ("swimmer_id",),
    "FactLane": ("lane_slot_id",),
    "FactNominationAudit": ("meet_event_id", "swimmer_id"),
}

def load_tables(db_path):
    with sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("SQLite foreign-key check failed.")
        tables = {}
        for name, (schema, query) in TABLES.items():
            header = [column.split(":")[0] for column in schema.split()]
            rows = [dict(zip(header, row)) for row in db.execute(query)]
            keys = [tuple(row[key] for key in KEYS[name]) for row in rows]
            if len(keys) != len(set(keys)) or any(None in key for key in keys):
                raise ValueError(f"{name} contains invalid keys.")
            tables[name] = rows
        for dimension, (key,) in list(KEYS.items())[:4]:
            allowed = {row[key] for row in tables[dimension]}
            for fact in ("FactLane", "FactNominationAudit"):
                actual = {row[key] for row in tables[fact]}
                if fact == "FactLane" and key == "swimmer_id":
                    actual.discard(None)
                if actual - allowed:
                    raise ValueError(f"{fact} contains unmatched {key} values.")
        if any(row["audit_status"] is None for row in tables["FactNominationAudit"]):
            raise ValueError("Unmapped nomination audit status.")
        return tables

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tables = load_tables(args.database)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        fields = [column.split(":")[0] for column in TABLES[name][0].split()]
        with (args.output / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        print(f"{name}: {len(rows):,} rows")

if __name__ == "__main__":
    main()
