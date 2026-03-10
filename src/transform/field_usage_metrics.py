# def calculate_population_rate(field_values_df):
#     """
#     Calculates population rate per field
#     """
#     df = field_values_df.copy()

#     df["is_populated"] = df["field_value"].notnull()

#     population = (
#         df
#         .groupby(["object_name", "field_name"])["is_populated"]
#         .mean()
#         .reset_index(name="population_rate")
#     )

#     return population

import pandas as pd


def calculate_population_rate(field_values_df):
    """
    Calculates population rate for each field
    """

    results = []

    grouped = field_values_df.groupby(["object_name", "field_name"])

    for (object_name, field_name), group in grouped:

        total_records = len(group)

        non_null_records = group["field_value"].notna().sum()

        population_rate = non_null_records / total_records if total_records > 0 else 0

        results.append({
            "object_name": object_name,
            "field_name": field_name,
            "population_rate": round(population_rate, 2)
        })

    return pd.DataFrame(results)
