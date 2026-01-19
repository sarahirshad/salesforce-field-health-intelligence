import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd

from src.load.field_health_360 import build_field_health_360, get_field_health
from src.load.write_field_health_to_sf import write_field_health_to_salesforce
from src.metadata.field_validator import field_exists
from src.metadata.create_field import create_field
from src.metadata.create_object import create_custom_object



def main():
    print("\n🔍 Salesforce Field Health Lookup\n")


    # ------------------------------------
    # STEP 1: Optional Dynamic object Creation
    # ------------------------------------

    create_object = input(
    "Do you want to create a new Salesforce object? (y/n): "
).strip().lower()

    if create_object == "y":
     obj_name = input(
        "Enter Custom Object API Name (must end with __c): "
    ).strip()

    if not obj_name.endswith("__c"):
        print("❌ Custom object must end with '__c'")
        return

    label = obj_name.replace("__c", "").replace("_", " ")
    plural = label + "s"

    print("🚀 Creating custom object in Salesforce...")
    create_custom_object(obj_name, label, plural)

    print("⏳ Waiting for Salesforce metadata propagation...")
    import time
    time.sleep(40)



    # ------------------------------------
    # STEP 1.2: Optional Dynamic Field Creation
    # ------------------------------------
    create_new_field = input(
        "Do you want to create a new Salesforce field? (y/n): "
    ).strip().lower()

    if create_new_field == "y":
        object_name = input(
            "Enter Object API Name (e.g. Teacher__c): "
        ).strip()

        field_name = input(
            "Enter New Field API Name (must end with __c): "
        ).strip()

        field_type = input(
            "Enter Field Type (Text / Number / Picklist / Checkbox / Date): "
        ).strip().lower()

        if not object_name or not field_name or not field_type:
            print("❌ Object name, field name, and field type are required")
            return

        if not field_name.endswith("__c"):
            print("❌ Custom field API name must end with '__c'")
            return

        extra = None
        if field_type == "picklist":
            values = input(
                "Enter Picklist Values (comma separated): "
            ).split(",")

            extra = {"values": [v.strip() for v in values if v.strip()]}

            if not extra["values"]:
                print("❌ Picklist must have at least one value")
                return

        if field_exists(object_name, field_name):
            print("⚠️ Field already exists in Salesforce")
        else:
            print("🚀 Creating field in Salesforce...")
            create_field(object_name, field_name, field_type, extra)
            print("⏳ Waiting for Salesforce metadata propagation...")
            time.sleep(30)


    # ------------------------------------
    # STEP 2: Ask which field to analyze
    # ------------------------------------
    object_name = input(
        "\nEnter Object Name to analyze (e.g. Account): "
    ).strip()

    field_name = input(
        "Enter Field API Name to analyze (e.g. Name or Experience__c): "
    ).strip()
import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd

from src.load.field_health_360 import build_field_health_360, get_field_health
from src.load.write_field_health_to_sf import write_field_health_to_salesforce
from src.metadata.field_validator import field_exists
from src.metadata.create_field import create_field
from src.metadata.create_object import create_custom_object
from src.metadata.create_dashboard import create_field_health_dashboard


def main():
    print("\n🔍 Salesforce Field Health Lookup\n")

    # ------------------------------------
    # STEP 1: Optional Dynamic Object Creation
    # ------------------------------------
    create_object = input(
        "Do you want to create a new Salesforce object? (y/n): "
    ).strip().lower()

    if create_object == "y":
        obj_name = input(
            "Enter Custom Object API Name (must end with __c): "
        ).strip()

        if not obj_name.endswith("__c"):
            print("❌ Custom object must end with '__c'")
            return

        label = obj_name.replace("__c", "").replace("_", " ")
        plural = label + "s"

        print("🚀 Creating custom object in Salesforce...")
        create_custom_object(obj_name, label, plural)

        print("⏳ Waiting for Salesforce metadata propagation...")
        time.sleep(40)

    # ------------------------------------
    # STEP 1.2: Optional Dynamic Field Creation
    # ------------------------------------
    create_new_field = input(
        "Do you want to create a new Salesforce field? (y/n): "
    ).strip().lower()

    if create_new_field == "y":
        object_name = input(
            "Enter Object API Name (e.g. Teacher__c): "
        ).strip()

        field_name = input(
            "Enter New Field API Name (must end with __c): "
        ).strip()

        field_type = input(
            "Enter Field Type (Text / Number / Picklist / Checkbox / Date): "
        ).strip().lower()

        if not object_name or not field_name or not field_type:
            print("❌ Object name, field name, and field type are required")
            return

        if not field_name.endswith("__c"):
            print("❌ Custom field API name must end with '__c'")
            return

        extra = None
        if field_type == "picklist":
            values = input(
                "Enter Picklist Values (comma separated): "
            ).split(",")

            extra = {"values": [v.strip() for v in values if v.strip()]}

            if not extra["values"]:
                print("❌ Picklist must have at least one value")
                return

        if field_exists(object_name, field_name):
            print("⚠️ Field already exists in Salesforce")
        else:
            print("🚀 Creating field in Salesforce...")
            create_field(object_name, field_name, field_type, extra)
            print("⏳ Waiting for Salesforce metadata propagation...")
            time.sleep(30)

    # ------------------------------------
    # STEP 2: Ask Which Field to Analyze
    # ------------------------------------
    object_name = input(
        "\nEnter Object Name to analyze (e.g. Account): "
    ).strip()

    field_name = input(
        "Enter Field API Name to analyze (e.g. Name or Experience__c): "
    ).strip()

    if not object_name or not field_name:
        print("❌ Object name and field name are required")
        return

    # ------------------------------------
    # STEP 3: Load Extracted Salesforce Data
    # ------------------------------------
    field_values = pd.read_csv("data/raw/field_values.csv")
    field_metadata = pd.read_csv("data/raw/field_metadata.csv")

    # ------------------------------------
    # STEP 4: Build Field Health 360
    # ------------------------------------
    field_health_360 = build_field_health_360(
        field_values,
        field_metadata
    )

    # ------------------------------------
    # STEP 5: Show ONLY Requested Field
    # ------------------------------------
    result = get_field_health(
        object_name=object_name,
        field_name=field_name,
        field_health_360_df=field_health_360
    )

    print("\n📊 Field Health Result:\n")
    print(result)

    if isinstance(result, str):
        return

    filtered_for_sf = result.copy()

    # ------------------------------------
    # STEP 6: Optional Write Back to Salesforce
    # ------------------------------------
    write_back = input(
        "\nWrite this field health result back to Salesforce? (y/n): "
    ).strip().lower()

    if write_back == "y":
        write_field_health_to_salesforce(
            filtered_for_sf,
            object_name,
            field_name
        )
        print("✅ Field health data successfully written to Salesforce")
    else:
        print("ℹ️ Write-back skipped")

    # ------------------------------------
    # STEP 7: Optional Dashboard Creation
    # ------------------------------------
    create_dash = input(
        "\nDo you want to create a Salesforce dashboard for Field Health? (y/n): "
    ).strip().lower()

    if create_dash == "y":
        create_field_health_dashboard()
    else:
        print("ℹ️ Dashboard creation skipped")


if __name__ == "__main__":
    main()
