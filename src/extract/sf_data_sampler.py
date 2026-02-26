# import sys
# import os
# import yaml
# import pandas as pd

# # --------------------------------------------------
# # Add project root to PYTHONPATH
# # --------------------------------------------------
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# from src.utils.sf_connection import get_salesforce_connection

# # --------------------------------------------------
# # Load extraction config
# # --------------------------------------------------
# CONFIG_PATH = "config/salesforce_extract_config.yaml"

# with open(CONFIG_PATH, "r") as f:
#     extract_config = yaml.safe_load(f)

# TARGET_OBJECTS = extract_config.get("objects", [])
# RECORD_LIMIT = extract_config.get("sampling", {}).get("record_limit", 200)
# MAX_FIELDS = extract_config.get("sampling", {}).get("max_fields_per_object", 20)
# PRIORITY_FIELDS_CONFIG = extract_config.get("priority_fields", {})


# def extract_field_values():
#     sf = get_salesforce_connection()
#     all_rows = []

#     for TARGET_OBJECT in TARGET_OBJECTS:
#         print(f"🔍 Extracting data for object: {TARGET_OBJECT}")

#         # --------------------------------------------------
#         # 1. Describe object
#         # --------------------------------------------------
#         describe = getattr(sf, TARGET_OBJECT).describe()
#         all_fields = [f["name"] for f in describe["fields"]]

#         # --------------------------------------------------
#         # 2. Exclude system / unsupported fields
#         # --------------------------------------------------
#         excluded_fields = {
#             "Id",
#             "LastModifiedDate",
#             "IsDeleted",
#             "MasterRecordId",
#             "SystemModstamp",
#             "CreatedDate",
#             "CreatedById",
#             "LastModifiedById"
#         }

#         safe_fields = [
#             f for f in all_fields
#             if f not in excluded_fields
#         ]

#         # --------------------------------------------------
#         # 3. Apply priority fields (CONFIG-DRIVEN)
#         # --------------------------------------------------
#         priority_fields = PRIORITY_FIELDS_CONFIG.get(TARGET_OBJECT, [])

#         # Keep only valid priority fields
#         priority_fields = [
#             f for f in priority_fields
#             if f in safe_fields
#         ]

#         remaining_fields = [
#             f for f in safe_fields
#             if f not in priority_fields
#         ]

#         selected_fields = (
#             priority_fields + remaining_fields
#         )[:MAX_FIELDS]

#         if not selected_fields:
#             print(f"⚠️ No fields selected for {TARGET_OBJECT}, skipping")
#             continue

#         print(f"✅ Fields selected ({len(selected_fields)}): {selected_fields}")

#         # --------------------------------------------------
#         # 4. Build SOQL query
#         # --------------------------------------------------
#         query_fields = ", ".join(selected_fields)

#         query = f"""
#             SELECT Id, LastModifiedDate, {query_fields}
#             FROM {TARGET_OBJECT}
#             LIMIT {RECORD_LIMIT}
#         """

#         # --------------------------------------------------
#         # 5. Execute query
#         # --------------------------------------------------
#         result = sf.query(query)
#         records = result.get("records", [])

#         if not records:
#             print(f"⚠️ No records returned for {TARGET_OBJECT}")
#             continue

#         # --------------------------------------------------
#         # 6. Normalize to field-level rows
#         # --------------------------------------------------
#         for rec in records:
#             record_id = rec.get("Id")
#             last_modified = rec.get("LastModifiedDate")

#             for field in selected_fields:
#                 all_rows.append({
#                     "object_name": TARGET_OBJECT,
#                     "field_name": field,
#                     "record_id": record_id,
#                     "field_value": rec.get(field),
#                     "last_modified_date": last_modified
#                 })

#     # --------------------------------------------------
#     # 7. Write CSV
#     # --------------------------------------------------
#     df = pd.DataFrame(all_rows)
#     df.to_csv("data/raw/field_values.csv", index=False)

#     print("✅ Field values extracted successfully")
#     print(f"📄 Total rows written: {len(df)}")


