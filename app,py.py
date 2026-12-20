
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from hotspot import detect_hotspots
from safecross_map import show_safecross_map

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="SafeCross",
    page_icon="🚸",
    layout="wide"
)

# ---------------- DATABASE ----------------

conn = sqlite3.connect("safecross.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT,
    hazard TEXT,
    traffic TEXT,
    lighting TEXT,
    near_miss TEXT,
    ramp TEXT,
    tactile TEXT,
    signal TEXT,
    vulnerable_area TEXT,
    risk_score INTEGER,
    priority TEXT,
    status TEXT DEFAULT 'Submitted',
    created_at TEXT
)
""")

conn.commit()

# ---------------- HEADER ----------------

st.title("🚸 SafeCross")
st.subheader("Smart Pedestrian and Two-Wheeler Safety System")

st.write(
    "Helping communities identify unsafe road locations, "
    "prioritize improvements and prepare reports for road-safety authorities."
)

st.divider()

# ---------------- RISK CALCULATOR ----------------

def calculate_risk(traffic, lighting, hazard, near_miss):

    score = 0

    traffic_points = {
        "Low": 5,
        "Medium": 15,
        "High": 30
    }

    hazard_points = {
        "Faded zebra crossing": 25,
        "Poor street lighting": 20,
        "Heavy traffic": 20,
        "Missing pedestrian signs": 15,
        "Other": 0
    }

    near_miss_points = {
        "None": 0,
        "One or two": 12,
        "Several": 25
    }

    score += traffic_points[traffic]
    score += hazard_points[hazard]
    score += near_miss_points[near_miss]

    if lighting == "Poor":
        score += 20

    score = min(score, 100)

    if score >= 60:
        priority = "High"
    elif score >= 30:
        priority = "Medium"
    else:
        priority = "Low"

    return score, priority


# ---------------- REPORT FORM ----------------

st.header("📝 Report an Unsafe Road Location")

with st.form("report_form"):

    location = st.text_input(
        "Location or nearby landmark",
        placeholder="Example: Near ABC School"
    )

    hazard = st.selectbox(
        "Main road-safety problem",
        [
            "Faded zebra crossing",
            "Poor street lighting",
            "Heavy traffic",
            "Missing pedestrian signs",
            "Other"
        ]
    )

    traffic = st.selectbox(
        "Traffic level",
        ["Low", "Medium", "High"]
    )

    lighting = st.selectbox(
        "Street lighting",
        ["Good", "Poor"]
    )

    near_miss = st.selectbox(
        "Reported near-miss incidents",
        ["None", "One or two", "Several"]
    )

    st.subheader("♿ Inclusive Accessibility Audit")

    ramp = st.selectbox(
        "Is a wheelchair-accessible ramp available?",
        ["Yes", "No", "Unknown"]
    )

    tactile = st.selectbox(
        "Is tactile paving available?",
        ["Yes", "No", "Unknown"]
    )

    signal = st.selectbox(
        "Is a pedestrian signal available?",
        ["Yes", "No", "Unknown"]
    )

    vulnerable_area = st.selectbox(
        "Is the crossing near a school or hospital?",
        ["Yes", "No", "Unknown"]
    )
    latitude = st.number_input("Latitude", format="%.6f")

    longitude = st.number_input("Longitude", format="%.6f")
    submitted = st.form_submit_button(
        "Submit Safety Report"
    )

    if submitted:

        if not location.strip():
            st.error("Please enter a location.")
        else:

            score, priority = calculate_risk(
                traffic, lighting, hazard, near_miss
            )

            conn.execute("""
                INSERT INTO reports (
                    location, hazard, traffic, lighting,
                    near_miss, ramp, tactile, signal,
                    vulnerable_area, risk_score, priority,
                    status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                location.strip(), hazard, traffic, lighting,
                near_miss, ramp, tactile, signal,
                vulnerable_area, score, priority,
                "Submitted",
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))

            conn.commit()

            st.success("Your safety report has been saved!")

            st.metric("Prototype Risk Score", f"{score}/100")
            st.write(f"Priority: **{priority}**")

            if priority == "High":
                st.warning(
                    "High-priority report identified. "
                    "An authority-ready alert can now be prepared below."
                )


# ---------------- DASHBOARD ----------------

st.divider()
st.header("📊 SafeCross Safety Dashboard")

reports = pd.read_sql_query(
    "SELECT * FROM reports ORDER BY risk_score DESC",
    conn
)

