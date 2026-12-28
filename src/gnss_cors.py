"""Read RINEX station metadata and compute daily CORS displacement rates."""

import math
from pathlib import Path
from typing import Dict, Any
import pandas as pd


def _parse_rinex_header_fallback(rnx_path: str | Path) -> Dict[str, Any]:
    """Pure-Python fallback to read RINEX header fields if georinex/ncompress is unavailable."""
    info: Dict[str, Any] = {
        "station_name": "Unknown",
        "approx_xyz": None,
        "obs_start": "Unknown",
        "obs_end": "Unknown",
    }
    with open(rnx_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            label = line[60:].strip()
            val = line[:60].strip()
            if label == "MARKER NAME":
                info["station_name"] = val
            elif label == "APPROX POSITION XYZ":
                info["approx_xyz"] = [float(x) for x in val.split()[:3]]
            elif label == "TIME OF FIRST OBS":
                info["obs_start"] = val
            elif label == "TIME OF LAST OBS":
                info["obs_end"] = val
            elif label == "END OF HEADER":
                break
    return info


def read_rinex_metadata(rnx_path: str | Path) -> Dict[str, Any]:
    """Read station name, approximate XYZ position, and observation span from a RINEX file."""
    try:
        import georinex as gr
        hdr = gr.rinexheader(str(rnx_path))
        return {
            "station_name": str(hdr.get("MARKER NAME", "Unknown")).strip(),
            "approx_xyz": hdr.get("position", hdr.get("APPROX POSITION XYZ", None)),
            "obs_start": str(hdr.get("t0", hdr.get("TIME OF FIRST OBS", "Unknown"))),
            "obs_end": str(hdr.get("TIME OF LAST OBS", "Unknown")),
        }
    except ImportError:
        return _parse_rinex_header_fallback(rnx_path)


def compute_displacement_rates(
    csv_path: str | Path,
    threshold_mm_per_day: float = 2.0,
) -> pd.DataFrame:
    """Compute displacement rate (mm/day) per CORS station and flag stations above threshold."""
    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"])
    rows = []

    for station_id, grp in df.groupby("station_id"):
        grp = grp.sort_values("date")
        first, last = grp.iloc[0], grp.iloc[-1]
        days = max((last["date"] - first["date"]).days, 1)

        de = float(last["east_mm"]) - float(first["east_mm"])
        dn = float(last["north_mm"]) - float(first["north_mm"])
        du = float(last["up_mm"]) - float(first["up_mm"])
        total_mm = math.sqrt(de ** 2 + dn ** 2 + du ** 2)
        rate = total_mm / days

        rows.append({
            "station_id": station_id,
            "latitude": float(last["latitude"]),
            "longitude": float(last["longitude"]),
            "total_disp_mm": round(total_mm, 2),
            "rate_mm_per_day": round(rate, 2),
            "flagged": rate > threshold_mm_per_day,
        })

    return pd.DataFrame(rows)


def location_confidence_note(school_row: pd.Series) -> str:
    """Return a plain-language location confidence note for a school."""
    src = str(school_row.get("coord_source", "")).strip().upper()
    if src == "CORS":
        return "High confidence: coordinates come from surveyed CORS-referenced data."
    return "Approximate location: coordinates are not yet CORS-surveyed."
