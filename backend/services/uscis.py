import os
import requests
import json
import asyncio
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
MOCK_DATA_PATH = os.path.join(BASE_DIR, 'backend', 'data', 'mock_cases.json')

async def fetch_all_cases():
    """
    Simulates fetching cases dynamically, but loads from a local JSON file 
    to avoid rate limiting issues against the USCIS Sandbox API during the demo.
    """
    # Simulate a small network delay to make it feel real
    await asyncio.sleep(0.5)
    
    try:
        with open(MOCK_DATA_PATH, 'r') as f:
            cases = json.load(f)
            return cases
    except Exception as e:
        print(f"Error loading mock data: {e}")
        return []
