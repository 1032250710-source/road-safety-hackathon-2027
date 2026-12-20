
# Road Safety Hackathon 2027

## About
This is my project for the IIT Madras Road Safety Hackathon 2027.
# SafeCross – Smart Road Safety and Pedestrian Protection System

## 1. Theme and Problem Definition

**Theme:** Theme 2 – Protecting Two-Wheeler Riders and Pedestrians.

Pedestrians and two-wheeler riders are vulnerable to unsafe road conditions such as poorly lit roads, unsafe pedestrian crossings, heavy traffic and inadequate pedestrian infrastructure. There is a need for a simple platform through which these concerns can be reported, organized and highlighted for further attention.

## 2. Road Users and Locations

The primary road users considered in this project are pedestrians and two-wheeler riders.

The project focuses on urban roads, pedestrian crossings, busy intersections and areas near schools and hospitals, where road safety concerns may arise due to traffic conditions, poor lighting or inadequate pedestrian facilities.

## 3. Proposed Solution

SafeCross is a community-driven road safety monitoring platform that allows citizens to report potentially unsafe road conditions.

It processes submitted reports using a rule-based risk assessment mechanism, displays reported locations on an interactive map and helps identify locations with repeated safety concerns.

The platform is intended to support road safety awareness and help prioritize locations for further investigation.

## 4. Novelty and How It Works

The main idea behind SafeCross is to combine community reporting, risk prioritization and geographical visualization in one platform.

The working process is:

1. Citizens submit road safety reports with location and hazard information.
2. The application processes the submitted information.
3. A rule-based mechanism calculates a risk score and assigns a priority category.
4. Reports are stored in an SQLite database.
5. An interactive map displays reports with valid geographical coordinates.
6. Hotspot identification groups repeated reports associated with the same location.
7. Nearby risk calculations identify reported hazards within a specified distance.
8. Structured reports can be generated for sharing with relevant authorities.

## 5. Technology and System Architecture

The project uses an integrated Python-based application architecture.

**Technologies used:**

- Python – Application logic and processing.
- Streamlit – Web application interface.
- SQLite – Database storage.
- Pandas – Data processing.
- Folium – Interactive geographical maps.
- Streamlit-Folium – Map integration.
- Streamlit-JS-Eval – Browser-based location detection.
- HTML and CSS – Visual styling and background animation.
- GitHub – Source code management.
- Streamlit Community Cloud – Deployment.

## 6. Road Safety Impact and Evidence

The intended impact of SafeCross is to improve the visibility of potentially unsafe road locations and support better prioritization of reported safety concerns.

The prototype can be evaluated using:

- Number of submitted safety reports.
- Number of high-priority reports.
- Distribution of reports across locations.
- Number of repeated reports associated with the same location.
- Number of reports displayed successfully on the geographical map.

The current prototype uses community-submitted information and a rule-based risk scoring approach. Its scores are preliminary assessments, not validated accident predictions. The project does not claim to use verified accident datasets or trained machine learning models.

## 7. Feasibility, Setup and Requirements

SafeCross is a software-based prototype and does not require dedicated hardware.

**Software requirements:**
- Python 3
- pip
- Streamlit
- Pandas
- Folium
- Streamlit-Folium
- Streamlit-JS-Eval

**Steps to run locally:**

1. Clone or download the GitHub repository.
2. Open the project folder in VS Code.
3. Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Start the application:

```bash
python -m streamlit run app.py
```

5. Open the local URL provided by Streamlit in your browser.

The prototype uses SQLite for local report storage. Deployment and hosting costs depend on the hosting service and its usage limits. The prototype does not require a dedicated hardware setup.

## 8. Results, Demo and Team

**Results:**

The working prototype demonstrates citizen safety reporting, rule-based risk scoring, dashboard visualization, geographical mapping, hotspot identification, nearby safety calculations and structured report generation.

The system depends on the information submitted by users and the availability of valid geographical coordinates. Its results are intended for preliminary awareness and require further verification before real-world road safety decisions.

**Live application:**

https://road-safety-hackathon-2027-u4awkryrz2bfzfrpa4oq9q.streamlit.app/#safe-cross-safety-map

**GitHub repository:**

https://github.com/1032250710-source/road-safety-hackathon-2027

**Demo video:**

https://drive.google.com/file/d/1K_5WDvjY3dNcr3SOoLRInkZ-TXZFP6EP/view?usp=drive_link

**Pitch deck:**

https://drive.google.com/file/d/1r1IqTgNc224Mwj1zn0mwY1miZVpBEFoC/view?usp=drive_link

**Team:**

Individual project.

**Development:**

The project was developed independently, including the application interface, Python logic, database integration, geographical visualization and deployment.
