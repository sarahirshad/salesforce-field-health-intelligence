import pandas as pd
import yaml
from datetime import date

def load_decay_config(config_path="config/field_decay_config.yaml"):
    with open(config_path, "r") as f:
        return yaml.safe_load(f)

def calculate_field_freshness(field_values_df, field_metadata_df):
    """
    Final, timezone-proof freshness calculation
    Uses pure Python date arithmetic (NO pandas datetime math)
    """

    decay_config = load_decay_config()
    decay_windows = decay_config["decay_windows"]
    default_decay = decay_config["default_decay_days"]

    df = field_values_df.copy()

    # 1️⃣ Convert Salesforce timestamps → Python date (kills timezone forever)
    df["last_modified_date"] = pd.to_datetime(
        df["last_modified_date"], errors="coerce"
    ).dt.date

    # 2️⃣ Last update per field
    last_update_df = (
        df.groupby(["object_name", "field_name"], as_index=False)
          ["last_modified_date"]
          .max()
          .rename(columns={"last_modified_date": "value_last_modified_date"})
    )

    # 3️⃣ Merge metadata
    merged_df = last_update_df.merge(
        field_metadata_df,
        on=["object_name", "field_name"],
        how="left"
    )

    # 4️⃣ Pure Python date arithmetic (NO TZ, NO pandas datetime)
    today = date.today()

    merged_df["days_since_update"] = merged_df["value_last_modified_date"].apply(
        lambda d: (today - d).days if pd.notnull(d) else None
    )

    # 5️⃣ Decay window per field type
    merged_df["decay_days"] = (
        merged_df["field_type"]
        .astype(str)
        .str.lower()
        .map(decay_windows)
        .fillna(default_decay)
    )

    # 6️⃣ Freshness score
    merged_df["freshness_score"] = (
        100 - (merged_df["days_since_update"] / merged_df["decay_days"]) * 100
    ).clip(lower=0).round(2)

    return merged_df[
        ["object_name", "field_name", "freshness_score"]
    ]
