
import pandas as pd


def detect_hotspots(reports):

    if reports.empty:
        return pd.DataFrame()

    # Create a working copy
    data = reports.copy()

    # Standardize location names
    data["location_key"] = (
        data["location"]
        .astype(str)
        .str.strip()
        .str.casefold()
        .str.replace(r"\s+", " ", regex=True)
    )

    # Group reports by standardized location
    hotspots = (
        data.groupby("location_key")
        .agg(
            location=("location", "first"),
            total_reports=("id", "count"),
            average_risk=("risk_score", "mean"),
            high_priority_reports=(
                "priority",
                lambda values: (values == "High").sum()
            )
        )
        .reset_index(drop=True)
    )

    # Round average risk score
    hotspots["average_risk"] = (
        hotspots["average_risk"].round(1)
    )

    # Show frequently reported locations first
    hotspots = hotspots.sort_values(
        by=["total_reports", "average_risk"],
        ascending=[False, False]
    )

    return hotspots

