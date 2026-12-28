"""Generate a printable evacuation drill checklist for a school."""

from typing import Dict, Any
import pandas as pd


def generate_drill_checklist(school_row: pd.Series, route_info: Dict[str, Any]) -> str:
    """Create a plain-language, printable drill checklist for the selected school."""
    school_name = school_row["name"]
    students = school_row["student_count"]
    ap_name = route_info.get("assembly_name", school_row["assembly_point_id"])
    dist = route_info.get("distance_m", 0.0)
    walk_min = route_info.get("walking_time_min", 0.0)
    status_note = route_info.get("message", "")

    lines = [
        f"EVACUATION DRILL CHECKLIST — {school_name}",
        "=" * 55,
        "Note: For demonstration only, not an official evacuation plan.",
        "",
        f"School ID:        {school_row['school_id']}",
        f"District / State: {school_row['district']}, {school_row['state']}",
        f"Students:         {students}",
        f"Assembly Point:   {ap_name} ({route_info.get('assembly_id', '')})",
        f"Route Distance:   {dist} m (Est. {walk_min} min walk)",
        f"Route Status:     {status_note}",
        "",
        "BEFORE THE DRILL",
        "[ ] Confirm alarm/bell signal and PA announcement script",
        "[ ] Verify class attendance rosters and emergency contact list",
        "[ ] Check first-aid kit, whistle, and high-visibility vests",
        "[ ] Assign teachers to lead front and sweep rear of each class",
        "",
        "DURING THE DRILL",
        "[ ] Sound evacuation signal and instruct students to stay calm",
        "[ ] Follow the marked safe route avoiding hazard zones",
        "[ ] Assist younger students and anyone needing mobility support",
        "[ ] Record actual departure and arrival times at assembly point",
        "",
        "AT THE ASSEMBLY POINT",
        "[ ] Take full headcount against class attendance rosters",
        "[ ] Report missing or injured persons immediately",
        "[ ] Debrief staff and log drill completion in Preparedness Tracker",
    ]
    return "\n".join(lines)
