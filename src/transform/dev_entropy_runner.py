import pandas as pd
from field_entropy import calculate_field_entropy

field_values = pd.read_csv("data/raw/field_values.csv")

result = calculate_field_entropy(field_values)
print(result)
