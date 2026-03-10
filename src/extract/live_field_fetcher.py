# from src.utils.sf_connection import get_salesforce_connection
# import pandas as pd

# def fetch_live_field_values(object_name, fields, limit=200):
#     sf = get_salesforce_connection()

#     field_list = ", ".join(fields)
#     query = f"""
#         SELECT Id, {field_list}, LastModifiedDate
#         FROM {object_name}
#         LIMIT {limit}
#     """

#     result = sf.query_all(query)

#     rows = []

#     for rec in result["records"]:
#         for f in fields:
#             rows.append({
#                 "object_name": object_name,
#                 "field_name": f,
#                 "field_value": rec.get(f),
#                 "last_modified_date": rec.get("LastModifiedDate")
#             })

#     return pd.DataFrame(rows)


# -----------------------------------------updated code

from src.utils.sf_connection import get_salesforce_connection
import pandas as pd


def fetch_live_field_values(object_name, fields, limit=200):
    sf = get_salesforce_connection()

    try:
        desc = sf.__getattr__(object_name).describe()
        available_fields = {f["name"] for f in desc["fields"]}
    except Exception as e:
        print(f"⚠️ Describe failed for {object_name}: {e}")
        return pd.DataFrame()

    field_set = set(fields)

    # Add required fields only if available
    if "Id" in available_fields:
        field_set.add("Id")

    if "LastModifiedDate" in available_fields:
        field_set.add("LastModifiedDate")

    safe_fields = [f for f in field_set if f in available_fields]

    if not safe_fields:
        return pd.DataFrame()

    field_list = ", ".join(sorted(safe_fields))

    query = f"""
        SELECT {field_list}
        FROM {object_name}
        LIMIT {limit}
    """

    try:
        result = sf.query_all(query)
    except Exception as e:
        print(f"⚠️ SOQL failed for {object_name}: {e}")
        return pd.DataFrame()

    records = result.get("records", [])

    if not records:
        print(f"⏭️ Skipping {object_name} — No records found")
        return pd.DataFrame()

    rows = []

    for rec in records:
        record_id = rec.get("Id")

        for f in fields:
            if f not in rec:
                continue

            value = rec.get(f)

            # Normalize complex values
            if isinstance(value, (dict, list)):
                value = str(value)

            # Skip null values
            if value is None:
                continue

            rows.append({
                "object_name": object_name,
                "record_id": record_id,
                "field_name": f,
                "field_value": value,
                "last_modified_date": rec.get("LastModifiedDate")
            })

    if not rows:
        print(f"⏭️ Skipping {object_name} — No usable field values")
        return pd.DataFrame()

    return pd.DataFrame(rows)