# from datetime import datetime
# from src.utils.sf_connection import get_salesforce_connection
 
# # def write_field_health_to_salesforce(df):
# def write_field_health_to_salesforce(field_health_df, object_name=None, field_name=None):
#     sf = get_salesforce_connection()
#     RUN_TS = datetime.utcnow().isoformat()
 
#     records = []
#     for _, row in field_health_df.iterrows():
#         records.append({
#             "Name": f"{row['object_name']}.{row['field_name']}",
#             "Object_Name__c": row["object_name"],
#             "Field_Name__c": row["field_name"],
#             "Population_Rate__c": round(row["population_rate"], 2),
#             "Freshness_Score__c": round(row["freshness_score"], 2),
#             "Entropy_Score__c": round(row["entropy_score"], 2),
#             "Volatility_Score__c": round(row["volatility_score"], 2),
#             "Field_Health_Score__c": round(row["field_health_score"], 2),
#             "Health_Category__c": row["health_category"],
#             "Recommendation__c": row["recommendation"],
#             "Run_Timestamp__c": RUN_TS,
#             "Is_Latest_Run__c": True
# })
 
#     sf.bulk.Field_Health__c.insert(records)
#     print(f"✅ Inserted {len(records)} field health records into Salesforce")


# -------------------------Updated code--------------------------------


from datetime import datetime
from src.utils.sf_connection import get_salesforce_connection


def write_field_health_to_salesforce(field_health_df):

    sf = get_salesforce_connection()

    RUN_TS = datetime.utcnow().isoformat()

    records = []

    for _, row in field_health_df.iterrows():
        records.append({
            "Name": f"{row['object_name']}.{row['field_name']}",
            "Object_Name__c": row["object_name"],
            "Field_Name__c": row["field_name"],
            "Population_Rate__c": round(row["population_rate"], 2),
            "Freshness_Score__c": round(row["freshness_score"], 2),
            "Entropy_Score__c": round(row["entropy_score"], 2),
            "Volatility_Score__c": round(row["volatility_score"], 2),
            "Field_Health_Score__c": round(row["field_health_score"], 2),
            "Health_Category__c": row["health_category"],
            "Recommendation__c": row["recommendation"],
            "Run_Timestamp__c": RUN_TS,
            "Is_Latest_Run__c": True
        })

    print("📤 Writing to Salesforce (REST API)...")

    success_count = 0

    for rec in records:
        res = sf.Field_Health__c.create(rec)

        if res.get("success"):
            success_count += 1

    print(f"✅ Inserted {success_count} field health records into Salesforce")

