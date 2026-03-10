import yaml
import pandas as pd


def load_scoring_weights(config_path="config/scoring_weights.yaml"):
    with open(config_path, "r") as f:
        return yaml.safe_load(f)["weights"]


def calculate_field_health_score(
    population_df,
    freshness_df,
    entropy_df,
    volatility_df
):
    """
    Combines all metrics into a single Field Health Score
    """

    weights = load_scoring_weights()

    # -----------------------------
    # Merge all metrics
    # -----------------------------
    df = (
        population_df
        .merge(freshness_df, on=["object_name", "field_name"], how="left")
        .merge(entropy_df, on=["object_name", "field_name"], how="left")
        .merge(volatility_df, on=["object_name", "field_name"], how="left")
    )

    # -----------------------------
    # Fill missing values safely
    # -----------------------------
    df.fillna(0, inplace=True)

    # -----------------------------
    # Calculate final health score
    # -----------------------------
    # df["field_health_score"] = (
    #     df["population_rate"] * weights["population_rate"] +
    #     df["freshness_score"] * weights["freshness_score"] +
    #     df["entropy_score"] * weights["entropy_score"] +
    #     (100 - df["volatility_score"]) * weights["volatility_score"]
    # )

    df["field_health_score"] = (
    df["population_rate"] * weights["population_rate"] +
    (df["freshness_score"] / 100) * weights["freshness_score"] +
    (df["entropy_score"] / 100) * weights["entropy_score"] +
    ((100 - df["volatility_score"]) / 100) * weights["volatility_score"]
)



    df["field_health_score"] = df["field_health_score"].round(2)

    return df
