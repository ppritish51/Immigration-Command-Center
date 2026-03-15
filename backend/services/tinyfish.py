import os
import httpx
import json
from dotenv import load_dotenv
from fastapi import Request

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

TINYFISH_API_KEY = os.getenv('TINYFISH_API_KEY')
# Public base URL for mockup pages — the TinyFish agent runs in a remote cloud browser,
# so localhost is unreachable. Set this to your ngrok/tunnel URL, e.g. https://abc123.ngrok-free.app
PUBLIC_BASE_URL = os.getenv('PUBLIC_BASE_URL', 'http://localhost:8000')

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
    Your objective is to navigate the USCIS AR-11 Change of Address portal and submit an address change on behalf of an applicant.

    The applicant data:
    - Receipt number: {receipt_number}
    - Old address: {old_address}
    - New address: {new_address}

    Follow these steps exactly:

    PAGE 1 — LOGIN (login.html):
    1. Fill the email field #username with "agent@lawfirm.com".
    2. Fill the password field #password with "demo1234".
    3. Click the #loginBtn button.
    Output: {{"status": "Signing in to myUSCIS..."}}

    PAGE 2 — FORM (form.html):
    4. Fill #lastName with the applicant's last name (parse from the address or use "Applicant").
    5. Fill #firstName with the applicant's first name (parse from the address or use "Test").
    6. Fill #dob with a valid date (e.g., "1990-01-15").
    7. Fill #newStreet, #newCity, #newState, #newZip with the new address: {new_address}.
    8. Fill #oldStreet, #oldCity, #oldState, #oldZip with the old address: {old_address}.
    9. Fill #receiptNumber1 with: {receipt_number}.
    10. Click #continueBtn.
    Output status updates: {{"status": "Filling personal information..."}}, {{"status": "Filling new address..."}}, {{"status": "Filling old address..."}}, etc.

    PAGE 3 — REVIEW (review.html):
    11. Verify the displayed data looks correct.
    12. Check the #certify checkbox.
    13. Type the applicant's full name in #eSignature.
    14. Click #submitBtn.
    Output: {{"status": "Reviewing and signing form..."}}

    PAGE 4 — CONFIRMATION (confirmation.html):
    15. Read the confirmation number displayed on the page.
    16. Capture a screenshot.
    Output: {{"status": "Address change submitted successfully."}}, then {{"result": "Success", "screenshot_url": "<url_if_any>"}}

    As you proceed, output continuous status updates in JSON format.
    """

    payload = {
         "url": f"{PUBLIC_BASE_URL}/static/mockups/ar11/login.html",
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
    You are an automation agent for the law firm '{g28_name}'.
    Your objective is to navigate the USCIS e-Request portal and submit a 'Non-Delivery of Card' inquiry.

    The case data:
    - Receipt number: {receipt_number}
    - Law firm / G-28 representative: {g28_name}

    Follow these steps exactly:

    PAGE 1 — INTRO (intro.html):
    1. The "Non-Delivery of Card" radio (#inquiryType) should already be pre-selected. Verify it is checked.
    2. Click the #continueBtn button.
    Output: {{"status": "Selecting inquiry type..."}}

    PAGE 2 — FORM (form.html):
    3. In Section 1, select the "Legal Representative" radio (#inquirerType2).
    4. In Section 2, fill #receiptNumber with: {receipt_number}.
    5. Select a form type from #formType (e.g., "I-765").
    6. In Section 3, fill #contactFirstName and #contactLastName by splitting '{g28_name}' (first word = first name, rest = last name).
    7. Fill #contactStreet with "123 Law Office Blvd", #contactCity with "Washington", select "DC" in #contactState, #contactZip with "20001".
    8. Fill #contactPhone with "(202) 555-0100", #contactEmail with "inquiries@lawfirm.com".
    9. In Section 4 (now visible), fill #firmName with '{g28_name}', check #g28Filed checkbox.
    10. Click #continueBtn.
    Output status updates: {{"status": "Filling case information..."}}, {{"status": "Filling contact details..."}}, etc.

    PAGE 3 — REVIEW (review.html):
    11. Verify the displayed data looks correct.
    12. Check the #certify checkbox.
    13. Click #submitBtn.
    Output: {{"status": "Reviewing and submitting inquiry..."}}

    PAGE 4 — CONFIRMATION (confirmation.html):
    14. Read the confirmation number displayed on the page (format NDC-XXXX-XXXX).
    15. Capture a screenshot.
    Output: {{"status": "e-Request submitted successfully."}}, then {{"result": "Success", "screenshot_url": "<url_if_any>"}}

    As you proceed, output continuous status updates in JSON format.
    """

    payload = {
         "url": f"{PUBLIC_BASE_URL}/static/mockups/erequest/intro.html",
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
    Your objective is to look up the full tracking history for a USPS tracking number.

    The tracking data:
    - Tracking number: {tracking_number}
    - USCIS Receipt (for context): {receipt_number}

    Follow these steps exactly:

    PAGE 1 — TRACKING SEARCH (tracking.html):
    1. Fill the #trackingInput field with: {tracking_number}.
    2. Click the #trackBtn button.
    Output: {{"status": "Entering tracking number..."}}

    PAGE 2 — RESULTS (results.html):
    3. Read the delivery status from #deliveryStatus.
    4. Read the delivery date/time from #deliveryDate.
    5. Read the delivery location from #deliveryLocation.
    6. Read how the package was left from #deliveryMethod.
    7. Capture a screenshot of the full results page.
    Output: {{"status": "Reading tracking results..."}}, then {{"result": "Delivered — <date>, <location>, <method>", "screenshot_url": "<url_if_any>"}}

    As you proceed, output continuous status updates in JSON format.
    """

    payload = {
         "url": f"{PUBLIC_BASE_URL}/static/mockups/usps/tracking.html",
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
