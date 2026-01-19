from src.utils.sf_connection import get_salesforce_connection

def field_exists(object_name, field_name):
    sf = get_salesforce_connection()

    try:
        desc = sf.__getattr__(object_name).describe()
        for f in desc["fields"]:
            if f["name"] == field_name:
                return True
        return False
    except Exception as e:
        raise Exception(f"Error describing object {object_name}: {e}")
