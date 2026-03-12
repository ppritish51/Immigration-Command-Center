import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

CLIENT_ID = os.getenv("USCIS_CLIENT_ID")
CLIENT_SECRET = os.getenv("USCIS_CLIENT_SECRET")
AUTH_URL = os.getenv("USCIS_AUTH_URL", "https://api-int.uscis.gov/oauth/accesstoken")
CASE_STATUS_URL = os.getenv("USCIS_CASE_STATUS_URL", "https://api-int.uscis.gov/case-status")

def get_access_token():
    print("Fetching access token...")
    # OAuth 2.0 Client Credentials Flow
    # Depending on the API, credentials can be sent in the header (Basic Auth) or in the body.
    # We will try both common approaches. Usually, application/x-www-form-urlencoded with client_id and client_secret is used.
    # Try Basic Auth
    data = {
        "grant_type": "client_credentials"
    }
    
    try:
        response = requests.post(AUTH_URL, data=data, auth=(CLIENT_ID, CLIENT_SECRET))
        response.raise_for_status()
        token_data = response.json()
        print("Success! Access token retrieved.")
        return token_data.get("access_token")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching access token: {e}")
        if response is not None:
            print(f"Response: {response.text}")
        return None

def get_case_status(access_token, receipt_number):
    print(f"\nFetching status for receipt number: {receipt_number}")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json"
    }
    
    # The API might expect the receipt number in the URL path or query params.
    # We will assume path first: /case-status/{receipt_number} based on common patterns.
    # Alternatively, it could be a POST request or passed as a query string ?receiptNumber=...
    # Let's try the path method.
    url = f"{CASE_STATUS_URL}/{receipt_number}"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        print("Success! Case status retrieved:")
        print(response.json())
    except requests.exceptions.RequestException as e:
        print(f"Error fetching case status: {e}")
        if response is not None:
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text}")

        # Fallback: Try query params
        print("\nTrying with query params instead...")
        url_query = f"{CASE_STATUS_URL}?receiptNumber={receipt_number}"
        try:
            response_q = requests.get(url_query, headers=headers)
            response_q.raise_for_status()
            print("Success! Case status retrieved:")
            print(response_q.json())
        except requests.exceptions.RequestException as eq:
            print(f"Error fetching case status with query params: {eq}")
            if response_q is not None:
                print(f"Response text: {response_q.text}")


if __name__ == "__main__":
    if not CLIENT_ID or not CLIENT_SECRET:
        print("Error: USCIS_CLIENT_ID and USCIS_CLIENT_SECRET must be set in .env")
        exit(1)
        
    token = get_access_token()
    if token:
        # Using a staging receipt number from the docs:
        # EAC9999103403
        get_case_status(token, "EAC9999103403")
