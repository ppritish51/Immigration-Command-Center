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
         "url": "http://localhost:8000/static/mockups/ar11/login.html",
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
    5. Pause for any security checks.
    
    # --- NEW MANUAL PAUSE CONTROLS ---
    SECURITY REVIEW PROTOCOL:
    If you encounter a website security check or verification screen, DO NOT click or attempt to solve it. 
    Instead, output {{"status": "Waiting for Human to complete verification in the video stream..."}} and do absolutely nothing. Wait indefinitely until the verification disappears from the page before resuming your tasks.
    
    SUBMIT PROTOCOL:
    Once all fields are completely filled out, DO NOT click the final 'Submit' button yourself. 
    Instead, output {{"status": "READY FOR HUMAN REVIEW. Please verify the form and manually click Submit in the video stream."}}. 
    Do absolutely nothing and wait indefinitely. Only capture your final screenshot and exit after you detect that a human has clicked submit and the Success page has loaded.
    
    As you proceed, output continuous status updates in JSON: {{"status": "Navigating to e-Request..."}}, etc.
    Respond with a final JSON result: {{"result": "Success", "screenshot_url": "<url_if_any>"}}
    """
    
    payload = {
         "url": "https://egov.uscis.gov/e-request/Intro.do",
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
    3. Pause for any intercepting modals or security layers.
    4. Extract the current delivery status, date, and location.
    5. Find out if the package was left with an individual or in a mailbox.
    6. Capture a screenshot of the delivery confirmation.

    # --- NEW MANUAL PAUSE CONTROLS ---
    SECURITY REVIEW PROTOCOL:
    If you encounter a website security check or verification screen, DO NOT click or attempt to solve it. 
    Instead, output {{"status": "Waiting for Human to complete verification in the video stream..."}} and do absolutely nothing. Wait indefinitely until the verification disappears from the page before resuming your tasks.
    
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