# if __name__ == "__main__":
#     extract_field_values()


# ---------------------------------------------------------------------------------------------

import sys
import os
import yaml
import pandas as pd

# --------------------------------------------------
# Add project root to PYTHONPATH
# --------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.utils.sf_connection import get_salesforce_connection

# --------------------------------------------------
# Load extraction config
# --------------------------------------------------
CONFIG_PATH = "config/salesforce_extract_config.yaml"

if not os.path.exists(CONFIG_PATH):
    raise FileNotFoundError(f"Config file not found: {CONFIG_PATH}")

with open(CONFIG_PATH, "r") as f:
    extract_config = yaml.safe_load(f)

TARGET_OBJECTS = extract_config.get("objects", [])
RECORD_LIMIT = extract_config.get("sampling", {}).get("record_limit", 200)
MAX_FIELDS = extract_config.get("sampling", {}).get("max_fields_per_object", 20)
PRIORITY_FIELDS_CONFIG = extract_config.get("priority_fields", {})

print("Loaded objects from config:", TARGET_OBJECTS)


def extract_field_values():
    sf = get_salesforce_connection()
    all_rows = []

    for TARGET_OBJECT in TARGET_OBJECTS:
        print(f"\n🔍 Extracting data for object: {TARGET_OBJECT}")

        try:
            describe = getattr(sf, TARGET_OBJECT).describe()
        except Exception as e:
            print(f"❌ Could not describe {TARGET_OBJECT}: {e}")
            continue

        all_fields = [f["name"] for f in describe["fields"]]

        # --------------------------------------------------
        # Exclude system fields
        # --------------------------------------------------
        excluded_fields = {
            "Id",
            "LastModifiedDate",
            "IsDeleted",
            "MasterRecordId",
            "SystemModstamp",
            "CreatedDate",
            "CreatedById",
            "LastModifiedById"
        }

        safe_fields = [f for f in all_fields if f not in excluded_fields]

        # --------------------------------------------------
        # Apply priority fields
        # --------------------------------------------------
        priority_fields = PRIORITY_FIELDS_CONFIG.get(TARGET_OBJECT, [])

        priority_fields = [f for f in priority_fields if f in safe_fields]

        remaining_fields = [f for f in safe_fields if f not in priority_fields]

        selected_fields = (priority_fields + remaining_fields)[:MAX_FIELDS]

        if not selected_fields:
            print(f"⚠️ No fields selected for {TARGET_OBJECT}, skipping")
            continue

        print(f"✅ Fields selected ({len(selected_fields)}): {selected_fields}")

        # --------------------------------------------------
        # Build query
        # --------------------------------------------------
        query_fields = ", ".join(selected_fields)

        query = f"""
        SELECT Id, LastModifiedDate, {query_fields}
        FROM {TARGET_OBJECT}
        LIMIT {RECORD_LIMIT}
        """

        try:
            result = sf.query(query)
        except Exception as e:
            print(f"❌ Query failed for {TARGET_OBJECT}: {e}")
            continue

        records = result.get("records", [])

        if not records:
            print(f"⚠️ No records returned for {TARGET_OBJECT}")
            continue

        # --------------------------------------------------
        # Normalize to field-level rows
        # --------------------------------------------------
        for rec in records:
            record_id = rec.get("Id")
            last_modified = rec.get("LastModifiedDate")

            for field in selected_fields:
                all_rows.append({
                    "object_name": TARGET_OBJECT,
                    "field_name": field,
                    "record_id": record_id,
                    "field_value": rec.get(field),
                    "last_modified_date": last_modified
                })

    # --------------------------------------------------
    # Write CSV
    # --------------------------------------------------
    df = pd.DataFrame(all_rows)

    os.makedirs("data/raw", exist_ok=True)
    df.to_csv("data/raw/field_values.csv", index=False)

    print("\n✅ Field values extracted successfully")
    print(f"📄 Total rows written: {len(df)}")


if __name__ == "__main__":
    extract_field_values()

