# Gov / Permit / Visa — Idea Discussion

*Narrowing the Reddit pain point into something buildable for TinyFish and defensible for the hackathon.*

---

## Why this space

- **Real pain:** People on r/ImmigrationCanada, r/EB2_NIW, r/newjersey, r/japanlife spend hours on status checks, form filling, and chasing updates.
- **Multi-step, multi-site:** Different agencies, different portals, forms, validation, attachments. Classic “browser agent” work.
- **People already pay:** Lawyers, consultants, “form helpers.” Clear willingness to pay for time saved.
- **Different from chatbots/RAG:** You *have* to hit the live site — no API for “what’s my case status” or “what do I need to submit.” So it passes the hackathon bar.

---

## Risks (and how to scope around them)

| Risk | Mitigation |
|------|------------|
| **Legal/immigration advice** | Don’t give advice. Only: navigate, fill, or read what’s on the official site. Clear disclaimer: “We don’t provide legal advice.” |
| **Identity/sensitive data** | Prefer flows where user pastes one identifier (e.g. receipt number), we return status. No storing full applications or PII long-term. |
| **Wrong data / wrong submission** | For v0: avoid *submitting* forms. Do **read-only** use cases first (status check, document checklist). Form *pre-fill* only with “user must review and submit.” |
| **ToS / anti-bot** | Use TinyFish’s stealth mode. Target public or “check status” pages that are meant to be used often; avoid aggressive scraping. |
| **Liability** | Terms: “Tool for convenience only. Always verify on the official site / with a professional.” |

So: **start with status checking and read-only helpers**, not “we submit your visa for you.”

---

## Three possible slices (easiest → hardest)

### 1. **Application status checker** (best first demo)

**Idea:** User gives an application/receipt number and selects the system (e.g. USCIS, IRCC). Agent goes to the official status page, enters the number, and returns structured status + any message.

**Why first:**
- Read-only. No submission, no legal advice.
- One input (number), one output (status). Easy to demo and explain.
- **USCIS** has a public status page: [egov.uscis.gov/casestatus](https://egov.uscis.gov/casestatus/) — enter receipt number, get status. No login. Perfect for TinyFish.
- Canada (IRCC), others: some need login; we can add “login required, we’ll guide you” later.

**Demo script (2–3 min):**
1. “Check status for receipt number XYZ.”
2. Show TinyFish opening USCIS status page, entering number, submitting.
3. Show result: `{ "receiptNumber": "XYZ", "status": "Case Was Received", "message": "..." }`.
4. Optional: add a second system (e.g. one more agency or “check multiple receipts”) to show multi-step.

**Business angle:** Immigrants and families check status repeatedly. Apps like Lawfully exist; we’re “status from any supported agency, one place, no app — just paste number.”

---

### 2. **Document / requirement checklist from official site**

**Idea:** User says “I’m applying for [permit type] in [jurisdiction].” Agent goes to the official “required documents” / “how to apply” page, extracts lists and steps, returns a clear checklist (and optionally links).

**Why it fits:** No user PII. Pure “read this page and structure it.” Reddit pain: “organizing exhibits and submission process confusing.” We don’t advise — we just mirror what the agency says.

**Demo:** “What do I need for I-140?” → Agent on USCIS/related page → returns list of documents + links. Good second clip in the same video.

---

### 3. **Form pre-fill from a “profile”** (later, higher risk)

**Idea:** User keeps a one-time “profile” (name, DOB, address, etc.). For a specific form (e.g. NJ F170), agent opens the form and fills matching fields. User reviews and submits themselves.

**Why later:** Need clear mapping form-by-form; one wrong field can matter. Better after we’ve validated status checker and have a real user base / feedback.

---

## What to build first (recommendation)

**Ship the status checker** as the hackathon project:

1. **Scope:**  
   - USCIS case status (public, no login).  
   - Optional: one more agency (e.g. one IRCC flow or another public status page) to show “multi-site.”

2. **Flow:**  
   - User: receipt number + agency (or just USCIS for v0).  
   - Backend: call TinyFish with `url` = agency status page, `goal` = “Enter receipt number [X] and return the status and full message in JSON.”  
   - Frontend: simple form (number + dropdown?) and display of status + message.

3. **Tech:**  
   - TinyFish `run-sse` or `run` (sync might be enough for one status page).  
   - Small web app (e.g. Next.js or Flask) or even a CLI for the demo.  
   - No DB for v0: stateless, no storing receipt numbers.

4. **Narrative for judges:**  
   - “Applicants check status dozens of times; they copy-paste receipt numbers into multiple agency sites. We give one place to check status across agencies, using the official site — no API exists, so this only works with a web agent.”

5. **Disclaimer in UI:**  
   - “Status is fetched from the official agency site. Not legal advice. Verify on the agency website.”

---

## TinyFish API (for status checker)

Example (conceptual) for USCIS:

```bash
curl -X POST https://agent.tinyfish.ai/v1/automation/run-sse \
  -H "X-API-Key: $TINYFISH_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://egov.uscis.gov/casestatus/",
    "goal": "In the form on this page, enter the receipt number IOE1234567890 and submit. From the result page, extract: 1) current status (e.g. Case Was Received), 2) the full status message text. Return JSON: { \"receiptNumber\": \"...\", \"status\": \"...\", \"message\": \"...\" }"
  }'
```

You’ll replace the receipt number with the user’s input. If the page has CAPTCHA, we’ll need to test (TinyFish stealth might help) or start with a different agency that doesn’t.

---

## Next steps

1. **Regenerate your TinyFish API key** (you shared it in chat). Put the new key in `tinyfish-hackathon/.env` as `TINYFISH_API_KEY`. Never commit `.env`.
2. **Smoke test:** Run the TinyFish “jobs at TinyFish” example from their docs (or the USCIS curl above with a dummy number) to confirm the key and `run-sse` work.
3. **Pick scope:** USCIS-only for the demo, or USCIS + one more status page.
4. **Build:** Minimal backend (one endpoint that calls TinyFish with `url` + `goal`), minimal frontend (input + result). Record the 2–3 min demo once it works on live USCIS.

If you want, next we can: (a) add a minimal Python or Node script that calls TinyFish with `TINYFISH_API_KEY` from `.env` for the status checker, or (b) refine the product name and one-liner for the submission.
