import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


import pandas as pd
from src.utils.sf_connection import get_salesforce_connection

TARGET_OBJECTS = ["Account"]  # later make dynamic

def extract_field_metadata():
    sf = get_salesforce_connection()
    rows = []

    for obj in TARGET_OBJECTS:
        describe = getattr(sf, obj).describe()

        for field in describe["fields"]:
            rows.append({
                "object_name": obj,
                "field_name": field["name"],
                "field_type": field["type"],
                "is_custom": field["custom"],
                "is_required": not field["nillable"],
                "created_date": None,          # Salesforce doesn’t expose directly
                "last_modified_date": None     # ok to keep null
            })

    df = pd.DataFrame(rows)
    df.to_csv("data/raw/field_metadata.csv", index=False)

    print("✅ Field metadata extracted")

if __name__ == "__main__":
    extract_field_metadata()
