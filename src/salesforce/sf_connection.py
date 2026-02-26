from dotenv import load_dotenv
load_dotenv()

import os
from simple_salesforce import Salesforce
from authlib.integrations.requests_client import OAuth2Session

def get_salesforce_connection():
    """
    Authenticate to Salesforce using JWT Bearer Flow
    """

    client_id = os.environ.get("SF_CLIENT_ID")
    username = os.environ.get("SF_USERNAME")
    private_key_path = os.environ.get("SF_PRIVATE_KEY_PATH")
    domain = os.environ.get("SF_DOMAIN", "login")

    if not all([client_id, username, private_key_path]):
        raise Exception("Missing Salesforce JWT environment variables")

    with open(private_key_path, "r") as key_file:
        private_key = key_file.read()

    session = OAuth2Session(client_id)

    token_url = f"https://{domain}.salesforce.com/services/oauth2/token"

    token = session.fetch_token(
        token_url=token_url,
        grant_type="urn:ietf:params:oauth:grant-type:jwt-bearer",
        assertion=create_jwt_assertion(client_id, username, private_key)
    )

    sf = Salesforce(
        instance_url=token["instance_url"],
        session_id=token["access_token"]
    )

    return sf


def create_jwt_assertion(client_id, username, private_key):
    import jwt
    import time

    payload = {
        "iss": client_id,
        "sub": username,
        "aud": "https://login.salesforce.com",
        "exp": int(time.time()) + 300
    }

    encoded = jwt.encode(payload, private_key, algorithm="RS256")
    return encoded


# ----------------------------------------------------------------------------------------------------------------------

# LAtest code

# from dotenv import load_dotenv
# load_dotenv()

# import os
# from simple_salesforce import Salesforce
# from authlib.integrations.requests_client import OAuth2Session
# import jwt
# import time

# def get_salesforce_connection():

#     client_id = os.environ.get("SF_CLIENT_ID")
#     username = os.environ.get("SF_USERNAME")
#     private_key_path = os.environ.get("SF_PRIVATE_KEY_PATH")
#     domain = os.environ.get("SF_DOMAIN", "login")

#     print("SF_CLIENT_ID:", client_id)
#     print("SF_USERNAME:", username)
#     print("SF_DOMAIN:", domain)
#     print("SF_PRIVATE_KEY_PATH:", private_key_path)

#     if not all([client_id, username, private_key_path]):
#         raise Exception("Missing Salesforce JWT environment variables")

#     with open(private_key_path, "r") as f:
#         private_key = f.read()

#     session = OAuth2Session(client_id)

#     token_url = f"https://{domain}.salesforce.com/services/oauth2/token"

#     assertion = create_jwt_assertion(
#         client_id,
#         username,
#         private_key,
#         domain
#     )

#     token = session.fetch_token(
#         token_url=token_url,
#         grant_type="urn:ietf:params:oauth:grant-type:jwt-bearer",
#         assertion=assertion
#     )

#     print("TOKEN RESPONSE:", token)

#     sf = Salesforce(
#         instance_url=token["instance_url"],
#         session_id=token["access_token"]
#     )

#     return sf


# def create_jwt_assertion(client_id, username, private_key, domain):

#     payload = {
#         "iss": client_id,
#         "sub": username,
#         "aud": f"https://{domain}.salesforce.com",
#         "exp": int(time.time()) + 300
#     }

#     return jwt.encode(payload, private_key, algorithm="RS256")

