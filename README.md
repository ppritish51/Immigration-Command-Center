# Immigration Command Center

**One dashboard. Three autonomous agents. Zero manual government portal clicks.**

Immigration Command Center is an AI-powered operations platform for immigration law firms. It connects to the **USCIS Case Status API** to pull real-time case data, then deploys **TinyFish Web Agents** to autonomously execute multi-step government workflows — filing address changes, requesting replacement documents, and tracking mail delivery — tasks that currently eat 15–20 minutes of skilled attorney time *per case*.

---

## The Problem

Immigration lawyers manage dozens of active cases simultaneously. When a client's green card gets lost in the mail or returned by USPS, the attorney must:

1. **Check USCIS** — Log into the portal, look up the receipt number, read the status
2. **File an AR-11** — Navigate a 4-page government form to update the client's address
3. **Submit an e-Request** — File a Non-Delivery of Card inquiry before the 180-day destruction deadline
4. **Track USPS** — Look up the tracking number across a separate system to get proof of delivery

Each of these is a separate website, a separate login, a separate multi-step workflow. Multiply by 20+ active cases per week, and attorneys are spending **hours on repetitive data entry** across government portals that block automation with bot detection, dynamic rendering, and session management.

**This is exactly the kind of work that should be done by an AI agent.**

---

## How It Works

### 1. Real-Time Case Intelligence

The platform connects to the **USCIS Sandbox API** (OAuth 2.0) to fetch live case status data for every receipt number the firm is tracking. Each case is decorated with context-aware action metadata — the system reads the USCIS status text and determines *which agent workflow* is relevant:

| USCIS Status | Triggered Action |
|---|---|
| "Document Was Mailed But I Did Not Receive It" | **AR-11 Address Change** |
| "Document Destroyed" / "Will Be Held For 180 Days" | **e-Request Non-Delivery Filing** |
| "Card Was Mailed" / "Travel Document Was Mailed" | **USPS Package Tracking** |

Lawyers don't choose what to do — the system tells them what *needs* to be done, and offers a single button to do it.

### 2. One-Click Agent Deployment

When the lawyer clicks an action button, the platform deploys a **TinyFish Web Agent** — a cloud-based autonomous browser that navigates the target website, fills forms, clicks buttons, and captures confirmation screenshots. The agent receives a structured prompt with explicit CSS selectors and step-by-step instructions.

The lawyer watches it happen in real time:
- **Live video stream** — an embedded iframe shows the agent's browser session
- **Terminal log** — timestamped progress updates stream via Server-Sent Events (SSE)
- **CAPTCHA fallback** — if the agent hits a verification screen, the lawyer can interact directly through the stream

### 3. Three Autonomous Workflows

#### Agent 1: AR-11 Address Change Filing
The agent navigates a 4-page USCIS form — signs in, fills personal info + old/new addresses, enters receipt numbers, checks certification, e-signs, and submits. Returns a confirmation number (COA-XXXX-XXXX) and screenshot.

#### Agent 2: e-Request Non-Delivery of Card
The agent files an inquiry on the USCIS e-Request portal — selects "Non-Delivery of Card", fills case information as a Legal Representative with G-28 on file, enters contact details, certifies, and submits. Returns confirmation (NDC-XXXX-XXXX).

#### Agent 3: USPS Package Tracking
The agent enters the tracking number on USPS, reads the delivery status, date/time, location, and whether the package was left in a mailbox or with an individual. Returns structured delivery data and a screenshot.

