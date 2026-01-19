import pandas as pd
from field_freshness_metrics import calculate_field_freshness

field_values = pd.read_csv("data/raw/field_values.csv")
field_metadata = pd.read_csv("data/raw/field_metadata.csv")

result = calculate_field_freshness(field_values, field_metadata)
print(result)
