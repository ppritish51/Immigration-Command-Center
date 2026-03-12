import os
import requests
import json
import asyncio
from dotenv import load_dotenv

# Load env variables from the root folder
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

USCIS_CLIENT_ID = os.getenv('USCIS_CLIENT_ID')
USCIS_CLIENT_SECRET = os.getenv('USCIS_CLIENT_SECRET')
USCIS_AUTH_URL = os.getenv('USCIS_AUTH_URL')
USCIS_CASE_STATUS_URL = os.getenv('USCIS_CASE_STATUS_URL')

# Using the specific mix of cases to demonstrate different UI states
DEMO_RECEIPTS = [
    "LIN9999106501", # Case Was Received (No Action)
    "EAC9999103408", # Card Was Mailed (Upcoming: USPS Claim)
    "EAC9999103426", # Document Mailed But Not Received (Active: AR-11)
    "SRC9999102777", # Case Was Approved (Upcoming: Download Notice)
    "SRC9999132706", # Travel Authorization Decision (Upcoming: I-94 Pull)
    "EAC9999103404", # Approved (Random padding case)
    "LIN9999106498", # Approved (Random padding case)
]

def get_token():
    try:
        response = requests.post(USCIS_AUTH_URL, data={'grant_type': 'client_credentials'}, auth=(USCIS_CLIENT_ID, USCIS_CLIENT_SECRET), timeout=5)
        if response.status_code == 200:
            return response.json().get('access_token')
    except Exception as e:
        print(f"Error authenticating with USCIS: {e}")
    return None

def fetch_single_case(token, receipt_number):
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json'
    }
    try:
        res = requests.get(f"{USCIS_CASE_STATUS_URL}/{receipt_number}", headers=headers, timeout=5)
        if res.status_code == 200:
            return res.json()
        
        # Fallback query param style
        res2 = requests.get(f"{USCIS_CASE_STATUS_URL}?receiptNumber={receipt_number}", headers=headers, timeout=5)
        if res2.status_code == 200:
            return res2.json()
    except Exception as e:
        print(f"Error fetching {receipt_number}: {e}")
        
    return None

async def fetch_all_cases():
    """
    Simulates an async batch fetch of all a law firm's active cases.
    We use synchronous requests wrapped in asyncio.to_thread for simplicity in this MVP.
    """
    token = await asyncio.to_thread(get_token)
    if not token:
        print("Failed to get USCIS token.")
        return []

    cases = []
    # Fetch cases concurrently
    tasks = [asyncio.to_thread(fetch_single_case, token, r) for r in DEMO_RECEIPTS]
    results = await asyncio.gather(*tasks)

    for i, res in enumerate(results):
        receipt_num = DEMO_RECEIPTS[i]
        if res and 'case_status' in res:
            cs = res['case_status']
            cases.append({
                "receipt_number": receipt_num,
                "form_type": cs.get('formType', 'Unknown'),
                "status_title": cs.get('current_case_status_text_en', 'Unknown'),
                "status_desc": cs.get('current_case_status_desc_en', ''),
                "submitted_date": cs.get('submittedDate', '')
            })
        else:
             cases.append({
                "receipt_number": receipt_num,
                "form_type": "Error",
                "status_title": "Api Error",
                "status_desc": "Could not fetch status.",
                "submitted_date": ""
            })
            
    return cases
