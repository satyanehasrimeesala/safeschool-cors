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

st.set_page_config(
    page_title="SafeSchool CORS | Palnadu District",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle professional styling
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .demo-banner {
        background: #fff8e1; border-left: 4px solid #f59e0b;
        padding: 0.65rem 1rem; border-radius: 6px; margin-bottom: 1rem;
        font-size: 0.9rem; color: #78350f;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

schools_df, school_errors = load_schools(SAMPLE_DIR / "schools.csv")
assembly_df, assembly_errors = load_assembly_points(SAMPLE_DIR / "assembly_points.csv")
zones = load_hazard_zones(SAMPLE_DIR / "hazard_zones.geojson")
schools_df = add_exposure_column(schools_df, zones)
cors_df = compute_displacement_rates(SAMPLE_DIR / "sample_gnss_positions.csv", 2.0)

# Sidebar Navigation & Context
with st.sidebar:
    st.title("🏫 SafeSchool CORS")
    st.caption("Narasaraopet, Palnadu District, AP")
    page = st.radio(
        "Navigation",
        [
            "Overview & Hazard Map",
            "Evacuation Route Planner",
            "CORS & Ground Movement",
            "Drill & Preparedness",
            "Principal Summary",
            "Data Registry",
        ],
    )
    st.divider()
    st.info("All hazard levels, routes, and CORS alerts are for **demonstration only**.")

# Top KPI Bar
st.markdown(
    '<div class="demo-banner"><strong>Demonstration Mode:</strong> '
    'Showing synthetic hazard zones & sample CORS data for Narasaraopet, Palnadu District. '
    'Not an official hazard assessment.</div>',
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Registered Schools", len(schools_df))
k2.metric("High Exposure (Demo)", int((schools_df["exposure"] == "High").sum()))
k3.metric("Assembly Points", len(assembly_df))
k4.metric("Flagged CORS Stations", int(cors_df["flagged"].sum()))
st.divider()

if page == "Overview & Hazard Map":
    st.subheader("School Hazard Exposure Map — Narasaraopet")
    st.markdown("**Legend:** 🟢 Low Exposure | 🟠 Medium Exposure | 🔴 High Exposure | 🔵 Assembly Point | 🟥 Hazard Zone")
    m = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
    st_folium(m, width=1100, height=520, returned_objects=[])

elif page == "Evacuation Route Planner":
    st.subheader("Safe Evacuation Route Planner")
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
        c1, c2, c3 = st.columns(3)
        c1.metric("Target Assembly Point", route["assembly_name"])
        c2.metric("Distance", f"{route['distance_m']} m")
        c3.metric("Est. Walking Time", f"{route['walking_time_min']} min")

        rmap = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
        folium.PolyLine(route["coords"], color="#1d4ed8", weight=5, opacity=0.9, tooltip="Safe Route (Demo)").add_to(rmap)
        st_folium(rmap, width=1100, height=460, returned_objects=[])

elif page == "CORS & Ground Movement":
    st.subheader("CORS Station Metadata & Ground Movement")
    meta = read_rinex_metadata(SAMPLE_DIR / "sample_station.rnx")
    c1, c2, c3 = st.columns(3)
    c1.metric("RINEX Station", meta["station_name"])
    c2.metric("Obs Start", str(meta["obs_start"])[:19])
    c3.metric("Obs End", str(meta["obs_end"])[:19])

    threshold = st.slider("Displacement Alert Threshold (mm/day)", 0.5, 10.0, 2.0, 0.5)
    cors_live = compute_displacement_rates(SAMPLE_DIR / "sample_gnss_positions.csv", threshold)
    st.dataframe(cors_live, use_container_width=True)

    cmap = build_exposure_map(schools_df, assembly_df, SAMPLE_DIR / "hazard_zones.geojson")
    for _, crow in cors_live.iterrows():
        c_color = "darkred" if crow["flagged"] else "cadetblue"
        folium.Marker(
            location=[crow["latitude"], crow["longitude"]],
            popup=f"CORS {crow['station_id']}<br>Rate: {crow['rate_mm_per_day']} mm/day",
            tooltip=f"CORS {crow['station_id']} ({'FLAGGED' if crow['flagged'] else 'Normal'})",
            icon=folium.Icon(color=c_color, icon="signal", prefix="fa"),
        ).add_to(cmap)
    st_folium(cmap, width=1100, height=420, returned_objects=[])

    st.subheader("School Location Confidence")
    conf_df = schools_df[["school_id", "name"]].copy()
    conf_df["location_confidence"] = [location_confidence_note(r) for _, r in schools_df.iterrows()]
    st.dataframe(conf_df, use_container_width=True)

elif page == "Drill & Preparedness":
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("Printable Drill Checklist")
        drill_name = st.selectbox("Select school", schools_df["name"].tolist(), key="drill_school")
        drill_row = schools_df[schools_df["name"] == drill_name].iloc[0]
        G_d = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
        drill_route = compute_safe_route(remove_hazard_edges(G_d, zones), drill_row, assembly_df)
        checklist_txt = generate_drill_checklist(drill_row, drill_route)
        st.text_area("Checklist Preview", checklist_txt, height=340)
        st.download_button(
            "Download Checklist (.txt)",
            data=checklist_txt,
            file_name=f"{drill_row['school_id']}_drill_checklist.txt",
            mime="text/plain",
        )

    with col_right:
        st.subheader("Preparedness Tracker")
        trk_name = st.selectbox("Select school to track", schools_df["name"].tolist(), key="trk_school")
        trk_id = schools_df[schools_df["name"] == trk_name].iloc[0]["school_id"]
        tasks_df = get_school_tasks(DB_PATH, trk_id)
        st.dataframe(tasks_df, use_container_width=True)

        sel_item = st.selectbox("Task", tasks_df["item_name"].tolist())
        sel_status = st.selectbox("New Status", ["Pending", "In Progress", "Done"])
        if st.button("Update Task"):
            update_task_status(DB_PATH, trk_id, sel_item, sel_status)
            st.success(f"Updated '{sel_item}' to '{sel_status}'.")
            st.rerun()

elif page == "Principal Summary":
    st.subheader("One-Page Principal Summary")
    sum_name = st.selectbox("Select school", schools_df["name"].tolist(), key="sum_school")
    sum_row = schools_df[schools_df["name"] == sum_name].iloc[0]
    G_s = load_road_network(SAMPLE_DIR / "sample_road_network.graphml")
    sum_route = compute_safe_route(remove_hazard_edges(G_s, zones), sum_row, assembly_df)
    sum_tasks = get_school_tasks(DB_PATH, sum_row["school_id"])
    flagged_list = cors_df[cors_df["flagged"]]["station_id"].tolist()
    summary_txt = build_principal_summary(
        sum_row, sum_route, sum_tasks, location_confidence_note(sum_row), flagged_list
    )
    st.text_area("Summary Preview", summary_txt, height=340)
    st.download_button(
        "Download 1-Page Summary (.txt)",
        data=summary_txt,
        file_name=f"{sum_row['school_id']}_summary.txt",
        mime="text/plain",
    )

elif page == "Data Registry":
    st.subheader("Registered Schools (Palnadu District)")
    if not school_errors.empty:
        st.error("Some school rows have issues:")
        st.dataframe(school_errors, use_container_width=True)
    st.data_editor(schools_df, num_rows="dynamic", use_container_width=True)

    st.subheader("Assembly Points")
    if not assembly_errors.empty:
        st.error("Some assembly point rows have issues:")
        st.dataframe(assembly_errors, use_container_width=True)
    st.dataframe(assembly_df, use_container_width=True)
