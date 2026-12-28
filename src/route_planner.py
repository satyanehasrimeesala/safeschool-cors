"""Compute shortest safe evacuation routes and suggest alternatives if blocked."""

import math
from typing import Dict, Any, List, Tuple
import networkx as nx
import pandas as pd


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters between two lat/lon points."""
    r = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def nearest_node(G: nx.MultiDiGraph, lat: float, lon: float) -> Any:
    """Find the closest graph node to (lat, lon)."""
    best_node = None
    best_dist = float("inf")
    for n, data in G.nodes(data=True):
        d = _haversine_m(lat, lon, float(data["y"]), float(data["x"]))
        if d < best_dist:
            best_dist = d
            best_node = n
    return best_node


def _path_coords_and_length(G: nx.MultiDiGraph, path: List[Any]) -> Tuple[List[Tuple[float, float]], float]:
    """Extract (lat, lon) coordinates and total length in meters for a node path."""
    coords = [(float(G.nodes[n]["y"]), float(G.nodes[n]["x"])) for n in path]
    total_m = 0.0
    for u, v in zip(path[:-1], path[1:]):
        edge_dict = G.get_edge_data(u, v)
        if G.is_multigraph():
            min_len = min(float(attr.get("length", 100.0)) for attr in edge_dict.values())
        else:
            min_len = float(edge_dict.get("length", 100.0))
        total_m += min_len
    return coords, total_m


def compute_safe_route(
    G_safe: nx.MultiDiGraph,
    school_row: pd.Series,
    assembly_df: pd.DataFrame,
    walking_speed_m_per_min: float = 75.0,
) -> Dict[str, Any]:
    """Find the shortest safe route to the assigned assembly point, or nearest safe alternative."""
    start_node = nearest_node(G_safe, float(school_row["latitude"]), float(school_row["longitude"]))
    assigned_id = school_row["assembly_point_id"]

    assigned_rows = assembly_df[assembly_df["assembly_id"] == assigned_id]
    if not assigned_rows.empty:
        ap = assigned_rows.iloc[0]
        end_node = nearest_node(G_safe, float(ap["latitude"]), float(ap["longitude"]))
        try:
            path = nx.shortest_path(G_safe, start_node, end_node, weight="length")
            coords, dist_m = _path_coords_and_length(G_safe, path)
            return {
                "status": "ok",
                "assembly_id": ap["assembly_id"],
                "assembly_name": ap["name"],
                "coords": coords,
                "distance_m": round(dist_m, 1),
                "walking_time_min": round(dist_m / walking_speed_m_per_min, 1),
                "message": f"Safe route found to assigned assembly point: {ap['name']} (demonstration only).",
            }
        except nx.NetworkXNoPath:
            pass

    # Fallback: check all other assembly points
    best_alt = None
    for _, ap in assembly_df.iterrows():
        if ap["assembly_id"] == assigned_id:
            continue
        end_node = nearest_node(G_safe, float(ap["latitude"]), float(ap["longitude"]))
        try:
            path = nx.shortest_path(G_safe, start_node, end_node, weight="length")
            coords, dist_m = _path_coords_and_length(G_safe, path)
            if best_alt is None or dist_m < best_alt["distance_m"]:
                best_alt = {
                    "status": "rerouted",
                    "assembly_id": ap["assembly_id"],
                    "assembly_name": ap["name"],
                    "coords": coords,
                    "distance_m": round(dist_m, 1),
                    "walking_time_min": round(dist_m / walking_speed_m_per_min, 1),
                    "message": (
                        f"Assigned assembly point ({assigned_id}) is cut off by hazard zones. "
                        f"Nearest safe alternative: {ap['name']} (demonstration only)."
                    ),
                }
        except nx.NetworkXNoPath:
            continue

    if best_alt is not None:
        return best_alt

    return {
        "status": "blocked",
        "assembly_id": assigned_id,
        "assembly_name": "None reachable",
        "coords": [],
        "distance_m": 0.0,
        "walking_time_min": 0.0,
        "message": "No safe road route is available to any assembly point because hazard zones block all paths.",
    }
