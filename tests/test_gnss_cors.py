"""Offline tests for gnss_cors.py."""

from pathlib import Path
import pandas as pd
from src.gnss_cors import read_rinex_metadata, compute_displacement_rates, location_confidence_note

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def test_read_rinex_metadata():
    meta = read_rinex_metadata(SAMPLE_DIR / "sample_station.rnx")
    assert meta["station_name"] == "CORS_DEMO"
    assert meta["approx_xyz"] is not None


def test_compute_displacement_rates():
    df = compute_displacement_rates(SAMPLE_DIR / "sample_gnss_positions.csv", threshold_mm_per_day=2.0)
    assert len(df) == 3
    flagged = df[df["flagged"]]["station_id"].tolist()
    assert "CORS_B" in flagged
    assert "CORS_A" not in flagged


def test_location_confidence_note():
    cors_row = pd.Series({"coord_source": "CORS"})
    approx_row = pd.Series({"coord_source": "manual"})
    assert "CORS-referenced" in location_confidence_note(cors_row)
    assert "Approximate" in location_confidence_note(approx_row)
