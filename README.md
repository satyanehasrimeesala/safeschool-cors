# SafeSchool CORS

**Live App:** [https://safeschool-cors-xw5uedsr6jg5jzmbniqgdc.streamlit.app/](https://safeschool-cors-xw5uedsr6jg5jzmbniqgdc.streamlit.app/)

**Evacuation Planning & Disaster Preparedness for Schools using CORS and Geospatial Routing**

> **Disclaimer:** All hazard zones, exposure levels, evacuation routes, and CORS displacement alerts in this repository use synthetic sample data for **demonstration purposes only**. They do not constitute an official hazard assessment or emergency evacuation plan.

---

## Overview

**SafeSchool CORS** is a decision-support web application built for school principals, teachers, and district disaster-management officers. It combines **Continuously Operating Reference Station (CORS)** ground-movement monitoring with **road-network evacuation routing** and **school-level preparedness tracking**—presented in plain language without requiring GNSS or GIS expertise.

Currently configured with sample data for **Narasaraopet, Palnadu District, Andhra Pradesh** (10 schools, 4 assembly points, 2 demo hazard zones, and 3 CORS stations).

## Key Features

- **Hazard Exposure Mapping:** Interactive Folium map classifying schools into **Low**, **Medium**, or **High** exposure based on proximity to flood and landslide GeoJSON polygons.
- **Hazard-Aware Evacuation Routing:** Removes road segments intersecting hazard zones and computes the shortest safe walking path (`networkx` / `osmnx`) to the assigned assembly point—automatically suggesting the nearest reachable alternative if the primary route is blocked.
- **CORS & Ground-Movement Monitoring:**
  - Parses RINEX station metadata (`MARKER NAME`, approximate XYZ coordinates, observation span) using `georinex` with a pure-Python fallback.
  - Computes daily 3D displacement rates (mm/day) from coordinate time series and flags stations exceeding a configurable threshold.
  - Displays a plain-language **location confidence** note per school (CORS-surveyed vs. approximate).
- **Printable Drill Checklists:** Generates school-specific evacuation drill checklists tied to the computed safe route, downloadable as `.txt`.
- **SQLite Preparedness Tracker:** Tracks per-school readiness tasks (*Evacuation plan posted*, *Drill held this term*, *Emergency contacts updated*, *First-aid kit checked*) with status and last-updated dates.
- **One-Page Principal Summary:** Concise, under-1-minute plain-language report per school with one-click download.

## Project Structure

```text
safeschool_cors/
├── app.py                        # Streamlit dashboard & navigation
├── requirements.txt              # Python dependencies
├── .env.example                  # Template for Survey of India FTP/API credentials
├── data/
│   └── sample/
│       ├── schools.csv           # Sample school registry (Narasaraopet, Palnadu)
│       ├── assembly_points.csv   # Sample assembly points & capacities
│       ├── hazard_zones.geojson  # Sample flood & landslide polygons
│       ├── sample_road_network.graphml
│       ├── sample_gnss_positions.csv
│       └── sample_station.rnx    # Sample RINEX 3.04 observation file
├── src/
│   ├── data_loader.py            # CSV loading & plain-language validation
│   ├── hazard.py                 # Exposure classification & Folium map builder
│   ├── road_network.py           # GraphML / OSMnx loader & hazard edge removal
│   ├── route_planner.py          # Shortest safe path & alternative assembly fallback
│   ├── drill_planner.py          # Printable drill checklist generator
│   ├── tracker_db.py             # SQLite preparedness tracker
│   ├── gnss_cors.py              # RINEX metadata & displacement rate calculator
│   └── summary.py                # One-page principal summary generator
└── tests/                        # Offline pytest suite (13 tests)
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python -m streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

### 3. Run Offline Tests
All unit tests run completely offline using the synthetic datasets in `data/sample/`:
```bash
python -m pytest -v
```

## Note on Raw RINEX Processing

Reading RINEX headers (`sample_station.rnx`) provides station metadata, approximate XYZ position, and observation span. Computing millimeter-level daily coordinates from raw RINEX observations requires a dedicated GNSS processing engine (such as **RTKLIB**). This MVP uses precomputed daily coordinate time series (`sample_gnss_positions.csv`) to calculate displacement rates and demonstrate threshold-based alerting.

## 3-Minute Demo Walkthrough

1. **Overview & Hazard Map (45s):** Review the top KPI cards and interactive map showing Narasaraopet schools colored by Low/Medium/High exposure.
2. **Evacuation Route Planner (45s):** Select a school to view its shortest safe walking route avoiding hazard zones, distance, and estimated walking time.
3. **CORS & Ground Movement (45s):** Inspect RINEX station metadata, adjust the displacement threshold slider to flag `CORS_B`, and review school location confidence notes.
4. **Drill, Tracker & Summary (45s):** Update a readiness task in the SQLite tracker and download the 1-page Principal Summary.
