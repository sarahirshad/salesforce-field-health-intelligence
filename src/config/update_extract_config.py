import yaml
import os

CONFIG_PATH = "config/salesforce_extract_config.yaml"


def update_extract_config(object_name, selected_fields):
    """
    Silently ensures object + fields exist in config.
    No blocking. No return flags.
    """

    if not os.path.exists(CONFIG_PATH):
        base = {"objects": []}
        with open(CONFIG_PATH, "w") as f:
            yaml.safe_dump(base, f)

    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)

    objects = config.get("objects", [])

    obj = next((o for o in objects if o["name"] == object_name), None)

    if not obj:
        obj = {"name": object_name, "fields": []}
        objects.append(obj)

    for field in selected_fields:
        if field not in obj["fields"]:
            obj["fields"].append(field)

    config["objects"] = objects

    with open(CONFIG_PATH, "w") as f:
        yaml.safe_dump(config, f)
