import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd

from src.transform.field_usage_metrics import calculate_population_rate
from src.transform.field_freshness_metrics import calculate_field_freshness
from src.transform.field_entropy import calculate_field_entropy
from src.transform.field_volatility import calculate_field_volatility
from src.scoring.field_health_score import calculate_field_health_score
from src.ml.field_clustering import cluster_fields, label_clusters
from src.scoring.field_recommendations import generate_field_recommendation

# Load data
field_values = pd.read_csv("data/raw/field_values.csv")
field_metadata = pd.read_csv("data/raw/field_metadata.csv")

# Metrics
population_df = calculate_population_rate(field_values)
freshness_df = calculate_field_freshness(field_values, field_metadata)
entropy_df = calculate_field_entropy(field_values)
volatility_df = calculate_field_volatility(field_values)

health_df = calculate_field_health_score(
    population_df,
    freshness_df,
    entropy_df,
    volatility_df
)

# AI clustering
clustered_df = cluster_fields(health_df)
labeled_df = label_clusters(clustered_df)

# Recommendations
labeled_df["recommendation"] = labeled_df.apply(
    generate_field_recommendation,
    axis=1
)

print(labeled_df[[
    "object_name",
    "field_name",
    "field_health_score",
    "health_category",
    "recommendation"
]])
