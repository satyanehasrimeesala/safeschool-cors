"""Offline tests for summary.py."""

import pandas as pd
from src.summary import build_principal_summary


def test_build_principal_summary():
    school = pd.Series({
        "school_id": "SCH001",
        "name": "Riverbend Government High School",
        "district": "Narmada Valley",
        "state": "Gujarat",
        "student_count": 420,
        "exposure": "High",
    })
    route_info = {
        "assembly_id": "AP01",
        "assembly_name": "District Sports Ground",
        "distance_m": 610.0,
        "walking_time_min": 8.1,
        "message": "Safe route found.",
    }
    tasks_df = pd.DataFrame([
        {"item_name": "Evacuation plan posted", "status": "Done"},
        {"item_name": "Drill held this term", "status": "Pending"},
    ])
    text = build_principal_summary(
        school, route_info, tasks_df, "Approximate location.", ["CORS_B"]
    )
    assert "Riverbend Government High School" in text
    assert "1 of 2" in text
    assert "CORS_B" in text
    assert "demonstration only" in text.lower()
