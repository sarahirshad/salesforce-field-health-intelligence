import pandas as pd
import sys
import os
from datetime import datetime


from src.utils.sf_connection import get_salesforce_connection
from src.metadata.get_object_fields import get_object_fields
from src.extract.live_field_fetcher import fetch_live_field_values
from src.load.field_health_360 import build_field_health_360
from src.load.write_field_health_to_sf import write_field_health_to_salesforce
from src.load.upload_reports_to_sf import upload_report_to_salesforce


# -----------------------------------------
# Step 1: Get ALL Objects in Org
# -----------------------------------------
def get_all_objects():

    sf = get_salesforce_connection()

    desc = sf.describe()

    objects = [
        o["name"]
        for o in desc["sobjects"]
        if o["queryable"] and not o["customSetting"]
    ]

    print(f"✅ Total objects discovered: {len(objects)}")
    return objects


# # -----------------------------------------
# # Step 2: Main Pipeline
# # -----------------------------------------
# def run_daily_pipeline(max_objects=None):

#     print("🚀 Starting ProTechDebt Daily Pipeline")

#     all_objects = get_all_objects()

#     if max_objects:
#         all_objects = all_objects[:max_objects]
#         print(f"🧪 Running in TEST MODE — Processing {len(all_objects)} objects only")

#     all_field_values = []
#     all_metadata = []

#     for obj in all_objects:

#         print(f"🔍 Processing Object: {obj}")

#         try:
#             metadata = get_object_fields(obj)

#             if not metadata:
#                 continue

#             field_names = [
#                 f["api_name"]
#                 for f in metadata
#                 if isinstance(f, dict)
#             ]

#             if not field_names:
#                 continue

#             live_df = fetch_live_field_values(obj, field_names)

#             # 🔥 Skip empty dataframes
#             if live_df is None or live_df.empty:
#                 continue

#             all_field_values.append(live_df)
#             all_metadata.append(pd.DataFrame(metadata))

#         except Exception as e:
#             print(f"⚠️ Skipping {obj}: {e}")

#     if not all_field_values:
#         print("❌ No data extracted")
#         return

#     field_values_df = pd.concat(all_field_values, ignore_index=True)
#     field_metadata_df = pd.concat(all_metadata, ignore_index=True)

#     print(f"✅ Extracted {len(field_values_df)} field value rows")

#     field_health_360 = build_field_health_360(
#         field_values_df,
#         field_metadata_df
#     )

#     today = datetime.now().strftime("%Y%m%d")

#     csv_path = f"data/output/protechdebt_{today}.csv"
#     excel_path = f"data/output/protechdebt_{today}.xlsx"

#     field_health_360.to_csv(csv_path, index=False)
#     field_health_360.to_excel(excel_path, index=False)

#     from src.load.upload_reports_to_sf import upload_report_to_salesforce

#     upload_report_to_salesforce(csv_path, f"ProTechDebt_Report_{today}_CSV")
#     upload_report_to_salesforce(excel_path, f"ProTechDebt_Report_{today}_Excel")

#     print("📄 CSV + Excel reports generated")

#     write_field_health_to_salesforce(field_health_360)

#     print("🔥 ProTechDebt Daily Pipeline Completed")




# -----------------------------------------
# Step 2: Main Pipeline
# -----------------------------------------
def run_daily_pipeline(write_back=False):

    print("🚀 Starting ProTechDebt Daily Pipeline")

    # -----------------------------------------
    # DEBUG MODE — Hardcoded Objects
    # -----------------------------------------
    all_objects = [
        "Account",
        "Contact",
        "Opportunity"
    ]

    print(f"🧪 DEBUG MODE — Processing objects: {all_objects}")

    all_field_values = []
    all_metadata = []

    # -------------------------------
    # EXTRACT
    # -------------------------------
    for obj in all_objects:

        print(f"🔍 Processing Object: {obj}")

        try:
            metadata = get_object_fields(obj)

            field_names = [
                f["api_name"]
                for f in metadata
                if isinstance(f, dict)
            ]

            if not field_names:
                print(f"⚠️ Skipping {obj} — No fields found")
                continue

            live_df = fetch_live_field_values(obj, field_names)

            if live_df is None or live_df.empty:
                print(f"⚠️ Skipping {obj} — No records found")
                continue

            all_field_values.append(live_df)
            all_metadata.append(pd.DataFrame(metadata))

        except Exception as e:
            print(f"⚠️ Skipping {obj}: {e}")

    if not all_field_values:
        print("❌ No data extracted")
        return

    field_values_df = pd.concat(all_field_values, ignore_index=True)
    field_metadata_df = pd.concat(all_metadata, ignore_index=True)

    # -------------------------------
    # TRANSFORM
    # -------------------------------
    field_health_360 = build_field_health_360(
        field_values_df,
        field_metadata_df
    )

    # -------------------------------
    # LOAD → FILE OUTPUT
    # -------------------------------
    today = datetime.now().strftime("%Y%m%d")

    csv_path = f"data/output/protechdebt_{today}.csv"
    excel_path = f"data/output/protechdebt_{today}.xlsx"

    field_health_360.to_csv(csv_path, index=False)
    field_health_360.to_excel(excel_path, index=False)

    upload_report_to_salesforce(csv_path, f"ProTechDebt_Report_{today}_CSV")
    upload_report_to_salesforce(excel_path, f"ProTechDebt_Report_{today}_Excel")

    print("📄 CSV + Excel reports generated")

    # -------------------------------
    # LOAD → SALESFORCE
    # -------------------------------
    # write_field_health_to_salesforce(field_health_360)
    if write_back:
        write_field_health_to_salesforce(field_health_360)

    print("🔥 ProTechDebt Daily Pipeline Completed")

    return csv_path, excel_path


if __name__ == "__main__":
    # run_daily_pipeline(max_objects=10)
    run_daily_pipeline()