"""Offline tests for drill_planner.py."""

import pandas as pd
from src.drill_planner import generate_drill_checklist


def test_generate_drill_checklist():
    school = pd.Series({
        "school_id": "SCH001",
        "name": "Riverbend Government High School",
        "district": "Narmada Valley",
        "state": "Gujarat",
        "student_count": 420,
        "assembly_point_id": "AP01",
    })
    route_info = {
        "assembly_id": "AP01",
        "assembly_name": "District Sports Ground",
        "distance_m": 610.0,
        "walking_time_min": 8.1,
        "message": "Safe route found.",
    }
    text = generate_drill_checklist(school, route_info)
    assert "Riverbend Government High School" in text
    assert "District Sports Ground" in text
    assert "demonstration only" in text.lower()
