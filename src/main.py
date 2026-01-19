from utils.sf_connection import get_salesforce_connection

def test_connection():
    sf = get_salesforce_connection()
    result = sf.query("SELECT Id, Name FROM Organization LIMIT 1")
    print("Connected to Salesforce Org:")
    print(result["records"][0]["Name"])

if __name__ == "__main__":
    test_connection()
