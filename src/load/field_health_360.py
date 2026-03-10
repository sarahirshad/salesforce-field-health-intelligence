# import sys
# import os
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# import pandas as pd

# from src.transform.field_usage_metrics import calculate_population_rate
# from src.transform.field_freshness_metrics import calculate_field_freshness
# from src.transform.field_entropy import calculate_field_entropy
# from src.transform.field_volatility import calculate_field_volatility
# from src.scoring.field_health_score import calculate_field_health_score
# from src.ml.field_clustering import cluster_fields, label_clusters
# from src.scoring.field_recommendations import generate_field_recommendation


# def build_field_health_360(field_values_df, field_metadata_df):
#     """
#     Builds a unified Field Health 360 view
#     """

#     population_df = calculate_population_rate(field_values_df)
#     freshness_df = calculate_field_freshness(field_values_df, field_metadata_df)
#     entropy_df = calculate_field_entropy(field_values_df)
#     volatility_df = calculate_field_volatility(field_values_df)

#     health_df = calculate_field_health_score(
#         population_df,
#         freshness_df,
#         entropy_df,
#         volatility_df
#     )

#     clustered_df = cluster_fields(health_df)
#     labeled_df = label_clusters(clustered_df)

#     labeled_df["recommendation"] = labeled_df.apply(
#         generate_field_recommendation,
#         axis=1
#     )

#     return labeled_df

# def get_field_health(object_name, field_name, field_health_360_df):
#     """
#     Returns full health profile for a specific field
#     """

#     result = field_health_360_df[
#         (field_health_360_df["object_name"] == object_name) &
#         (field_health_360_df["field_name"] == field_name)
#     ]

#     # if result.empty:
#     #     return f"No data found for {object_name}.{field_name}"

#     if result.empty:
#      return pd.DataFrame([{
#         "object_name": object_name,
#         "field_name": field_name,
#         "population_rate": 0,
#         "freshness_score": 0,
#         "entropy_score": 0,
#         "volatility_score": 0,
#         "field_health_score": 0,
#         "cluster_id": -1,
#         "health_category": "No Data",
#         "recommendation": "Populate this field"
#     }])

#     return result



import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd

from src.transform.field_usage_metrics import calculate_population_rate
from src.transform.field_freshness_metrics import calculate_field_freshness
from src.transform.field_entropy import calculate_field_entropy
from src.transform.field_volatility import calculate_field_volatility
from src.scoring.field_health_score import calculate_field_health_score
from src.ml.field_clustering import cluster_fields
from src.scoring.field_recommendations import generate_field_recommendation


def categorize_health(score):
    if score >= 70:
        return "Healthy"
    elif score >= 40:
        return "Monitor"
    else:
        return "Risky"


def build_field_health_360(field_values_df, field_metadata_df):
    """
    Builds a unified Field Health 360 view
    """

    population_df = calculate_population_rate(field_values_df)
    freshness_df = calculate_field_freshness(field_values_df, field_metadata_df)
    entropy_df = calculate_field_entropy(field_values_df)
    volatility_df = calculate_field_volatility(field_values_df)

    health_df = calculate_field_health_score(
        population_df,
        freshness_df,
        entropy_df,
        volatility_df
    )

    # # -----------------------------
    # # Remove Salesforce system fields
    # # -----------------------------
    # SYSTEM_FIELDS = [
    #     "Id",
    #     "CreatedDate",
    #     "CreatedById",
    #     "LastModifiedDate",
    #     "LastModifiedById",
    #     "SystemModstamp",
    #     "IsDeleted",
    #     "LastReferencedDate",
    #     "LastViewedDate"
    # ]

    # health_df = health_df[~health_df["field_name"].isin(SYSTEM_FIELDS)]

    
    # -----------------------------
    # Optional ML clustering
    # -----------------------------
    clustered_df = cluster_fields(health_df)

    # -----------------------------
    # Score-based health category
    # -----------------------------
    clustered_df["health_category"] = clustered_df["field_health_score"].apply(categorize_health)

    # -----------------------------
    # Generate recommendations
    # -----------------------------
    clustered_df["recommendation"] = clustered_df.apply(
        generate_field_recommendation,
        axis=1
    )

    return clustered_df


def get_field_health(object_name, field_name, field_health_360_df):
    """
    Returns full health profile for a specific field
    """

    result = field_health_360_df[
        (field_health_360_df["object_name"] == object_name) &
        (field_health_360_df["field_name"] == field_name)
    ]

    if result.empty:
        return pd.DataFrame([{
            "object_name": object_name,
            "field_name": field_name,
            "population_rate": 0,
            "freshness_score": 0,
            "entropy_score": 0,
            "volatility_score": 0,
            "field_health_score": 0,
            "cluster_id": -1,
            "health_category": "No Data",
            "recommendation": "Populate this field"
        }])

    return result