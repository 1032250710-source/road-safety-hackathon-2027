
import streamlit as st
import sqlite3
import pandas as pd
import base64
from pathlib import Path
from datetime import datetime

from hotspot import detect_hotspots
from safecross_map import show_safecross_map
from streamlit_js_eval import get_geolocation
from nearby_safety import find_nearby_reports


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="SafeCross",
    page_icon="🚸",
    layout="wide"
)



# ---------------- ANIMATED SMART CITY BACKGROUND ----------------


gif_path = Path(__file__).parent / "safecross_animated_background.gif"

st.write("GIF path:", repr(str(gif_path)))
st.write("Path exists:", gif_path.exists())
st.write("Is file:", gif_path.is_file())
st.write("Is directory:", gif_path.is_dir())

matching_files = [
    (repr(p.name), p.is_file(), p.is_dir())
    for p in Path(__file__).parent.iterdir()
    if "safecross_animated" in p.name.lower()
]

st.write("Matching files:", matching_files)

if gif_path.is_file():

    try:
        gif_data = base64.b64encode(
            gif_path.read_bytes()
        ).decode("utf-8")

        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image:
                    linear-gradient(
                        rgba(7, 20, 38, 0.65),
                        rgba(7, 20, 38, 0.75)
                    ),
                    url("data:image/gif;base64,{gif_data}");

                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                background-repeat: no-repeat;
            }}

            [data-testid="stHeader"] {{
                background: transparent;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

    except OSError as error:
        st.warning(f"Unable to read background GIF: {error}")

else:
    st.warning(
        "Animated background GIF was not found. "
        "Please check that the GIF is included in the deployed project."
    )

# ---------------- DATABASE ----------------

conn = sqlite3.connect(
    "safecross.db",
    check_same_thread=False
)

conn.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location TEXT,
    latitude REAL,
    longitude REAL,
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

# Upgrade older database if necessary

columns = [
    column[1]
    for column in conn.execute(
        "PRAGMA table_info(reports)"
    ).fetchall()
]

if "latitude" not in columns:
    conn.execute(
        "ALTER TABLE reports ADD COLUMN latitude REAL"
    )

if "longitude" not in columns:
    conn.execute(
        "ALTER TABLE reports ADD COLUMN longitude REAL"
    )

conn.commit()


# ---------------- HEADER ----------------

st.title("🚸 SafeCross")

st.subheader(
    "Smart Pedestrian and Two-Wheeler Safety System"
)

st.write(
    "Helping communities identify unsafe road locations, "
    "prioritize improvements and prepare reports for "
    "road-safety authorities."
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


# ---------------- LOCATION INITIALIZATION ----------------

if "latitude" not in st.session_state:
    st.session_state["latitude"] = 19.076000

if "longitude" not in st.session_state:
    st.session_state["longitude"] = 72.877700

if "geo_request" not in st.session_state:
    st.session_state["geo_request"] = 0

if "location_detected" not in st.session_state:
    st.session_state["location_detected"] = False


# ---------------- CURRENT LOCATION ----------------

st.header("📍 Current Location")

st.write(
    "Detect your browser location or enter the coordinates "
    "of the crossing manually."
)

# Button changes the component key to request a fresh location.
if st.button("📍 Use My Current Location"):

    st.session_state["geo_request"] += 1

# IMPORTANT:
# Call get_geolocation outside the button condition.
location_data = get_geolocation(
    component_key=(
        f"safecross_location_{st.session_state['geo_request']}"
    )
)

if location_data:

    if "error" in location_data:

        error_details = location_data["error"]

        st.warning(
            "Location error: "
            + error_details.get(
                "message",
                "Unable to retrieve browser location."
            )
        )

    elif "coords" in location_data:

        coords = location_data["coords"]

        st.session_state["latitude"] = coords["latitude"]
        st.session_state["longitude"] = coords["longitude"]

        st.session_state["location_detected"] = True

        st.success("Current location detected successfully!")

        st.write(
            f"Latitude: {coords['latitude']:.6f}"
        )

        st.write(
            f"Longitude: {coords['longitude']:.6f}"
        )

else:

    st.info(
        "Waiting for browser location. "
        "You can also enter coordinates manually below."
    )


# ---------------- REPORT FORM ----------------

st.divider()

st.header("📝 Report an Unsafe Road Location")

# Always initialize submitted before the form.
submitted = False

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

    st.subheader("📍 Location Details")

    latitude = st.number_input(
        "Latitude",
        min_value=-90.0,
        max_value=90.0,
        format="%.6f",
        key="latitude"
    )

    longitude = st.number_input(
        "Longitude",
        min_value=-180.0,
        max_value=180.0,
        format="%.6f",
        key="longitude"
    )

    submitted = st.form_submit_button(
        "Submit Safety Report"
    )


# ---------------- SAVE REPORT ----------------

if submitted:

    if not location.strip():

        st.error("Please enter a location.")

    else:

        score, priority = calculate_risk(
            traffic,
            lighting,
            hazard,
            near_miss
        )

        conn.execute("""
            INSERT INTO reports (
                location,
                latitude,
                longitude,
                hazard,
                traffic,
                lighting,
                near_miss,
                ramp,
                tactile,
                signal,
                vulnerable_area,
                risk_score,
                priority,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            location.strip(),
            latitude,
            longitude,
            hazard,
            traffic,
            lighting,
            near_miss,
            ramp,
            tactile,
            signal,
            vulnerable_area,
            score,
            priority,
            "Submitted",
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        conn.commit()

        st.success("Your safety report has been saved!")

        st.metric(
            "Prototype Risk Score",
            f"{score}/100"
        )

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

    col1.metric(
        "Total Reports",
        len(reports)
    )

    col2.metric(
        "High Priority Reports",
        int(
            (reports["priority"] == "High").sum()
        )
    )

    col3.metric(
        "Average Risk Score",
        round(reports["risk_score"].mean(), 1)
    )

    st.subheader("All Reported Locations")

    st.dataframe(
        reports[
            [
                "id",
                "location",
                "latitude",
                "longitude",
                "hazard",
                "risk_score",
                "priority",
                "status",
                "created_at"
            ]
        ],
        use_container_width=True
    )

    # ---------------- AUTHORITY ALERT ----------------

    st.divider()

    st.header("📨 Authority Alert System")

    high_reports = reports[
        reports["priority"] == "High"
    ]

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
            accessibility_gaps.append(
                "Wheelchair ramp unavailable"
            )

        if selected["tactile"] == "No":
            accessibility_gaps.append(
                "Tactile paving unavailable"
            )

        if selected["signal"] == "No":
            accessibility_gaps.append(
                "Pedestrian signal unavailable"
            )

        if selected["vulnerable_area"] == "Yes":
            accessibility_gaps.append(
                "Near a school or hospital"
            )

        accessibility_text = (
            "\n".join(accessibility_gaps)
            if accessibility_gaps
            else "No recorded accessibility gaps."
        )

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
{accessibility_text}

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

        st.info(
            "No high-priority reports have been recorded yet."
        )

    # ---------------- COMMUNITY ACTION TRACKER ----------------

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


# ---------------- HOTSPOT INTELLIGENCE ----------------

st.divider()

st.header("🗺️ Road Safety Hotspot Intelligence")

st.write(
    "Identify locations receiving repeated road-safety reports "
    "and help prioritize them for inspection."
)

try:

    hotspots = detect_hotspots(reports)

    if hotspots is not None and not hotspots.empty:

        st.subheader("Frequently Reported Locations")

        st.dataframe(
            hotspots,
            use_container_width=True
        )

        st.subheader("Hotspot Report Frequency")

        chart_data = hotspots.set_index(
            "location"
        )["total_reports"]

        st.bar_chart(chart_data)

        st.subheader("Priority Insights")

        for _, hotspot in hotspots.iterrows():

            st.write(
                f"📍 **{hotspot['location']}**"
            )

            st.write(
                f"Total reports: {hotspot['total_reports']}"
            )

            st.write(
                f"Average risk score: "
                f"{hotspot['average_risk']}/100"
            )

            st.write(
                f"High-priority reports: "
                f"{hotspot['high_priority_reports']}"
            )

            st.divider()

    else:

        st.info(
            "No repeated-location hotspots identified yet."
        )

except Exception as error:

    st.error(
        f"Hotspot feature error: {error}"
    )


# ---------------- SAFETY MAP ----------------

st.divider()

st.header("🗺️ Road Safety Location Map")

try:

    show_safecross_map(reports)

except Exception as error:

    st.error(
        f"Map feature error: {error}"
    )


# ---------------- NEARBY RISK AWARENESS ----------------

st.divider()

st.header("🚨 Nearby Risk Awareness")

st.write(
    "Find reported road-safety hazards near your current location."
)

if st.session_state["location_detected"]:

    user_lat = st.session_state["latitude"]
    user_lon = st.session_state["longitude"]

    try:

        nearby_reports = find_nearby_reports(
            reports,
            user_lat,
            user_lon,
            radius=5
        )

        if nearby_reports.empty:

            st.info(
                "No reported hazards found within 5 km."
            )

        else:

            st.success(
                f"{len(nearby_reports)} nearby safety reports found!"
            )

            st.dataframe(
                nearby_reports[
                    [
                        "location",
                        "hazard",
                        "risk_score",
                        "priority",
                        "distance_km"
                    ]
                ],
                use_container_width=True
            )

    except Exception as error:

        st.error(
            f"Nearby risk feature error: {error}"
        )

else:

    st.info(
        "Detect your current location above to find nearby reports. "
        "Manual coordinates can still be used when submitting reports."
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "SafeCross | Road Safety Hackathon 2027 | "
    "Prototype demonstration"
)
