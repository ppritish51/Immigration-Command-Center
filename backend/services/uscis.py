import os
import requests
import json
import asyncio
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
MOCK_DATA_PATH = os.path.join(BASE_DIR, 'backend', 'data', 'mock_cases.json')

load_dotenv(os.path.join(BASE_DIR, '.env'))
USCIS_CLIENT_ID = os.getenv('USCIS_CLIENT_ID')
USCIS_CLIENT_SECRET = os.getenv('USCIS_CLIENT_SECRET')
USCIS_AUTH_URL = os.getenv('USCIS_AUTH_URL')
USCIS_CASE_STATUS_URL = os.getenv('USCIS_CASE_STATUS_URL')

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

def add_case_to_mock(case):
    try:
        with open(MOCK_DATA_PATH, 'r+') as f:
            cases = json.load(f)
            if not any(c['receipt_number'] == case['receipt_number'] for c in cases):
                cases.insert(0, case)
                f.seek(0)
                json.dump(cases, f, indent=4)
                f.truncate()
    except Exception as e:
        print(f"Error saving to mock data: {e}")

async def fetch_all_cases():
    """
    Simulates fetching cases dynamically, but loads from a local JSON file 
    to avoid rate limiting issues against the USCIS Sandbox API during the demo.
    """
    await asyncio.sleep(0.5)
    
    try:
        with open(MOCK_DATA_PATH, 'r') as f:
            cases = json.load(f)
            return cases
    except Exception as e:
        print(f"Error loading mock data: {e}")
        return []
