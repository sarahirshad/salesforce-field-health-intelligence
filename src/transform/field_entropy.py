import pandas as pd
import numpy as np

def shannon_entropy(series):
    """
    Calculate Shannon entropy for a pandas Series
    """
    value_counts = series.value_counts(normalize=True)

    entropy = -np.sum(
        value_counts * np.log2(value_counts)
    )

    return entropy


def calculate_field_entropy(field_values_df):
    """
    Calculates normalized entropy score (0–100) per field
    """

    entropy_results = []

    grouped = field_values_df.groupby(
        ["object_name", "field_name"]
    )

    for (obj, field), group in grouped:
        # Drop nulls
        values = group["field_value"].dropna()

        if len(values) <= 1:
            entropy_score = 0.0
        else:
            raw_entropy = shannon_entropy(values)

            # Max possible entropy = log2(n unique values)
            max_entropy = np.log2(values.nunique())

            entropy_score = (
                raw_entropy / max_entropy * 100
                if max_entropy > 0 else 0
            )

        entropy_results.append({
            "object_name": obj,
            "field_name": field,
            "entropy_score": round(entropy_score, 2)
        })

    return pd.DataFrame(entropy_results)
