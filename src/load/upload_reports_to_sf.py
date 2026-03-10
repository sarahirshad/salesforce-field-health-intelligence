from src.utils.sf_connection import get_salesforce_connection
import base64


def upload_report_to_salesforce(file_path, title):

    sf = get_salesforce_connection()

    with open(file_path, "rb") as f:
        file_data = f.read()

    encoded_file = base64.b64encode(file_data).decode()

    content_version = {
        "Title": title,
        "PathOnClient": file_path,
        "VersionData": encoded_file
    }

    result = sf.ContentVersion.create(content_version)

    print(f"📂 Uploaded {title} to Salesforce")

    return result