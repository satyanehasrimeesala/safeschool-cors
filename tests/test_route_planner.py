"""Offline tests for road_network.py and route_planner.py."""

from pathlib import Path
from src.data_loader import load_schools, load_assembly_points
from src.hazard import load_hazard_zones
from src.road_network import load_road_network, remove_hazard_edges
from src.route_planner import compute_safe_route

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def test_safe_route_offline():
    schools_df, _ = load_schools(SAMPLE_DIR / "schools.csv")
    assembly_df, _ = load_assembly_points(SAMPLE_DIR / "assembly_points.csv")
    zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
    G = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
    G_safe = remove_hazard_edges(G, zones)

    # SCH002 (Greenfield Primary) -> AP01 should have a safe route
    sch2 = schools_df[schools_df["school_id"] == "SCH002"].iloc[0]
    res = compute_safe_route(G_safe, sch2, assembly_df)
    assert res["status"] == "ok"
    assert res["distance_m"] > 0
    assert len(res["coords"]) >= 2
