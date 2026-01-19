import requests
from src.utils.sf_connection import get_salesforce_connection

METADATA_API_VERSION = "59.0"


def create_custom_object(object_api_name, label=None, plural_label=None):
    if not label:
        label = object_api_name.replace("__c", "")

    if not plural_label:
        plural_label = label + "s"

    sf = get_salesforce_connection()

    session_id = sf.session_id
    instance_url = sf.base_url.split("/services")[0]
    metadata_url = f"{instance_url}/services/Soap/m/{METADATA_API_VERSION}"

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
          <met:metadata xsi:type="met:CustomObject">
            <met:fullName>{object_api_name}</met:fullName>
            <met:label>{label}</met:label>
            <met:pluralLabel>{plural_label}</met:pluralLabel>
            <met:deploymentStatus>Deployed</met:deploymentStatus>
            <met:sharingModel>ReadWrite</met:sharingModel>

            <met:nameField>
              <met:type>Text</met:type>
              <met:label>Name</met:label>
            </met:nameField>

          </met:metadata>
        </met:create>
      </env:Body>
    </env:Envelope>
    """

    headers = {
        "Content-Type": "text/xml",
        "SOAPAction": "create"
    }

    response = requests.post(metadata_url, data=soap_body, headers=headers)

    if response.status_code != 200:
        raise Exception(f"Object creation failed: {response.text}")

    print(f"✅ Custom Object {object_api_name} created successfully")
