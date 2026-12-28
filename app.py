from pathlib import Path
import folium
import streamlit as st
from streamlit_folium import st_folium
from src.data_loader import load_schools, load_assembly_points
from src.hazard import load_hazard_zones, add_exposure_column, build_exposure_map
from src.road_network import load_road_network, remove_hazard_edges
from src.route_planner import compute_safe_route
from src.drill_planner import generate_drill_checklist
from src.tracker_db import init_db, get_school_tasks, update_task_status
from src.gnss_cors import read_rinex_metadata, compute_displacement_rates, location_confidence_note
from src.summary import build_principal_summary

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "data" / "sample"
DB_PATH = BASE_DIR / "data" / "preparedness.db"
init_db(DB_PATH)

st.set_page_config(page_title="SafeSchool CORS", layout="wide")
st.title("SafeSchool CORS")
st.caption("Demonstration only — not an official hazard assessment or evacuation plan.")

schools_df, school_errors = load_schools(SAMPLE_DIR / "schools.csv")
assembly_df, assembly_errors = load_assembly_points(SAMPLE_DIR / "assembly_points.csv")
zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
schools_df = add_exposure_column(schools_df, zones)

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "Hazard Exposure Map",
    "Evacuation Route Planner",
    "Drill Checklist",
    "Preparedness Tracker",
    "CORS & Ground Movement",
    "Principal Summary",
    "School Registry",
    "Assembly Points",
])

with tab1:
    st.subheader("School Hazard Exposure Map (Demonstration Only)")
    st.markdown("**Legend:** 🟢 Low Exposure | 🟠 Medium Exposure | 🔴 High Exposure | 🔵 Assembly Point | 🟥 Hazard Zone")
    m = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
    st_folium(m, width=1000, height=500, returned_objects=[])

with tab2:
    st.subheader("Evacuation Route Planner (Demonstration Only)")
    selected_name = st.selectbox("Select a school", schools_df["name"].tolist())
    school_row = schools_df[schools_df["name"] == selected_name].iloc[0]

    G = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
    G_safe = remove_hazard_edges(G, zones)
    route = compute_safe_route(G_safe, school_row, assembly_df)

    if route["status"] == "ok":
        st.success(route["message"])
    elif route["status"] == "rerouted":
        st.warning(route["message"])
    else:
        st.error(route["message"])

    if route["coords"]:
        col1, col2 = st.columns(2)
        col1.metric("Distance", f"{route['distance_m']} m")
        col2.metric("Est. Walking Time", f"{route['walking_time_min']} min")

        rmap = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
        folium.PolyLine(route["coords"], color="blue", weight=5, opacity=0.85, tooltip="Safe Route (Demo)").add_to(rmap)
        st_folium(rmap, width=1000, height=450, returned_objects=[])

with tab3:
    st.subheader("Printable Drill Checklist (Demonstration Only)")
    drill_school_name = st.selectbox("Select school for drill", schools_df["name"].tolist(), key="drill_school")
    drill_row = schools_df[schools_df["name"] == drill_school_name].iloc[0]
    G_drill = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
    G_drill_safe = remove_hazard_edges(G_drill, zones)
    drill_route = compute_safe_route(G_drill_safe, drill_row, assembly_df)
    checklist_txt = generate_drill_checklist(drill_row, drill_route)
    st.text(checklist_txt)
    st.download_button(
        "Download Checklist (.txt)",
        data=checklist_txt,
        file_name=f"{drill_row['school_id']}_drill_checklist.txt",
        mime="text/plain",
    )

with tab4:
    st.subheader("Preparedness Tracker")
    trk_school_name = st.selectbox("Select school to track", schools_df["name"].tolist(), key="trk_school")
    trk_id = schools_df[schools_df["name"] == trk_school_name].iloc[0]["school_id"]
    tasks_df = get_school_tasks(DB_PATH, trk_id)
    st.dataframe(tasks_df, use_container_width=True)

    col_a, col_b, col_c = st.columns([2, 1, 1])
    sel_item = col_a.selectbox("Task", tasks_df["item_name"].tolist())
    sel_status = col_b.selectbox("New Status", ["Pending", "In Progress", "Done"])
    if col_c.button("Update Task"):
        update_task_status(DB_PATH, trk_id, sel_item, sel_status)
        st.success(f"Updated '{sel_item}' to '{sel_status}'.")
        st.rerun()

with tab5:
    st.subheader("CORS Station Metadata & Ground Movement (Demonstration Only)")
    meta = read_rinex_metadata(SAMPLE_DIR / "sample_station.rnx")
    st.write(f"**RINEX Station:** `{meta['station_name']}` | **Approx XYZ:** `{meta['approx_xyz']}`")
    st.write(f"**Observation Span:** `{meta['obs_start']}` to `{meta['obs_end']}`")

    threshold = st.slider("Displacement Alert Threshold (mm/day)", 0.5, 10.0, 2.0, 0.5)
    cors_df = compute_displacement_rates(SAMPLE_DIR / "sample_gnss_positions.csv", threshold)
    st.dataframe(cors_df, use_container_width=True)

    cmap = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
    for _, crow in cors_df.iterrows():
        c_color = "darkred" if crow["flagged"] else "cadetblue"
        folium.Marker(
            location=[crow["latitude"], crow["longitude"]],
            popup=f"CORS {crow['station_id']}<br>Rate: {crow['rate_mm_per_day']} mm/day",
            tooltip=f"CORS {crow['station_id']} ({'FLAGGED' if crow['flagged'] else 'Normal'})",
            icon=folium.Icon(color=c_color, icon="signal", prefix="fa"),
        ).add_to(cmap)
    st_folium(cmap, width=1000, height=400, returned_objects=[])

    st.subheader("School Location Confidence")
    conf_df = schools_df[["school_id", "name"]].copy()
    conf_df["location_confidence"] = [location_confidence_note(r) for _, r in schools_df.iterrows()]
    st.dataframe(conf_df, use_container_width=True)

with tab6:
    st.subheader("One-Page Principal Summary (Demonstration Only)")
    sum_school_name = st.selectbox("Select school for summary", schools_df["name"].tolist(), key="sum_school")
    sum_row = schools_df[schools_df["name"] == sum_school_name].iloc[0]
    G_sum = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
    G_sum_safe = remove_hazard_edges(G_sum, zones)
    sum_route = compute_safe_route(G_sum_safe, sum_row, assembly_df)
    sum_tasks = get_school_tasks(DB_PATH, sum_row["school_id"])
    sum_cors_df = compute_displacement_rates(SAMPLE_DIR / "sample_gnss_positions.csv", 2.0)
    flagged_list = sum_cors_df[sum_cors_df["flagged"]]["station_id"].tolist()
    summary_txt = build_principal_summary(
        sum_row, sum_route, sum_tasks, location_confidence_note(sum_row), flagged_list
    )
    st.text(summary_txt)
    st.download_button(
        "Download 1-Page Summary (.txt)",
        data=summary_txt,
        file_name=f"{sum_row['school_id']}_summary.txt",
        mime="text/plain",
    )

with tab7:
    st.subheader("Registered Schools")
    if not school_errors.empty:
        st.error("Some school rows have issues:")
        st.dataframe(school_errors, use_container_width=True)
    st.data_editor(schools_df, num_rows="dynamic", use_container_width=True)

with tab8:
    st.subheader("Assembly Points")
    if not assembly_errors.empty:
        st.error("Some assembly point rows have issues:")
        st.dataframe(assembly_errors, use_container_width=True)
    st.dataframe(assembly_df, use_container_width=True)
