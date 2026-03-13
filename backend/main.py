import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.services.uscis import fetch_all_cases, fetch_single_case, get_token, add_case_to_mock
from backend.services.tinyfish import stream_ar11_agent, stream_erequest_agent, stream_usps_agent
import asyncio

# Determine path robustly
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="Immigration Command Center")

# Mount Static Files (CSS, JS, Images)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Mount Templates
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


def get_agent_action_metadata(status_title: str):
    """
    Helper function to determine UI button state based on the exact USCIS Case Status
    """
    # 1. AR-11 Conditions
    if "Document Was Mailed But I Did Not Receive It" in status_title or "Returned To The Approving Office" in status_title:
        return {
            "label": "File AR-11 Address Change",
            "active": True,
            "action_id": "ar11",
            "tooltip": "Deploy Agent to file Form AR-11 dynamically"
        }
    # 2. e-Request Conditions (Mail Failure)
    elif "Returned To USCIS" in status_title or "Document Destroyed" in status_title or "Will Be Held For 180 Days" in status_title:
         return {
            "label": "File Non-Delivery e-Request",
            "active": True,
            "action_id": "e_request",
            "tooltip": "Deploy Agent to file an e-Request before document destruction"
        }
    # 3. USPS Tracking Conditions
    elif "Card Was Mailed" in status_title or "Travel Document Was Mailed" in status_title and "Did Not Receive" not in status_title:
        return {
            "label": "Track USPS Package",
            "active": True,
            "action_id": "usps_track",
            "tooltip": "Deploy Agent to fetch live USPS delivery coordinates"
        }
    # 4. Inactive / Upcoming conditions
    elif "Approved" in status_title:
        return {
            "label": "Download Notice (Upcoming)",
            "active": False,
            "action_id": "download_notice",
            "tooltip": "Agent will securely log into USCIS to download the I-797 PDF"
        }
    elif "Travel Authorization" in status_title:
        return {
            "label": "Fetch I-94 (Upcoming)",
            "active": False,
            "action_id": "fetch_i94",
            "tooltip": "Agent will navigate CBP portal to extract electronic I-94 records"
        }
    else:
        return {
            "label": "No Action Needed",
            "active": False,
            "action_id": "none",
            "tooltip": "Case is pending normal processing"
        }

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    The Lawyer Master Dashboard
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/cases")
async def api_get_cases():
    """
    JSON Endpoint to fetch the firm's caseload
    """
    cases = await fetch_all_cases()
    
    # Decorate cases with UI action metadata before sending to frontend
    decorated_cases = []
    for case in cases:
        action_meta = get_agent_action_metadata(case["status_title"])
        case["action"] = action_meta
        decorated_cases.append(case)
        
    return {"cases": decorated_cases}

@app.post("/api/cases/add")
async def api_add_case(request: Request):
    """
    JSON Endpoint to fetch a single live case from the USCIS Sandbox API
    """
    body = await request.json()
    receipt = body.get("receipt_number", "").strip()
    if not receipt:
        return {"error": "Receipt number required"}
    
    # Hit the live API for this single ad-hoc addition
    token = await asyncio.to_thread(get_token)
    if not token:
         return {"error": "USCIS Auth Failed"}
         
    res = await asyncio.to_thread(fetch_single_case, token, receipt)
    
    if res and 'case_status' in res:
        cs = res['case_status']
        case = {
            "receipt_number": receipt,
            "form_type": cs.get('formType', 'Unknown'),
            "status_title": cs.get('current_case_status_text_en', 'Unknown'),
            "status_desc": cs.get('current_case_status_desc_en', ''),
            "submitted_date": cs.get('submittedDate', '')
        }
    else:
        case = {
            "receipt_number": receipt,
            "form_type": "Unknown",
            "status_title": "Api Error",
            "status_desc": "Could not fetch status from USCIS.",
            "submitted_date": ""
        }
        
    add_case_to_mock(case)
    
    case["action"] = get_agent_action_metadata(case["status_title"])
    return {"case": case}

@app.get("/api/action/ar11/stream")
async def api_action_ar11_stream(request: Request, receipt: str, old_addr: str, new_addr: str):
    """
    SSE Endpoint that streams the TinyFish Agent progress back to the UI
    """
    return StreamingResponse(
        stream_ar11_agent(receipt, old_addr, new_addr, request),
        media_type="text/event-stream"
    )

@app.get("/api/action/erequest/stream")
async def api_action_erequest_stream(request: Request, receipt: str, g28_name: str):
    """
    SSE Endpoint that streams the TinyFish Agent progress back to the UI for e-Requests
    """
    return StreamingResponse(
        stream_erequest_agent(receipt, g28_name, request),
        media_type="text/event-stream"
    )

@app.get("/api/action/usps/stream")
async def api_action_usps_stream(request: Request, receipt: str, tracking: str):
    """
    SSE Endpoint that streams the TinyFish Agent progress back to the UI for USPS Tracking
    """
    return StreamingResponse(
        stream_usps_agent(receipt, tracking, request),
        media_type="text/event-stream"
    )

if __name__ == "__main__":
    import uvicorn
    # Make sure we run from the correct directory so paths align
    cwd = os.path.dirname(BASE_DIR)
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True, reload_dirs=[cwd])
