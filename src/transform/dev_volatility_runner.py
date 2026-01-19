import pandas as pd
from field_volatility import calculate_field_volatility

field_values = pd.read_csv("data/raw/field_values.csv")

result = calculate_field_volatility(field_values)
print(result)
