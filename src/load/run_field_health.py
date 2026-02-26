import sys
import os
import time
import pandas as pd

# --------------------------------------------------
# Fix import path
# --------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

sys.stdout.reconfigure(encoding='utf-8')

# --------------------------------------------------
# Imports
# --------------------------------------------------
from src.load.field_health_360 import build_field_health_360, get_field_health
from src.load.write_field_health_to_sf import write_field_health_to_salesforce

from src.metadata.field_validator import field_exists
from src.metadata.create_field import create_field
from src.metadata.create_object import create_custom_object
from src.metadata.get_object_fields import get_object_fields

from src.ui.field_selector import prompt_user_for_fields
# from src.config.update_extract_config import update_extract_config
from src.extract.live_field_fetcher import fetch_live_field_values
from src.load.fetch_live_field_values import fetch_live_field_values


def main():
    # print("\n🔍 Salesforce Field Health Intelligence\n")
    print("\nSalesforce Field Health Intelligence\n")

    # ==================================================
    # STEP 1: Optional Custom Object Creation
    # ==================================================
    create_object = input(
        "Do you want to create a new Salesforce object? (y/n): "
    ).strip().lower()

    if create_object == "y":
        obj_name = input(
            "Enter Custom Object API Name (must end with __c): "
        ).strip()

        if not obj_name.endswith("__c"):
            # print("❌ Custom object must end with '__c'")
            print("Custom object must end with '__c'")
            return

        label = obj_name.replace("__c", "").replace("_", " ")
        plural = f"{label}s"

        # print("🚀 Creating custom object...")
        print("Creating custom object...")
        create_custom_object(obj_name, label, plural)

        print("Waiting for metadata propagation...")
        time.sleep(40)

    # ==================================================
    # STEP 2: Optional Custom Field Creation
    # ==================================================
    create_new_field = input(
        "\nDo you want to create a new Salesforce field? (y/n): "
    ).strip().lower()

    if create_new_field == "y":
        object_name = input("Enter Object API Name: ").strip()
        field_name = input("Enter Field API Name (must end with __c): ").strip()
        field_type = input(
            "Enter Field Type (Text / Number / Picklist / Checkbox / Date): "
        ).strip().lower()

        if not object_name or not field_name or not field_type:
            # print("❌ Object name, field name, and field type are required")
            print("Object name, field name, and field type are required")
            return

        if not field_name.endswith("__c"):
            # print("❌ Custom field API name must end with '__c'")
            print("Custom field API name must end with '__c'")
            return

        extra = None
        if field_type == "picklist":
            values = input(
                "Enter Picklist values (comma separated): "
            ).split(",")
            extra = {"values": [v.strip() for v in values if v.strip()]}

            if not extra["values"]:
                # print("❌ Picklist must have at least one value")
                print("Picklist must have at least one value")
                return

        if field_exists(object_name, field_name):
            # print("⚠️ Field already exists")
            print("Field already exists")
        else:
            # print("🚀 Creating field...")
            print("Creating field...")
            create_field(object_name, field_name, field_type, extra)
            # print("⏳ Waiting for metadata propagation...")
            print("Waiting for metadata propagation...")
            time.sleep(30)

    # ==================================================
    # STEP 3: Choose Object to Analyze
    # ==================================================
    object_name = input(
        "\nEnter Object Name to analyze (e.g. Account or Teacher__c): "
    ).strip()

    if not object_name:
        # print("❌ Object name is required")
        print("Object name is required")
        
        return

    # ==================================================
    # STEP 4: Fetch Object Fields & User Selection
    # ==================================================
    fields = get_object_fields(object_name)

    if not fields:
        # print("❌ No fields found for this object")
        print("No fields found for this object")
        return

    # selected_fields = prompt_user_for_fields(fields) will use when we run it through terminal 

    ui_fields = os.environ.get("UI_FIELDS")

    if ui_fields:
        selected_fields = [f.strip() for f in ui_fields.split(",") if f.strip()]
    else:
        selected_fields = prompt_user_for_fields(fields)

    if not selected_fields:
        # print("❌ No fields selected")
        print("No fields selected")
        return

    # --------------------------------------------------
    # Auto-update extraction config if needed
    # --------------------------------------------------
    # config_updated = update_extract_config(object_name, selected_fields)

    # if config_updated:
    #     print("\n🛠️ New fields added to extraction config.")
    #     print("⚠️ Please re-run the Salesforce extraction job.")
    #     print("ℹ️ After extraction completes, re-run this script.\n")
    #     return

    # print(f"\n🔍 Analyzing {len(selected_fields)} fields...\n")
    print(f"\nAnalyzing {len(selected_fields)} fields...\n")

    # ==================================================
    # STEP 5: Load Extracted Data
    # ==================================================
    # try:
    #     # field_values = pd.read_csv("data/raw/field_values.csv")
    #     # field_metadata = pd.read_csv("data/raw/field_metadata.csv")

    #     # Load existing batch data
    #     field_values = pd.read_csv("data/raw/field_values.csv")
    #     field_metadata = pd.read_csv("data/raw/field_metadata.csv")

    #     # Fetch selected fields live
    #     live_df = fetch_live_field_values(object_name, selected_fields)

    #     # Combine batch + live
    #     field_values = pd.concat([field_values, live_df], ignore_index=True)


    # except FileNotFoundError:
    #     print("❌ Extracted data not found. Please run extraction job first.")
    #     return

    # field_health_360 = build_field_health_360(
    #     field_values,
    #     field_metadata
    # )

    # ==================================================
