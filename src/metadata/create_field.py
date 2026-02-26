import requests
from src.utils.sf_connection import get_salesforce_connection

METADATA_API_VERSION = "59.0"


def api_name_to_label(api_name):
    """
    Converts API name to readable Salesforce label
    Example: Laptop_name__c → Laptop Name
    """
    return api_name.replace("__c", "").replace("_", " ").title()


def create_field(object_api_name, field_api_name, field_type, extra=None):
    """
    Creates a custom field on a Salesforce custom object using Metadata API
    """

    # -------------------------
    # VALIDATION (CRITICAL)
    # -------------------------
    if not field_type:
        print(f"⚠️ No field type provided for {field_api_name}, defaulting to Text")
        field_type = "text"

    field_type = field_type.lower()

    # Salesforce already creates Name field
    if field_api_name.lower() == "name":
        print("ℹ️ Skipping standard Name field (already exists)")
        return

    if not field_api_name.endswith("__c"):
        field_api_name = f"{field_api_name}__c"

    label = api_name_to_label(field_api_name)

    sf = get_salesforce_connection()
    session_id = sf.session_id
    instance_url = sf.base_url.split("/services")[0]
    metadata_url = f"{instance_url}/services/Soap/m/{METADATA_API_VERSION}"

    # -------------------------
    # FIELD TYPE MAPPING
    # -------------------------
    if field_type == "text":
        field_xml = """
        <met:type>Text</met:type>
        <met:length>255</met:length>
        """

    elif field_type == "number":
        field_xml = """
        <met:type>Number</met:type>
        <met:precision>18</met:precision>
        <met:scale>0</met:scale>
        """

    elif field_type == "date":
        field_xml = "<met:type>Date</met:type>"

    elif field_type == "checkbox":
        field_xml = """
        <met:type>Checkbox</met:type>
        <met:defaultValue>false</met:defaultValue>
        """

    
    elif field_type == "picklist":
        if not extra or "values" not in extra:
            raise ValueError("❌ Picklist field requires values")

        values_xml = ""
        for v in extra["values"]:
            values_xml += f"""
            <met:value>
                <met:fullName>{v}</met:fullName>
                <met:label>{v}</met:label>
                <met:default>false</met:default>
            </met:value>
            """

        field_xml = f"""
        <met:type>Picklist</met:type>
        <met:valueSet>
            <met:valueSetDefinition>
                <met:sorted>false</met:sorted>
                {values_xml}
            </met:valueSetDefinition>
        </met:valueSet>
        """

    else:
        raise ValueError(f"❌ Unsupported field type: {field_type}")

    soap_body = f"""
    <env:Envelope xmlns:xsd="http://www.w3.org/2001/XMLSchema"
                  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                  xmlns:env="http://schemas.xmlsoap.org/soap/envelope/"
                  xmlns:met="http://soap.sforce.com/2006/04/metadata">
      <env:Header>
        <met:SessionHeader>
          <met:sessionId>{session_id}</met:sessionId>
        </met:SessionHeader>
      </env:Header>
      <env:Body>
        <met:create>
          <met:metadata xsi:type="met:CustomField">
            <met:fullName>{object_api_name}.{field_api_name}</met:fullName>
            <met:label>{label}</met:label>
            {field_xml}
          </met:metadata>
        </met:create>
      </env:Body>
    </env:Envelope>
    """

    headers = {
        "Content-Type": "text/xml",
        "SOAPAction": "create"
    }
    
    print(f"🚀 Creating field {field_api_name} on {object_api_name} ({field_type})")

    response = requests.post(metadata_url, data=soap_body, headers=headers)

    if response.status_code != 200:
        raise Exception(f"❌ Field creation failed: {response.text}")

    print(f"✅ Field {field_api_name} created successfully with label '{label}'")
