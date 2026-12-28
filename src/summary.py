"""Generate a one-page plain-language summary for a school principal."""

from typing import Dict, Any, List
import pandas as pd


def build_principal_summary(
    school_row: pd.Series,
    route_info: Dict[str, Any],
    tasks_df: pd.DataFrame,
    cors_note: str,
    flagged_stations: List[str],
) -> str:
    """Create a concise, under-1-minute plain-language summary for a school."""
    done_count = int((tasks_df["status"] == "Done").sum()) if not tasks_df.empty else 0
    total_tasks = len(tasks_df)
    flagged_text = ", ".join(flagged_stations) if flagged_stations else "None"

    lines = [
        f"SAFESCHOOL CORS — ONE-PAGE SUMMARY: {school_row['name']}",
        "=" * 60,
        "IMPORTANT: Demonstration only, not an official hazard assessment.",
        "",
        f"District / State: {school_row['district']}, {school_row['state']}",
        f"Students:         {school_row['student_count']}",
        f"Exposure Level:   {school_row.get('exposure', 'Unknown')} (demonstration only)",
        f"Location Note:    {cors_note}",
        "",
        "EVACUATION ROUTE",
        f"- Target Assembly Point: {route_info.get('assembly_name', 'N/A')} ({route_info.get('assembly_id', '')})",
        f"- Distance & Walk Time:  {route_info.get('distance_m', 0)} m (~{route_info.get('walking_time_min', 0)} min)",
        f"- Route Note:            {route_info.get('message', '')}",
        "",
        "PREPAREDNESS & GROUND MOVEMENT",
        f"- Readiness Tasks Done:  {done_count} of {total_tasks}",
        f"- Flagged CORS Stations: {flagged_text}",
    ]
    return "\n".join(lines)
