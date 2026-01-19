import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import pandas as pd

from src.transform.field_usage_metrics import calculate_population_rate
from src.transform.field_freshness_metrics import calculate_field_freshness
from src.transform.field_entropy import calculate_field_entropy
from src.transform.field_volatility import calculate_field_volatility
from src.scoring.field_health_score import calculate_field_health_score


field_values = pd.read_csv("data/raw/field_values.csv")
field_metadata = pd.read_csv("data/raw/field_metadata.csv")

population_df = calculate_population_rate(field_values)
freshness_df = calculate_field_freshness(field_values, field_metadata)
entropy_df = calculate_field_entropy(field_values)
volatility_df = calculate_field_volatility(field_values)

final_df = calculate_field_health_score(
    population_df,
    freshness_df,
    entropy_df,
    volatility_df
)

print(final_df)
