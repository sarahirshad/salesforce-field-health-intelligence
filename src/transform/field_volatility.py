import pandas as pd

def calculate_field_volatility(field_values_df):
    """
    Calculates normalized volatility score (0–100) per field
    """

    volatility_results = []

    grouped = field_values_df.groupby(
        ["object_name", "field_name"]
    )

    for (obj, field), group in grouped:
        total_updates = len(group)
        distinct_records = group["record_id"].nunique()

        if distinct_records == 0:
            volatility_score = 0.0
        else:
            raw_volatility = total_updates / distinct_records

            # Normalize: assume volatility >5 is very high
            volatility_score = min(
                (raw_volatility / 5) * 100, 100
            )

        volatility_results.append({
            "object_name": obj,
            "field_name": field,
            "volatility_score": round(volatility_score, 2)
        })

    return pd.DataFrame(volatility_results)
