from src.utils.sf_connection import get_salesforce_connection


# def get_object_fields(object_name):
#     """
#     Returns ALL fields (standard + custom) for an object
#     """

#     sf = get_salesforce_connection()

#     try:
#         desc = sf.__getattr__(object_name).describe()
#         fields = []

#         for f in desc["fields"]:
#             fields.append({
#                 "label": f["label"],
#                 "api_name": f["name"],
#                 "type": f["type"]
#             })

#         return fields

#     except Exception as e:
#         print(f"❌ Unable to fetch fields for {object_name}: {e}")
#         return []
# -----------------------------------------
# Step 1: Get ONLY Business Objects in Org
# -----------------------------------------

def get_object_fields(object_name):
    """
    Returns ALL fields (standard + custom) for an object
    """

    sf = get_salesforce_connection()

    try:
        desc = sf.__getattr__(object_name).describe()
        fields = []

        for f in desc["fields"]:

            if not f.get("queryable", True):
                continue

            fields.append({
                "label": f["label"],
                "api_name": f["name"],
                "type": f["type"]
            })

        return fields

    except Exception as e:
        print(f"❌ Unable to fetch fields for {object_name}: {e}")
        return []