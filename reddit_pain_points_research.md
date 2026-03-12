# Reddit Research: Real-Life Problems for TinyFish Hackathon

*Searched Reddit for problems people actually complain about that involve manual web work, multi-site flows, and repetitive tasks — all good fits for a web agent.*

---

## 1. **Competitor / Price Tracking (SMB & E‑commerce)**

**What people say:**
- "1–2 hours daily manually checking 20+ listings for competitor prices" (r/smallbusiness)
- "Keeping 50 tabs open" to track sales across retailers (r/SideProject)
- "If you're manually checking websites for changes, you're wasting way more time than you think" (r/SaaS)
- Dropshippers asking for "way to track competitor prices under like $100/month" (r/dropshipping)

**Why it fits TinyFish:** Multi-site, dynamic UIs, different layouts per retailer, login/session sometimes. Tools like Keepa are Amazon-only; people want *any* site, *any* product.

**Business angle:** SMBs and e‑commerce teams pay in hours or $20–100/mo for single-platform tools. "One agent that tracks N competitor URLs and returns a comparison" = clear value.

---

## 2. **Job Applications (Form Hell, Multi-Site)**

**What people say:**
- "I'm tired of the job search grind, building a bot to automate the worst parts" (r/careerguidance)
- "AI tools which can auto-apply to jobs, mention job boards to target, willing to pay" (r/jobsearchhacks)
- People build N8N pipelines: daily scheduling, AI cover letters, CV adaptation, form filling
- Debate: full auto-apply = low quality; **pre-fill + tailor + human submit** = sweet spot

**Why it fits TinyFish:** Every ATS is different (Workday, Greenhouse, Lever, custom). Real work = navigate job board → open role → fill forms, upload CV, answer screeners. Classic "multi-step, dynamic UI, session."

**Business angle:** Job seekers pay for Teal, Simplify, LazyApply. Agent that "pre-fills and adapts per ATS" or "applies across these 5 boards with one click" could be B2C or white-label for career coaches.

---

## 3. **Insurance / Quote Comparison**

**What people say:**
- "Why is shopping around not saving us any money?" (r/Insurance)
- "Where to get cheapest auto insurance?" (r/PersonalFinanceCanada, r/Car_Insurance_Help)
- People use brokers or multiple quote sites; comparing like-for-like (coverage, limits) is tedious
- Mix of online forms + "call local agents" — half the work is form filling and comparison

**Why it fits TinyFish:** Each carrier has different forms, flows, and question sets. Agent could: hit 5–10 quote URLs, fill same profile once, extract quoted premium + coverage, return comparison table.

**Business angle:** Brokers and comparison sites exist; angle could be "agent that runs your profile through carrier sites you choose" (transparency) or white-label for indie brokers.

---

## 4. **Lead Research (Sales / Marketing)**

**What people say:**
- "Scraped 7,000+ leads by stalking competitors' LinkedIn posts" — manual, time-consuming (r/coldemail)
- "Manual research takes significant time to scrape, enrich, manage" but quality > bought lists (r/coldemail, r/techsales)
- People track who engages with competitors, who follows company pages, event participants

**Why it fits TinyFish:** LinkedIn + company websites + Clearbit-style enrichment = multi-site. Agent could: "From this list of companies, get decision-maker names + recent news + pricing page" by actually opening sites.

**Business angle:** Sales teams pay for Apollo, ZoomInfo. Agent that does "research this account across LinkedIn + website + review sites" = premium use case (research, not just DB lookup).

---

## 5. **Government / Permit / Visa Forms**

**What people say:**
- NJ permit forms (F170, F100): "broken PDF fields," "tedious" — someone built an auto-fill script (r/newjersey)
- Japan visa renewal: "still sucks, but way better than before" — scanning, multiple passwords (r/japanlife)
- Immigration (I-140, etc.): "organizing exhibits and submission process confusing" (r/EB2_NIW)
- Canadian work permit: webforms, long processing, status checks (r/ImmigrationCanada)

**Why it fits TinyFish:** Multi-step, attachments, validation, different portals per agency. Agent could: guide through steps, pre-fill from a "profile," or monitor status pages and notify.

**Business angle:** Immigrants and small businesses pay lawyers/consultants. "Agent that fills out [specific form set] from your answers" or "status checker for application X" could be B2C or B2B (law firms).

