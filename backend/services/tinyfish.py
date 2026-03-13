import os
import httpx
import json
from dotenv import load_dotenv
from fastapi import Request

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

TINYFISH_API_KEY = os.getenv('TINYFISH_API_KEY')

async def stream_ar11_agent(receipt_number: str, old_address: str, new_address: str, request: Request):
    """
    An async generator that calls the TinyFish REST API with the AR-11 Automation prompt, 
    and yields the Server-Sent Events (SSE) back to the client.
    """
    url = "https://agent.tinyfish.ai/v1/automation/run-sse"
    headers = {
        "X-API-Key": TINYFISH_API_KEY,
        "Content-Type": "application/json"
    }
    
    # We craft a very specific, deterministic prompt for the agent.
    # We ask it to output clear status steps so the UI can look good.
    goal = f"""
    You are an automation agent for an Immigration Law Firm. 
    Your objective is to navigate the USCIS AR-11 Change of Address portal on behalf of an applicant.
    
    1. Navigate to the official USCIS Change of Address form.
    2. Read the warnings and select 'Yes' for 'Is this for a pending application'.
    3. The receipt number you need to update is: {receipt_number}.
    4. The old address is: {old_address}.
    5. The new address is: {new_address}.
    6. Fill all necessary fields as required. 
    7. Capture a screenshot of the final filled form before submission.
    
    As you proceed, output continuous status updates in JSON: {{"status": "Connecting to USCIS..."}}, {{"status": "Filling Old Address..."}}, etc.
    Respond with a final JSON result: {{"result": "Success", "screenshot_url": "<url_if_any>"}}
    """
    
    payload = {
         "url": "https://egov.uscis.gov/coa/displayCOAForm.do", # Or general USCIS tracking page
         "goal": goal
    }

    try:
        # Use httpx for async streaming HTTP requests
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as response:
                if response.status_code != 200:
                    yield f"data: {json.dumps({'error': f'TinyFish API error: {response.status_code}'})}\n\n"
                    return
                
                async for line in response.aiter_lines():
                    # If client disconnected, stop generating
                    if await request.is_disconnected():
                        print("Client disconnected, stopping agent stream.")
                        break
                        
                    if line:
                        # Forward the exact SSE data format to our frontend UI
                        yield f"{line}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

async def stream_erequest_agent(receipt_number: str, g28_name: str, request: Request):
    """
    An async generator that calls the TinyFish REST API for the e-Request Automation.
    """
    url = "https://agent.tinyfish.ai/v1/automation/run-sse"
    headers = {
        "X-API-Key": TINYFISH_API_KEY,
        "Content-Type": "application/json"
    }
    
    goal = f"""
    You are an automation agent for '{g28_name}'. 
    Your objective is to navigate to the USCIS e-Request portal and submit a 'Non-Delivery of Card' inquiry.
    
    1. Navigate to the official USCIS e-Request page.
    2. Read any warnings and proceed to the 'Non-Delivery of Card' form.
    3. The receipt number for the missing document is: {receipt_number}.
    4. Fill all necessary fields as required, representing the law firm '{g28_name}'.
    5. Bypass any CAPTCHA or security checks.
    6. Capture a screenshot of the final filled form before submission.
    
    As you proceed, output continuous status updates in JSON: {{"status": "Navigating to e-Request..."}}, etc.
    Respond with a final JSON result: {{"result": "Success", "screenshot_url": "<url_if_any>"}}
    """
    
    payload = {
         "url": "https://egov.uscis.gov/e-request/displayNDOForm.do", # USCIS Non-Delivery page
         "goal": goal
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as response:
                if response.status_code != 200:
                    yield f"data: {json.dumps({'error': f'TinyFish API error: {response.status_code}'})}\n\n"
                    return
                
                async for line in response.aiter_lines():
                    if await request.is_disconnected():
                        print("Client disconnected, stopping agent stream.")
                        break
                        
                    if line:
                        yield f"{line}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

async def stream_usps_agent(receipt_number: str, tracking_number: str, request: Request):
    """
    An async generator that calls the TinyFish REST API for USPS Package Tracking.
    """
    url = "https://agent.tinyfish.ai/v1/automation/run-sse"
    headers = {
        "X-API-Key": TINYFISH_API_KEY,
        "Content-Type": "application/json"
    }
    
    goal = f"""
    You are an integration agent tracking a high-value government document.
    Your objective is to navigate to USPS.com and pull the full tracking history for the provided number.
    
    1. Navigate to USPS.com.
    2. Enter tracking number: {tracking_number} into the search field. (USCIS Receipt for context: {receipt_number}).
    3. Bypass any intercepting modals or security layers.
    4. Extract the current delivery status, date, and location.
    5. Find out if the package was left with an individual or in a mailbox.
    6. Capture a screenshot of the delivery confirmation.
    
    As you proceed, output continuous status updates in JSON: {{"status": "Querying Tracking ID..."}}, etc.
    Respond with a final JSON result: {{"result": "Package status details...", "screenshot_url": "<url_if_any>"}}
    """
    
    payload = {
         "url": "https://tools.usps.com/go/TrackConfirmAction_input",
         "goal": goal
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as response:
                if response.status_code != 200:
                    yield f"data: {json.dumps({'error': f'TinyFish API error: {response.status_code}'})}\n\n"
                    return
                
                async for line in response.aiter_lines():
                    if await request.is_disconnected():
                        print("Client disconnected, stopping agent stream.")
                        break
                        
                    if line:
                        yield f"{line}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
