
import folium
import streamlit as st
import pandas as pd
from streamlit_folium import st_folium


def show_safecross_map(reports):

    st.subheader("📍 SafeCross Safety Map")

    if reports.empty:
        st.info("No reports available yet.")
        return

    # Keep reports with valid geographical coordinates
    mapped_reports = reports.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    mapped_reports = mapped_reports[
        mapped_reports["latitude"].between(-90, 90)
        & mapped_reports["longitude"].between(-180, 180)
    ]

    if mapped_reports.empty:
        st.info(
            "No reports with valid coordinates are available yet."
        )
        return

    # Center the map around the submitted report locations
    center_lat = mapped_reports["latitude"].mean()
    center_lon = mapped_reports["longitude"].mean()

    road_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=13
    )

    # Add one marker for every report with valid coordinates
    for _, report in mapped_reports.iterrows():

        priority = report["priority"]

        if priority == "High":
            color = "red"
        elif priority == "Medium":
            color = "orange"
        else:
            color = "green"

        popup_text = (
            f"Location: {report['location']}<br>"
            f"Risk Score: {report['risk_score']}<br>"
            f"Priority: {priority}"
        )

        folium.Marker(
            location=[
                report["latitude"],
                report["longitude"]
            ],
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=report["location"],
            icon=folium.Icon(color=color)
        ).add_to(road_map)

    st_folium(
    road_map,
    width=900,
    height=500,
    key="safecross_map_unique"
)