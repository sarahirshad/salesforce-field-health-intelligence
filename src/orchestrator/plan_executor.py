from src.metadata.create_object import create_custom_object
from src.metadata.create_field import create_field


def execute_plan(plan: dict):
    print("\n🚀 Executing Salesforce Setup Plan (LIVE MODE)\n")

    objects = plan.get("objects", [])

    if not objects:
        print("⚠️ No objects found in plan")
        return

    for obj in objects:
        obj_label = obj["label"]
        obj_api = obj["api_name"]

        print(f"\n📦 Creating Custom Object: {obj_label} ({obj_api})")

        try:
            create_custom_object(
                object_api_name=obj_api,
                label=obj_label,
                plural_label=f"{obj_label}s"
            )
        except Exception as e:
            print(f"⚠️ Object may already exist: {e}")

        fields = obj.get("fields", [])

        for field in fields:
            try:
                create_field(
                    object_api_name=obj_api,
                    field_api_name=field["api_name"],
                    label=field["label"],
                    field_type=field.get("type")  # SAFE
                )
            except Exception as e:
                print(f"❌ Failed to create field {field['api_name']}: {e}")

    print("\n✅ Plan execution completed successfully in Salesforce")