if not reports.empty:

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Reports", len(reports))

    col2.metric(
        "High Priority Reports",
        int((reports["priority"] == "High").sum())
    )

    col3.metric(
        "Average Risk Score",
        round(reports["risk_score"].mean(), 1)
    )

    st.subheader("All Reported Locations")

    st.dataframe(
        reports[
            ["id", "location", "hazard", "risk_score",
             "priority", "status", "created_at"]
        ],
        use_container_width=True
    )

    # ---------------- AUTHORITY ALERT ----------------

    st.divider()
    st.header("📨 Authority Alert System")

    high_reports = reports[reports["priority"] == "High"]

    if not high_reports.empty:

        selected_id = st.selectbox(
            "Select a high-priority report",
            high_reports["id"].tolist()
        )

        selected = reports[
            reports["id"] == selected_id
        ].iloc[0]

        accessibility_gaps = []

        if selected["ramp"] == "No":
            accessibility_gaps.append("Wheelchair ramp unavailable")

        if selected["tactile"] == "No":
            accessibility_gaps.append("Tactile paving unavailable")

        if selected["signal"] == "No":
            accessibility_gaps.append("Pedestrian signal unavailable")

        if selected["vulnerable_area"] == "Yes":
            accessibility_gaps.append("Near a school or hospital")

        alert_text = f"""
SAFE CROSS - ROAD SAFETY PRIORITY REPORT

Report ID: {selected['id']}
Location: {selected['location']}

Priority: {selected['priority']}
Prototype Risk Score: {selected['risk_score']}/100

Main Hazard: {selected['hazard']}
Traffic Level: {selected['traffic']}
Street Lighting: {selected['lighting']}
Reported Near-Misses: {selected['near_miss']}

Accessibility observations:
{chr(10).join(accessibility_gaps) if accessibility_gaps else "No recorded accessibility gaps."}

Suggested action:
Please arrange an inspection of this location and assess
appropriate pedestrian and two-wheeler safety improvements.

Note: This is a citizen-submitted prototype report.
The score is illustrative and is not a validated accident prediction.
"""

        st.text_area(
            "Authority-ready report",
            alert_text,
            height=300
        )

        st.download_button(
            "Download Authority Report",
            data=alert_text,
            file_name=f"SafeCross_Report_{selected['id']}.txt",
            mime="text/plain"
        )

        st.info(
            "This prototype prepares reports for submission. "
            "It does not automatically contact government officials."
        )

    else:
        st.info("No high-priority reports have been recorded yet.")

    # ---------------- ACTION TRACKER ----------------

    st.divider()
    st.header("📍 Community Action Tracker")

    selected_status_id = st.selectbox(
        "Choose report ID to update",
        reports["id"].tolist(),
        key="status_report"
    )

    new_status = st.selectbox(
        "Update report status",
        [
            "Submitted",
            "Under Review",
            "Action Recommended",
            "Resolved"
        ]
    )

    if st.button("Update Report Status"):

        conn.execute(
            "UPDATE reports SET status = ? WHERE id = ?",
            (new_status, selected_status_id)
        )

        conn.commit()

        st.success("Report status updated!")
        st.rerun()

else:
    st.info(
        "No reports yet. Submit your first road-safety report above."
    )

st.divider()

# ---------------- HOTSPOT INTELLIGENCE ----------------

st.divider()
st.header("🗺️ Road Safety Hotspot Intelligence")

st.write(
    "Identify locations receiving repeated road-safety reports "
    "and help prioritize them for inspection."
)

hotspots = detect_hotspots(reports)

if not hotspots.empty:

    st.subheader("Frequently Reported Locations")

    st.dataframe(
        hotspots,
        use_container_width=True
    )

    st.subheader("Hotspot Report Frequency")

    chart_data = hotspots.set_index("location")["total_reports"]

    st.bar_chart(chart_data)

    st.subheader("Priority Insights")

    for _, hotspot in hotspots.iterrows():

        st.write(f"📍 **{hotspot['location']}**")

        st.write(
            f"Total reports: {hotspot['total_reports']}"
        )

        st.write(
            f"Average risk score: {hotspot['average_risk']}/100"
        )

        st.write(
            f"High-priority reports: "
            f"{hotspot['high_priority_reports']}"
        )

        st.divider()


    

# ---------------- HOTSPOT INTELLIGENCE ----------------

st.divider()
st.header("🗺️ Road Safety Hotspot Intelligence")

st.write(
    "Identify locations receiving repeated road-safety reports "
    "and help prioritize them for inspection."
)

hotspots = detect_hotspots(reports)

if not hotspots.empty:

    st.subheader("Frequently Reported Locations")

    st.dataframe(
        hotspots,
        use_container_width=True
    )

    st.subheader("Hotspot Report Frequency")

    chart_data = hotspots.set_index("location")["total_reports"]

    st.bar_chart(chart_data)

    st.subheader("Priority Insights")

    for _, hotspot in hotspots.iterrows():

        st.write(f"📍 **{hotspot['location']}**")

        st.write(
            f"Total reports: {hotspot['total_reports']}"
        )

        st.write(
            f"Average risk score: {hotspot['average_risk']}/100"
        )

        st.write(
            f"High-priority reports: "
            f"{hotspot['high_priority_reports']}"
        )

        st.divider()

else:
    st.info(
        "No hotspot data available yet. "
        "Submit road-safety reports to identify recurring locations."
    )
# ---------------- SAFECROSS MAP ----------------

st.divider()

st.header("🗺️ Road Safety Location Map")

show_safecross_map(reports)
st.caption(
    "SafeCross | Road Safety Hackathon 2027 | "
    "Prototype demonstration"
)
