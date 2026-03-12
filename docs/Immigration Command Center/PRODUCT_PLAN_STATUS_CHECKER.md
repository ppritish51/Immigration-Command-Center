# Immigration Command Center: Product Plan

## 1. The Problem
Immigrants and specialized workers deal with multiple disjointed systems:
1. **USCIS:** For digital application status (e.g., "Is my green card approved?").
2. **USPS/UPS:** For the physical delivery of critical documents (e.g., "Where is my physical green card?").
3. **FOIA:** For requesting past immigration records (e.g., "I need my A-File to prep for a new visa").

Currently, they check `egov.uscis.gov/casestatus` daily. Once approved, they take a tracking number, go to `usps.com`, and track it there.

## 2. The Solution: Immigration Command Center
A unified dashboard that orchestrates this entire process automatically.

### Technologies
- **USCIS Case Status API (Sandbox):** Used to fetch the official, digital state of an application instantly and securely, bypassing USCIS's strong CAPTCHAs.
- **USCIS FOIA Request API (Sandbox):** Used to programmatically submit requests for the user's Alien File (A-File).
- **TinyFish Web Agent:** When the API reports a document was mailed, the web agent is dispatched to `usps.com` to navigate the UI, enter the tracking number, and extract real-time physical delivery data.

## 3. The Hackathon Demo Workflow (2-3 Minutes)
This workflow is designed to impress the judges by fulfilling their strict criteria: *Build an application powered by the TinyFish Web Agent API that does real work on the web.*

1. **API Integration (Instant):** The user enters their receipt number (we will use a Sandbox test number like `EAC9999103403`). The dashboard instantly pulls their USCIS Case Status via the official API. The status shows: *"Card Was Mailed To Me"*.
2. **Agent Trigger (The "Wow" Moment):** The dashboard detects the "Mailed" status and automatically spawns a TinyFish agent. 
3. **Agent Execution (10-30s):** The UI shows the TinyFish agent spinning up. In the background, it navigates to USPS tracking, bypasses the manual forms, and extracts the delivery date for the generated tracking number.
4. **Unified View:** The dashboard updates to show a unified timeline: 
   - *USCIS Status:* Approved (via API)
   - *Physical Status:* Out for Delivery Today (via TinyFish Agent)

## 4. Why This Wins the Hackathon
- **It solves a real problem:** Fits the "Gov/Permit" theme perfectly.
- **It proves Agent necessity:** It doesn't just wrap an API. It uses the API where official access is provided, and deploys a web agent where no API exists (USPS tracking), mimicking exactly how a human operates online.
- **It avoids blockers:** Uses Sandbox APIs to completely sidestep the USCIS CAPTCHA, while keeping the web agent focused on USPS which is easier to navigate.
