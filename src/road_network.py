"""Load road networks (offline GraphML or OpenStreetMap) and filter hazard-intersecting roads."""

from pathlib import Path
from typing import List, Dict, Any
import networkx as nx
from shapely.geometry import LineString, Point


def load_road_network(
    graphml_path: str | Path,
    center_lat: float | None = None,
    center_lon: float | None = None,
    dist_m: int = 2500,
    use_osm: bool = False,
) -> nx.MultiDiGraph:
    """Load a road network from a local GraphML file or OpenStreetMap via osmnx."""
    if use_osm and center_lat is not None and center_lon is not None:
        import osmnx as ox
        return ox.graph_from_point((center_lat, center_lon), dist=dist_m, network_type="walk")
    return nx.read_graphml(graphml_path)


def remove_hazard_edges(G: nx.MultiDiGraph, zones: List[Dict[str, Any]]) -> nx.MultiDiGraph:
    """Return a copy of G with road segments intersecting any hazard zone removed."""
    G_safe = G.copy()
    edges_to_remove = []

    is_multi = G_safe.is_multigraph()
    edge_iter = G_safe.edges(keys=True, data=True) if is_multi else G_safe.edges(data=True)

    for edge in edge_iter:
        u, v = edge[0], edge[1]
        k = edge[2] if is_multi else None
        u_data = G_safe.nodes[u]
        v_data = G_safe.nodes[v]
        u_lon, u_lat = float(u_data["x"]), float(u_data["y"])
        v_lon, v_lat = float(v_data["x"]), float(v_data["y"])
        line = LineString([(u_lon, u_lat), (v_lon, v_lat)])

        for z in zones:
            if z["geometry"].intersects(line):
                edges_to_remove.append((u, v, k) if is_multi else (u, v))
                break

    G_safe.remove_edges_from(edges_to_remove)
    return G_safe
