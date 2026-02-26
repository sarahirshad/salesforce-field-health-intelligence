import pandas as pd
from src.utils.sf_connection import get_salesforce_connection


def fetch_live_field_values(object_name, field_names, limit=5000):

    sf = get_salesforce_connection()

    fields_csv = ", ".join(field_names)
    query = f"SELECT {fields_csv} FROM {object_name} LIMIT {limit}"

    print("⚡ Fetching selected fields live from Salesforce...")

    try:
        result = sf.query_all(query)
        records = result.get("records", [])
    except Exception as e:
        print(f"❌ Salesforce query failed: {e}")
        return pd.DataFrame()

    if not records:
        return pd.DataFrame()

    rows = []

    for rec in records:
        for field in field_names:
            rows.append({
                "object_name": object_name,
                "field_name": field,
                "field_value": rec.get(field)   # 🔥 CRITICAL
            })

    return pd.DataFrame(rows)
