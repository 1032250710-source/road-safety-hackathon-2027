
import pandas as pd


def detect_hotspots(reports):

    if reports.empty:
        return pd.DataFrame()

    hotspots = (
        reports.groupby("location")
        .agg(
            total_reports=("id", "count"),
            average_risk=("risk_score", "mean"),
            high_priority_reports=(
                "priority",
                lambda values: (values == "High").sum()
            )
        )
        .reset_index()
    )

    hotspots["average_risk"] = (
        hotspots["average_risk"].round(1)
    )

    hotspots = hotspots.sort_values(
        by=["total_reports", "average_risk"],
        ascending=[False, False]
    )

    return hotspots
