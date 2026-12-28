# SafeSchool CORS

**Theme:** CORS of Everyday Solutions — Disaster Preparedness for Schools  
**Goal:** Help school principals, teachers, and district disaster-management officers see which schools are exposed to natural hazards, plan safe evacuation routes to assembly points, run drills, and track preparedness tasks using CORS-referenced location and ground-movement data.

> **Disclaimer:** All hazard levels, routes, and outputs are for **demonstration only**, not an official hazard assessment or evacuation plan.

## Setup
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

Run offline tests:
```bash
python -m pytest -v
```

## Note on Raw RINEX Processing
Reading RINEX metadata (`sample_station.rnx`) gives station name, approximate position, and observation span. Computing daily coordinates from raw RINEX observations requires a dedicated GNSS processing tool (such as RTKLIB). This demo uses precomputed daily coordinate time series (`sample_gnss_positions.csv`) to calculate displacement rates.

## 3-Minute Demo Script
1. **Hazard Exposure Map (45s):** Open the map, point out the legend, and show how schools are colored Low / Medium / High relative to flood and landslide zones.
2. **Evacuation Route Planner (45s):** Pick a school, show the shortest safe walking route avoiding hazard zones, distance, and walking time (or automatic fallback to the nearest safe assembly point).
3. **CORS & Ground Movement (45s):** Show the RINEX station metadata, adjust the displacement threshold slider to flag `CORS_B`, and highlight the school location confidence notes.
4. **Drill Checklist, Tracker & Summary (45s):** Update a readiness task in the SQLite tracker, then download the 1-page Principal Summary.
