from src.utils.sf_connection import get_salesforce_connection
import pandas as pd

def fetch_live_field_values(object_name, fields, limit=200):
    sf = get_salesforce_connection()

    field_list = ", ".join(fields)
    query = f"""
        SELECT Id, {field_list}, LastModifiedDate
        FROM {object_name}
        LIMIT {limit}
    """

    result = sf.query_all(query)

    rows = []

    for rec in result["records"]:
        for f in fields:
            rows.append({
                "object_name": object_name,
                "field_name": f,
                "field_value": rec.get(f),
                "last_modified_date": rec.get("LastModifiedDate")
            })

    return pd.DataFrame(rows)


