import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd
from src.load.field_health_360 import build_field_health_360, get_field_health

field_values = pd.read_csv("data/raw/field_values.csv")
field_metadata = pd.read_csv("data/raw/field_metadata.csv")

field_health_360 = build_field_health_360(field_values, field_metadata)

# 🔍 Lookup any field you want
result = get_field_health(
    object_name="Account",
    field_name="Legacy_Code__c",
    field_health_360_df=field_health_360
)

print(result)
