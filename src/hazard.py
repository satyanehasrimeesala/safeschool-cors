"""Hazard zone loading, exposure classification, and Folium map building."""

import json
import math
from pathlib import Path
from typing import List, Tuple, Dict, Any
import pandas as pd
import folium
from shapely.geometry import Point, shape


def load_hazard_zones(path: str | Path) -> List[Dict[str, Any]]:
    """Load hazard polygons from a GeoJSON file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    zones = []
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        geom = shape(feat["geometry"])
        zones.append({
            "zone_id": props.get("zone_id", ""),
            "name": props.get("name", "Hazard Zone"),
            "hazard_type": props.get("hazard_type", "unknown"),
            "geometry": geom,
        })
    return zones


def _deg_to_meters(deg_dist: float, lat: float) -> float:
    """Approximate degree distance to meters at a given latitude."""
    meters_per_deg = 111_320 * math.cos(math.radians(lat))
    return deg_dist * max(meters_per_deg, 1.0)


def classify_exposure(lat: float, lon: float, zones: List[Dict[str, Any]]) -> str:
    """Classify school exposure as High, Medium, or Low (demonstration only)."""
    pt = Point(lon, lat)
    min_dist_m = float("inf")
    for z in zones:
        geom = z["geometry"]
        if geom.contains(pt):
            return "High"
        dist_m = _deg_to_meters(geom.distance(pt), lat)
        if dist_m < min_dist_m:
            min_dist_m = dist_m

    if min_dist_m <= 300:
        return "High"
    if min_dist_m <= 800:
        return "Medium"
    return "Low"


def add_exposure_column(schools_df: pd.DataFrame, zones: List[Dict[str, Any]]) -> pd.DataFrame:
    """Return a copy of schools_df with an 'exposure' column."""
    df = schools_df.copy()
    df["exposure"] = [
        classify_exposure(row["latitude"], row["longitude"], zones)
        for _, row in df.iterrows()
    ]
    return df


def build_exposure_map(
    schools_df: pd.DataFrame,
    assembly_df: pd.DataFrame,
    hazard_geojson_path: str | Path,
) -> folium.Map:
    """Build an interactive Folium map of schools, assembly points, and hazard zones."""
    center_lat = schools_df["latitude"].mean()
    center_lon = schools_df["longitude"].mean()
    m = folium.Map(location=[center_lat, center_lon], zoom_start=13)

    with open(hazard_geojson_path, "r", encoding="utf-8") as f:
        geojson_data = json.load(f)

    folium.GeoJson(
        geojson_data,
        name="Hazard Zones (Demo)",
        style_function=lambda feat: {
            "fillColor": "#e74c3c" if feat["properties"].get("hazard_type") == "flood" else "#e67e22",
            "color": "#c0392b",
            "weight": 2,
            "fillOpacity": 0.35,
        },
        tooltip=folium.GeoJsonTooltip(fields=["name", "hazard_type"], aliases=["Zone:", "Type:"]),
    ).add_to(m)

    color_map = {"High": "red", "Medium": "orange", "Low": "green"}
    for _, row in schools_df.iterrows():
        exp = row.get("exposure", "Low")
        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=f"{row['name']}<br>Exposure (Demo): {exp}<br>Students: {row['student_count']}",
            tooltip=f"{row['name']} ({exp})",
            icon=folium.Icon(color=color_map.get(exp, "blue"), icon="graduation-cap", prefix="fa"),
        ).add_to(m)

    for _, row in assembly_df.iterrows():
        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=f"Assembly: {row['name']}<br>Capacity: {row['capacity']}",
            tooltip=f"Assembly: {row['name']}",
            icon=folium.Icon(color="blue", icon="flag", prefix="fa"),
        ).add_to(m)

    folium.LayerControl().add_to(m)
    return m
