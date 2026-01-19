import os
import time
import jwt
import requests
from simple_salesforce import Salesforce
from dotenv import load_dotenv

load_dotenv()

def get_salesforce_connection():
    """
    JWT Bearer OAuth authentication for Salesforce
    (Enterprise-grade, no SOAP, no browser)
    """
    client_id = os.getenv("SF_CLIENT_ID")
    username = os.getenv("SF_USERNAME")
    private_key_path = os.getenv("SF_PRIVATE_KEY_PATH")
    domain = os.getenv("SF_DOMAIN", "login")

    with open(private_key_path, "r") as key_file:
        private_key = key_file.read()

    payload = {
        "iss": client_id,
        "sub": username,
        "aud": f"https://{domain}.salesforce.com",
        "exp": int(time.time()) + 300
    }

    assertion = jwt.encode(payload, private_key, algorithm="RS256")

    token_url = f"https://{domain}.salesforce.com/services/oauth2/token"

    response = requests.post(
        token_url,
        data={
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion
        }
    )

    response.raise_for_status()
    token_data = response.json()

    sf = Salesforce(
        instance_url=token_data["instance_url"],
        session_id=token_data["access_token"]
    )

    return sf