# STEP 5: Load Extracted Data + Live Fetch
# ==================================================
    try:
        # Load batch extracted data
        field_values = pd.read_csv("data/raw/field_values.csv")
        field_metadata = pd.read_csv("data/raw/field_metadata.csv")

    except FileNotFoundError:
        # print("❌ Extracted batch data not found. Please run sf_data_sampler.py first.")
        print("Extracted batch data not found. Please run sf_data_sampler.py first.")
        
        return

    # --------------------------------------------------
    # Fetch selected fields live from Salesforce
    # --------------------------------------------------
    # print("⚡ Fetching selected fields live from Salesforce...")
    print("Fetching selected fields live from Salesforce...")
    live_df = fetch_live_field_values(object_name, selected_fields)
    print(live_df.head())
    print(live_df.columns)

    # --------------------------------------------------
    # Merge batch + live data
    # --------------------------------------------------
    field_values = pd.concat(
        [field_values, live_df],
        ignore_index=True
    )

    # --------------------------------------------------
    # Build Field Health
    # --------------------------------------------------
    field_health_360 = build_field_health_360(
        field_values,
        field_metadata
    )


    # ==================================================
    # STEP 6: Analyze ONLY Selected Fields
    # ==================================================
    results = []

    for field in selected_fields:
        result = get_field_health(
            object_name=object_name,
            field_name=field,
            field_health_360_df=field_health_360
        )

        if isinstance(result, str):
            print(f"⚠️ Skipping {field}: {result}")
            continue

        results.append(result)

    if not results:
        # print("❌ No valid results generated")
        print("No valid results generated")
        return

    final_df = pd.concat(results, ignore_index=True)

    # print("\n📊 Field Health Results:\n")
    print("\nField Health Results:\n")
    print(final_df)

    # ==================================================
    # STEP 7: Optional Write Back to Salesforce
    # ==================================================
    write_back = input(
        "\nWrite field health results back to Salesforce? (y/n): "
    ).strip().lower()

    if write_back == "y":
        write_field_health_to_salesforce(final_df)
        # print("✅ Field health data successfully written to Salesforce")
        print("Field health data successfully written to Salesforce")
    else:
        # print("ℹ️ Write-back skipped")
        print("Write-back skipped")

    # print("\n🎉 Done!")
    print("\nDone!")



if __name__ == "__main__":
    main()


# def run_from_ui(object_name, fields_list):
# def run_from_ui(object_name, fields_list, write_back=False):

#     import pandas as pd
#     from src.load.field_health_360 import build_field_health_360, get_field_health
#     from src.load.write_field_health_to_sf import write_field_health_to_salesforce
#     from src.extract.live_field_fetcher import fetch_live_field_values

#     print("🚀 Running Field Health")
#     print("Object:", object_name)
#     print("Fields:", fields_list)
#     print("Write back:", write_back)

#     # --------------------------------------------------
#     # 1️⃣ Base dataframe from UI
#     # --------------------------------------------------
#     base_fields_df = pd.DataFrame({
#         "object_name": [object_name] * len(fields_list),
#         "field_name": fields_list
#     })

#     # --------------------------------------------------
#     # 2️⃣ Load raw data
#     # --------------------------------------------------
#     field_values = pd.read_csv("data/raw/field_values.csv")
#     field_metadata = pd.read_csv("data/raw/field_metadata.csv")

#     # Fetch live Salesforce values
#     live_df = fetch_live_field_values(object_name, fields_list)

#     field_values = pd.concat(
#         [field_values, live_df],
#         ignore_index=True
#     )

#     # --------------------------------------------------
#     # 3️⃣ BUILD FIELD HEALTH (THIS WAS MISSING ❌)
#     # --------------------------------------------------
#     field_health_360 = build_field_health_360(
#         field_values,
#         field_metadata
#     )

#     # --------------------------------------------------
#     # 4️⃣ LEFT JOIN → keep ALL UI fields
#     # --------------------------------------------------
#     field_health_360 = base_fields_df.merge(
#         field_health_360,
#         on=["object_name", "field_name"],
#         how="left"
#     )