---

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                   LAWYER'S BROWSER                   │
│                                                      │
│   Dashboard ──── Case Table ──── Action Buttons      │
│       │              │               │               │
│       │         SSE Stream      Modal + iframe       │
│       │          (terminal)     (live video)         │
└───────┼──────────────┼───────────────┼───────────────┘
        │              │               │
   ┌────▼──────────────▼───────────────▼────┐
   │            FastAPI Backend              │
   │                                        │
   │  /api/cases ◄── USCIS API (OAuth 2.0)  │
   │  /api/action/*/stream ──► TinyFish API │
   └────────────────────┬───────────────────┘
                        │
              ┌─────────▼─────────┐
              │  TinyFish Agent   │
              │  (Cloud Browser)  │
              │                   │
              │  Navigates to ──► │ Mockup Pages
              │  mockup sites     │ (served via ngrok)
              └───────────────────┘
```

**Tech Stack:**
- **Frontend:** Vanilla JS, CSS (glassmorphism dark theme), SSE for real-time streaming
- **Backend:** Python, FastAPI, httpx (async), Jinja2
- **APIs:** USCIS Case Status API (OAuth 2.0), TinyFish Web Agent API (SSE)
- **Tunnel:** ngrok (exposes local mockups to TinyFish's cloud browser)

---

## Setup

### Prerequisites
- Python 3.11+
- [ngrok](https://ngrok.com/) account (free tier works)
- TinyFish API key from [tinyfish.ai](https://www.tinyfish.ai/)
- USCIS Sandbox API credentials (optional — mock data included)

### Install & Run

```bash
# Clone and enter project
cd tinyfish-hackathon

# Install dependencies
pip install fastapi uvicorn httpx python-dotenv jinja2

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Start ngrok tunnel (in a separate terminal)
ngrok http 8000
# Copy the https URL (e.g. https://abc123.ngrok-free.app)
# Add to .env: PUBLIC_BASE_URL=https://abc123.ngrok-free.app

# Start the server
uvicorn backend.main:app --reload
```

Open **http://localhost:8000** to access the dashboard.

### Environment Variables

| Variable | Description |
|---|---|
| `TINYFISH_API_KEY` | Your TinyFish Web Agent API key |
| `PUBLIC_BASE_URL` | ngrok URL so TinyFish cloud browser can reach mockup pages |
| `USCIS_CLIENT_ID` | USCIS API client ID (optional — mock data available) |
| `USCIS_CLIENT_SECRET` | USCIS API client secret |

---

## Project Structure

```
tinyfish-hackathon/
├── backend/
│   ├── main.py                  # FastAPI routes + case action logic
│   ├── services/
│   │   ├── tinyfish.py          # TinyFish agent prompts + SSE streaming
│   │   └── uscis.py             # USCIS API client (OAuth + case lookup)
│   └── data/
│       └── mock_cases.json      # 20 realistic demo cases
├── templates/
│   └── index.html               # Dashboard UI (table + 3 agent modals)
├── static/
│   ├── css/style.css            # Glassmorphism dark theme
│   ├── js/app.js                # Frontend logic + SSE handling
│   └── mockups/                 # Government site mockups for agent navigation
│       ├── ar11/                # USCIS AR-11 (login → form → review → confirmation)
│       ├── erequest/            # USCIS e-Request (intro → form → review → confirmation)
│       └── usps/                # USPS Tracking (search → results)
├── .env.example
└── README.md
```

---

## Impact

### Quantified Time Savings

| Workflow | Manual Time | With Agent | Savings |
|---|---|---|---|
| AR-11 Address Change | 15–20 min | ~90 sec | **~90%** |
| e-Request Non-Delivery | 15–20 min | ~90 sec | **~90%** |
| USPS Tracking Lookup | 5–10 min | ~30 sec | **~90%** |

A mid-size immigration firm handling **50 cases/month** with document delivery issues saves **~25 hours/month** of attorney or paralegal time — that's roughly **$2,500–5,000/month** in billable-hour equivalent.

### Why This Is a Real Business

- **Defined market:** 60,000+ immigration attorneys in the US alone
- **Acute pain point:** Government portals are the #1 time sink in immigration practice
- **Recurring need:** Every case generates multiple portal interactions across its lifecycle
- **Clear willingness to pay:** Law firms already spend $200–500/month on case management software that does *none* of this automation
- **Expansion path:** The same agent architecture extends to dozens of government workflows — I-94 retrieval (CBP), FOIA requests, court filing (EOIR), visa appointment scheduling, and more

### Why TinyFish Is Essential

These workflows **cannot be solved** without browser-level agent infrastructure:

- Government portals use **dynamic rendering** — no static APIs available for most operations
- Sites deploy **bot detection** (Cloudflare, Turnstile) that blocks traditional scrapers
- Workflows require **multi-page state management** — logging in, filling forms across pages, reviewing, certifying, submitting
- **CAPTCHA fallback** needs a real browser session that can be handed to a human mid-flow

TinyFish provides the exact infrastructure needed: a cloud browser with agentic reasoning, session persistence, and human-in-the-loop capability via live video streaming.

---

## Demo

> **Dashboard** — The lawyer sees all active cases with real-time USCIS status and one-click action buttons.
>
> **Agent Execution** — Click "File AR-11 Address Change" → watch the TinyFish agent navigate the form in real time via embedded video stream + terminal logs → receive confirmation number in ~90 seconds.

---

## Team

Built for the **TinyFish $2M Pre-Accelerator Hackathon** (Feb 25 – Mar 29, 2026).

---

## License

MIT
