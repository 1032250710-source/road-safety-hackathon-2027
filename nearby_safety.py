
from math import radians, sin, cos, sqrt, atan2


def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distance = earth_radius * c

    return round(distance, 2)

import pandas as pd


def find_nearby_reports(reports, user_lat, user_lon, radius=5):

    if reports.empty:
        return pd.DataFrame()

    nearby = reports.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    nearby = nearby[
        nearby["latitude"].between(-90, 90)
        & nearby["longitude"].between(-180, 180)
    ]

    nearby["distance_km"] = nearby.apply(
        lambda report: calculate_distance(
            user_lat,
            user_lon,
            report["latitude"],
            report["longitude"]
        ),
        axis=1
    )

    nearby = nearby[
        nearby["distance_km"] <= radius
    ]

    nearby = nearby.sort_values("distance_km")

    return nearby