#     # --------------------------------------------------
#     # 5️⃣ Fill missing metrics (VERY IMPORTANT)
#     # --------------------------------------------------
#     metric_defaults = {
#         "population_rate": 0.0,
#         "freshness_score": 0.0,
#         "entropy_score": 0.0,
#         "volatility_score": 0.0,
#         "field_health_score": 0.0
#     }

#     for col, default_val in metric_defaults.items():
#         if col in field_health_360.columns:
#             field_health_360[col] = field_health_360[col].fillna(default_val)

#     if "health_category" in field_health_360.columns:
#         field_health_360["health_category"] = field_health_360["health_category"].fillna("Unknown")

#     if "recommendation" in field_health_360.columns:
#         field_health_360["recommendation"] = field_health_360["recommendation"].fillna("No analysis available")

#     # --------------------------------------------------
#     # 6️⃣ Build result rows
#     # --------------------------------------------------
#     results = []

#     for field in fields_list:
#         result = get_field_health(
#             object_name=object_name,
#             field_name=field,
#             field_health_360_df=field_health_360
#         )

#         if not isinstance(result, str):
#             results.append(result)

#     if not results:
#         return None

#     final_df = pd.concat(results, ignore_index=True)

#     # --------------------------------------------------
#     # 7️⃣ Write back ONLY IF UI asked
#     # --------------------------------------------------
#     if write_back:
#         print("📤 Writing to Salesforce...")
#         write_field_health_to_salesforce(final_df)

#     print("Rows to write:", len(final_df))
#     print(final_df[["object_name", "field_name"]])

#     return final_df


def run_from_ui(object_name, fields_list, write_back=False):

    import pandas as pd
    from src.load.field_health_360 import build_field_health_360, get_field_health
    from src.load.write_field_health_to_sf import write_field_health_to_salesforce
    from src.extract.live_field_fetcher import fetch_live_field_values

    # -----------------------------------------------------
    # Create base dataframe from UI selection
    # -----------------------------------------------------
    base_fields_df = pd.DataFrame({
        "object_name": [object_name] * len(fields_list),
        "field_name": fields_list
    })

    # -----------------------------------------------------
    # Load batch data
    # -----------------------------------------------------
    field_values = pd.read_csv("data/raw/field_values.csv")
    field_metadata = pd.read_csv("data/raw/field_metadata.csv")

    # -----------------------------------------------------
    # Fetch selected fields live from Salesforce
    # -----------------------------------------------------
    live_df = fetch_live_field_values(object_name, fields_list)

    field_values = pd.concat(
        [field_values, live_df],
        ignore_index=True
    )

    # -----------------------------------------------------
    # Build field health dataset
    # -----------------------------------------------------
    field_health_360 = build_field_health_360(
        field_values,
        field_metadata
    )

    # -----------------------------------------------------
    # Merge only selected UI fields
    # -----------------------------------------------------
    field_health_360 = base_fields_df.merge(
        field_health_360,
        on=["object_name", "field_name"],
        how="left"
    )

    # -----------------------------------------------------
    # Fill metric defaults
    # -----------------------------------------------------
    metric_defaults = {
        "population_rate": 0.0,
        "freshness_score": 0.0,
        "entropy_score": 0.0,
        "volatility_score": 0.0,
        "field_health_score": 0.0
    }

    for col, default_val in metric_defaults.items():
        if col in field_health_360.columns:
            field_health_360[col] = field_health_360[col].fillna(default_val)

    if "recommendation" in field_health_360.columns:
        field_health_360["recommendation"] = field_health_360["recommendation"].fillna("No analysis available")

    # -----------------------------------------------------
    # Build results list
    # -----------------------------------------------------
    results = []

    for field in fields_list:
        result = get_field_health(
            object_name=object_name,
            field_name=field,
            field_health_360_df=field_health_360
        )

        if not isinstance(result, str):
            results.append(result)

    if not results:
        return None

    final_df = pd.concat(results, ignore_index=True)

    # =====================================================
    # 🔥 ENTERPRISE CATEGORY ENGINE (FIXED LOGIC)
    # =====================================================
    def assign_category(score):
        if score < 40:
            return "Risky"
        elif score < 70:
            return "Moderate"
        else:
            return "Healthy"

    final_df["health_category"] = final_df["field_health_score"].apply(assign_category)

    # -----------------------------------------------------
    # Debug Logs
    # -----------------------------------------------------
    print("Rows to write:", len(final_df))
    print(final_df[["object_name", "field_name", "field_health_score", "health_category"]])

    # -----------------------------------------------------
    # Write to Salesforce if enabled
    # -----------------------------------------------------
    if write_back:
        print("📤 Writing to Salesforce...")
        write_field_health_to_salesforce(final_df)

    return final_df
