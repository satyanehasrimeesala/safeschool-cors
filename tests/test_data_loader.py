"""Offline tests for data_loader.py."""

from pathlib import Path
import pandas as pd
from src.data_loader import load_schools, load_assembly_points, validate_dataframe, SCHOOL_COLUMNS

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def test_load_sample_schools():
    valid_df, errors_df = load_schools(SAMPLE_DIR / "schools.csv")
    assert len(valid_df) == 10
    assert errors_df.empty


def test_load_sample_assembly_points():
    valid_df, errors_df = load_assembly_points(SAMPLE_DIR / "assembly_points.csv")
    assert len(valid_df) == 4
    assert errors_df.empty


def test_bad_coordinates_and_missing_values():
    df = pd.DataFrame([
        {
            "school_id": "S1",
            "name": "Good School",
            "district": "D1",
            "state": "S1",
            "latitude": 21.3,
            "longitude": 72.7,
            "student_count": 100,
            "assembly_point_id": "AP01",
        },
        {
            "school_id": "S2",
            "name": "",
            "district": "D1",
            "state": "S1",
            "latitude": 99.0,
            "longitude": 72.7,
            "student_count": 100,
            "assembly_point_id": "AP01",
        },
    ])
    valid_df, errors_df = validate_dataframe(df, SCHOOL_COLUMNS)
    assert len(valid_df) == 1
    assert len(errors_df) == 1
    assert "latitude" in errors_df.iloc[0]["issue"]
