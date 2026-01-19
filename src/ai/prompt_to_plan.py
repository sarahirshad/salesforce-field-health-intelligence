import json
import re

def prompt_to_plan(prompt: str) -> dict:
    """
    Converts user prompt into a structured Salesforce execution plan
    """

    plan = {
        "app": None,
        "objects": [],
        "reports": [],
        "dashboard": None
    }

    prompt_lower = prompt.lower()

    # ------------------------
    # APP DETECTION
    # ------------------------
    app_match = re.search(r"app (named|called)?\s*(\w+)", prompt_lower)
    if app_match:
        app_name = app_match.group(2).capitalize()
        plan["app"] = {
            "label": app_name,
            "api_name": app_name
        }

    # ------------------------
    # OBJECT DETECTION
    # ------------------------
    object_matches = re.findall(r"object[s]?\s*(called|named)?\s*([\w\s,]+)", prompt_lower)

    if object_matches:
        objects_raw = object_matches[0][1]
        objects = [o.strip() for o in objects_raw.split(",")]

        for obj in objects:
            label = obj.capitalize()
            api_name = f"{label}__c"

            plan["objects"].append({
                "label": label,
                "api_name": api_name,
                "fields": [
                    {
                        "label": f"{label} Name",
                        "api_name": "Name",
                        "type": "Text"
                    }
                ]
            })

    return plan