**Caveat:** High sensitivity (legal, identity). Start with status-checking or one clear form type; avoid giving legal advice.

---

## 6. **Data Collection / Pre-Posting Work**

**What people say:**
- "AI agent to save me hours in collecting and modifying the data before posting it online" (r/AI_Agents)
- Someone tried Comet (browser agent) for 200–300 product listings; **failed on dropdowns and workflow consistency**
- "Copying Reddit posts manually: 90 sec/post → 200 posts = 5+ hours" (slavelabour, scraping discussions)

**Why it fits TinyFish:** Exactly the "agent that navigates complex UIs (dropdowns, filters), keeps state, and returns structured data" use case. TinyFish’s 90% Mind2Web and multi-step reasoning speak to this.

**Business angle:** E‑commerce catalog builders, content ops, affiliate sites. "From these 20 retailer URLs, get product name + price + image + spec" without maintaining 20 scrapers.

---

## 7. **Delivery / Restaurant Menu Comparison**

**What people say:**
- Same order "30–50% more expensive" on delivery apps vs in-store; different markups per app (Uber Eats, DoorDash, GoPuff)
- "Which app is cheapest for this restaurant?" — no one wants to open 4 apps and re-enter order
- Restaurants have different menus and prices per platform (r/UberEATS, r/doordash_drivers, r/ireland)

**Why it fits TinyFish:** Multi-site (Uber Eats, DoorDash, etc.), same "intent" (restaurant + items), different UIs and flows. Agent: "Same basket across N apps → price + delivery time + fees."

**Business angle:** Consumers and offices (catering). Fits your existing **food-marketplace** context: agent as the layer that normalizes menus and pricing across delivery apps.

---

## 8. **Repetitive Business Tasks (Generic)**

**What people say:**
- "What repetitive task would you automate with AI agents?" — lead research, support triage, data entry (r/CustomerSuccess)
- "Tasks that feel like they should be automated by now": replying to leads, scheduling, follow-ups, organizing notes (r/smallbusiness)
- "Zapier/Make break when website layouts change; we want agents that *reason*" (r/buildinpublic)

**Why it fits TinyFish:** When the task touches multiple websites (not just Gmail + Slack), a "reasoning" agent that adapts to layout changes is exactly TinyFish’s pitch.

**Business angle:** Position as "automation that doesn’t break when the site changes" — sell to SMBs and ops teams who’ve been burned by brittle integrations.

---

## Summary: Best Bets for Impact + Fit

| Problem | Reddit signal | Multi-step / multi-site? | Business clarity | Hackathon fit |
|--------|----------------|---------------------------|------------------|----------------|
| **Competitor price tracking** | Strong (SMB, SaaS, dropshipping) | Yes | High (existing paid tools) | ✅✅✅ |
| **Job application pre-fill / multi-board** | Strong (jobsearchhacks, careerguidance) | Yes | High (Teal, LazyApply) | ✅✅✅ |
| **Insurance quote comparison** | Strong (Insurance, PersonalFinance) | Yes | Medium (brokers exist) | ✅✅ |
| **Delivery/menu price comparison** | Strong (UberEATS, etc.) | Yes | High (you have food context) | ✅✅✅ |
| **Lead/account research** | Strong (coldemail, techsales) | Yes | High (Apollo, ZoomInfo) | ✅✅ |
| **Gov/permit forms** | Strong (immigration, local) | Yes | High but sensitive | ✅✅ (narrow scope) |
| **Data collection for listings** | Strong (AI_Agents) | Yes | Medium | ✅✅✅ |

---

## Next Steps

1. **Pick one** from the table that you’re most interested in and that fits your skills (e.g. food + marketplaces → delivery/menu comparison).
2. **Validate on Reddit:** Post in the relevant sub (or search for more threads) with “How do you currently do X? How long does it take?”
3. **Define the demo:** One concrete workflow (e.g. “User enters 3 competitor URLs + product name → agent returns a comparison table”) and record the 2–3 min raw demo on live sites.
4. **Narrative:** One sentence for “who pays today, in time or money, and how we replace that with the agent.”

If you tell me which problem you’re leaning toward (e.g. competitor prices, job applications, or delivery/menu), I can draft a one-pager: user story, TinyFish flow, and demo script.
