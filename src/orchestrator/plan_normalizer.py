def normalize_plan(plan: dict) -> dict:
    """
    Makes AI-generated plan Salesforce-safe
    """

    for obj in plan.get("objects", []):
        obj["api_name"] = ensure_object_api(obj["api_name"])

        for field in obj.get("fields", []):
            field["api_name"] = ensure_field_api(field["api_name"])
            field["label"] = field.get("label") or prettify_label(field["api_name"])
            field["type"] = normalize_type(field["type"])

    return plan


def ensure_object_api(name):
    return name if name.endswith("__c") else f"{name}__c"


def ensure_field_api(name):
    if name.lower() == "name":
        return "Name"
    return name if name.endswith("__c") else f"{name}__c"


def normalize_type(field_type):
    mapping = {
        "text": "Text",
        "string": "Text",
        "number": "Number",
        "int": "Number",
        "integer": "Number",
        "date": "Date"
    }
    return mapping.get(field_type.lower(), "Text")


def prettify_label(api_name):
    return api_name.replace("__c", "").replace("_", " ").title()
