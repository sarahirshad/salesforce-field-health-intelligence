def calculate_population_rate(field_values_df):
    """
    Calculates population rate per field
    """
    df = field_values_df.copy()

    df["is_populated"] = df["field_value"].notnull()

    population = (
        df
        .groupby(["object_name", "field_name"])["is_populated"]
        .mean()
        .reset_index(name="population_rate")
    )

    return population
