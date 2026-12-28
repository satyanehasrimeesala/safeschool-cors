"""Offline tests for hazard.py."""

from pathlib import Path
from src.data_loader import load_schools
from src.hazard import load_hazard_zones, classify_exposure, add_exposure_column

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def test_load_hazard_zones():
    zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
    assert len(zones) == 2


def test_classify_exposure_levels():
    zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
    assert classify_exposure(21.3340, 72.7470, zones) == "High"   # Inside flood zone
    assert classify_exposure(21.3200, 72.7200, zones) == "Low"    # Far away


def test_add_exposure_column():
    schools_df, _ = load_schools(SAMPLE_DIR / "schools.csv")
    zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
    df = add_exposure_column(schools_df, zones)
    assert "exposure" in df.columns
    assert set(df["exposure"]).issubset({"High", "Medium", "Low"})
