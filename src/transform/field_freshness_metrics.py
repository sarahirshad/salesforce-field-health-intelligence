import pandas as pd
from datetime import datetime


def calculate_field_freshness(field_values_df, field_metadata_df=None):
    """
    Calculates numeric freshness score based on recency.
    Newer dates => higher score
    """

    df = field_values_df.copy()

#     # Try parsing values as datetime
#     df["parsed_date"] = pd.to_datetime(
#     df["field_value"],
#     format="ISO8601",
#     errors="coerce"

# )
# --------------------------working code
    df["parsed_date"] = pd.to_datetime(
    df["field_value"],
    errors="coerce",
    utc=True
).dt.tz_localize(None)


   
    # Keep only rows where date parsing succeeded
    date_rows = df[df["parsed_date"].notna()].copy()

    if date_rows.empty:
        return pd.DataFrame(
            columns=["object_name", "field_name", "freshness_score"]
        )

    # Get most recent date per field
    latest_dates = (
        date_rows
        .groupby(["object_name", "field_name"])["parsed_date"]
        .max()
        .reset_index()
    )

    # today = pd.Timestamp.utcnow()

    today = pd.Timestamp.utcnow().tz_localize(None)

    # Convert date → numeric freshness
    latest_dates["days_since_update"] = (
        today - latest_dates["parsed_date"]
    ).dt.days

    latest_dates["freshness_score"] = 1 / (
        1 + latest_dates["days_since_update"]
    )

    return latest_dates[
        ["object_name", "field_name", "freshness_score"]
    ]
