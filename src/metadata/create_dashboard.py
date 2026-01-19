import requests
from src.utils.sf_connection import get_salesforce_connection

METADATA_API_VERSION = "59.0"


def create_field_health_dashboard():
    """
    Creates an EMPTY Salesforce Dashboard container
    (Charts/components added later via UI)
    """

    sf = get_salesforce_connection()
    session_id = sf.session_id
    instance_url = sf.base_url.split("/services")[0]
    metadata_url = f"{instance_url}/services/Soap/m/{METADATA_API_VERSION}"

    print("📊 Creating Salesforce Field Health Dashboard (container only)...")

    dashboard_xml = f"""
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
          <met:metadata xsi:type="met:Dashboard">
            <met:fullName>Field_Health_Overview</met:fullName>
            <met:title>Field Health Overview</met:title>
            <met:description>
              Auto-generated dashboard container for Salesforce Field Health Intelligence
            </met:description>

            <met:dashboardType>SpecifiedUser</met:dashboardType>

            <!-- REQUIRED VISUAL METADATA -->
            <met:backgroundStartColor>#FFFFFF</met:backgroundStartColor>
            <met:backgroundEndColor>#FFFFFF</met:backgroundEndColor>
            <met:backgroundFadeDirection>Diagonal</met:backgroundFadeDirection>

            <met:textColor>#000000</met:textColor>
            <met:titleColor>#000000</met:titleColor>
            <met:titleSize>14</met:titleSize>

          </met:metadata>
        </met:create>
      </env:Body>
    </env:Envelope>
    """

    headers = {
        "Content-Type": "text/xml",
        "SOAPAction": "create"
    }

    response = requests.post(metadata_url, data=dashboard_xml, headers=headers)

    if response.status_code != 200:
        print("⚠️ Dashboard creation failed")
        print(response.text)
        return

    print("✅ Salesforce Field Health Dashboard created successfully (empty)")
