
import streamlit as st

st.set_page_config(
    page_title="SafeCross",
    page_icon="🚸",
    layout="wide"
)

st.title("🚸 SafeCross")
st.subheader("Smart Pedestrian Crossing Safety System")

st.write(
    "Identify unsafe pedestrian crossings, "
    "calculate risk priorities, and recommend improvements."
)

st.divider()

st.header("Report an Unsafe Crossing")

with st.form("hazard_report"):

    location = st.text_input("Enter crossing location")

    hazard = st.selectbox(
        "Select the crossing problem",
        [
            "Faded zebra crossing",
            "Poor street lighting",
            "Heavy traffic",
            "Missing pedestrian signs",
            "Other"
        ]
    )

    traffic = st.selectbox(
        "Traffic conditions",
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

    submitted = st.form_submit_button("Calculate Risk Score")

if submitted:

    if location.strip():

        # Calculate risk score
        score = 0

        if traffic == "Low":
            score += 5
        elif traffic == "Medium":
            score += 15
        else:
            score += 30

        if lighting == "Poor":
            score += 20

        if hazard == "Faded zebra crossing":
            score += 25
        elif hazard == "Missing pedestrian signs":
            score += 15
        elif hazard == "Heavy traffic":
            score += 20

        if near_miss == "One or two":
            score += 12
        elif near_miss == "Several":
            score += 25

        st.success("Report submitted successfully!")

        st.subheader("Crossing Risk Assessment")

        st.metric("Risk Priority Score", f"{score}/100")

        if score >= 60:
            st.error("High priority: Needs attention.")
        elif score >= 30:
            st.warning("Medium priority: Review recommended.")
        else:
            st.success("Lower priority: Continue monitoring.")

        st.write("### Recommended Improvements")

        if lighting == "Poor":
            st.write("- Improve street lighting.")

        if hazard == "Faded zebra crossing":
            st.write("- Repaint pedestrian crossing markings.")

        if hazard == "Missing pedestrian signs":
            st.write("- Install pedestrian warning signs.")

        if traffic == "High":
            st.write("- Review traffic-calming measures.")

        if near_miss != "None":
            st.write("- Investigate reported near-miss incidents.")

    else:
        st.error("Please enter a crossing location.")
