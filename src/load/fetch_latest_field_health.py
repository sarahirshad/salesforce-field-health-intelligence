from simple_salesforce import Salesforce
import os

def fetch_latest_field_health(limit=20):
    sf = Salesforce(
        username=os.getenv("SF_USERNAME"),
        password=os.getenv("SF_PASSWORD"),
        security_token=os.getenv("SF_TOKEN")
    )

    query = f"""
    SELECT Object_Name__c,
           Field_Name__c,
           Field_Health_Score__c,
           Health_Category__c,
           Run_Timestamp__c
    FROM Field_Health__c
    ORDER BY CreatedDate DESC
    LIMIT {limit}
    """

    result = sf.query(query)
    return result["records"]
