# Microsoft Conquest Agent — Complete Project Guide

*Everything you need to know, from zero to running dashboard*

---

## What Is This Project?

Imagine you are a marketing manager at Microsoft. Every day, your competitors — Claude, Gemini, ChatGPT, Perplexity — are launching new campaigns, cutting prices, and actively trying to steal your customers. Meanwhile, some of your customers are quietly becoming unhappy, using your product less, and getting ready to leave.

By the time you notice, it is too late.

**The Microsoft Conquest Agent solves this.** It is an AI system that:

- Reads your customer data and understands what each customer actually needs
- Watches your competitors 24 hours a day and detects when they launch a campaign
- Figures out which of YOUR customers that competitor campaign is targeting
- Automatically writes a personalised message to win those customers back
- Shows everything on a live dashboard built for your leadership team

No human writes a single prompt. No analyst spends hours in spreadsheets. The system does it all — autonomously.

---

## The Problem It Solves

Here is what normally happens in a company when a competitor does something:

**Day 1, 9:47 AM** — Gemini announces it is now free for all Google Workspace users.

**Day 1, 6:00 PM** — A junior analyst spots it on Twitter.

**Day 2, 10:00 AM** — They send a Slack message to their manager.

**Day 2, 2:00 PM** — Manager escalates to the campaign team.

**Day 3, 11:00 AM** — Campaign team briefs the copywriter.

**Day 5, 4:00 PM** — Legal approves the messaging.

**Day 6, 9:00 AM** — Campaign goes live.

The conquest window — the period when customers are actively looking for alternatives — lasts **4 to 6 hours**. Your response took **6 days**.

The Conquest Agent detects the campaign, identifies which customers are at risk, writes the content, and is ready to deploy — **in under 20 minutes**.

---

## The Numbers Behind the Problem

- **$1.6 trillion** lost globally to customer churn every year *(Qualtrics XM Institute, 2025)*
- **$112 billion** in digital ad spend wasted annually due to slow competitive response *(Juniper Research, 2025)*
- **72 hours** — average time for a marketing team to respond to a competitor event
- **4 to 6 hours** — the actual conquest window before customers move on
- **68%** of marketing teams spend more than 3 hours daily on manual competitive analysis *(Gartner, 2026)*
- **67%** of churn is preventable if the right message reaches the right person at the right time *(Bain & Company, 2025)*
- **78%** of companies cannot predict churn more than 30 days in advance *(Qualtrics, 2025)*

---

## What Makes This Different From Existing Tools

| Tool | What It Does | What It Cannot Do |
|---|---|---|
| Crayon / Klue | Monitors competitors | Sends an alert — human still has to act |
| Gainsight / ChurnZero | Predicts churn | Flags the account — human writes the response |
| HubSpot / Marketo | Sends campaigns | Follows pre-written rules — cannot reason about live events |
| Salesforce CDP | Collects customer data | Stores data — does not connect it to autonomous action |
| Jasper / Copy.ai | Generates content | Writes copy — does not know who needs it or why |

**The Conquest Agent does all five things in one autonomous loop.** No other tool connects competitor signal detection + customer need state analysis + autonomous content generation into a single pipeline.

---

## The Six Agents — How the System Thinks

The system is made up of six specialised agents. Think of each agent as a team member who is an expert in their specific job. They work in sequence, passing their output to the next agent.

---

### Agent 1 — The Data Loader

**Job:** Reads your company's data from local files and prepares it for analysis.

**What it reads:**
- `microsoft_customers.csv` — your customer records including which Microsoft product they use, how often they log in, their subscription plan, and how long they have been a customer
- `survey_responses.json` — responses from customer satisfaction surveys including their pain points, how likely they are to switch, their NPS score, and open feedback comments

**What it produces:**
A clean, unified list of 20 customer records with every field merged and ready for the next agent.

**Why it matters:**
Everything downstream depends on clean data. This agent handles all the type conversion, validation, and merging so no other agent has to think about data quality.

---

### Agent 2 — The Need State Agent

**Job:** Classifies every customer into one of 8 AI need states based on how they actually use the product and what they said in their survey.

**This agent runs BEFORE any competitor data is looked at.** The insight here is that you cannot understand a competitor threat until you know what your customer actually needs. If a customer primarily uses Microsoft Copilot for Excel data analysis, then a ChatGPT campaign about data analysis is far more threatening than a Gemini campaign about meeting notes.

**The 8 Need States:**

1. **Document Intelligence** — customers who use AI mainly for reading, summarising, and processing documents
2. **Data Analysis & Insights** — customers who use AI mainly for Excel, data modelling, and financial analysis
3. **Code Generation & Development** — customers who use AI mainly for writing and reviewing code
4. **Content Creation** — customers who use AI mainly for writing blogs, presentations, and marketing copy
5. **Communication & Email Automation** — customers who use AI mainly for drafting emails and communications
6. **Meeting & Collaboration Intelligence** — customers who use AI mainly for meeting notes and action items
7. **Research Assistance** — customers who use AI mainly for research, citations, and knowledge work
8. **Customer Service Automation** — customers who use AI mainly for customer-facing chat and support

**How it decides:**
- It looks at which Microsoft product the customer last used (Copilot for Excel → Data Analysis need state)
- It reads their survey response about their primary use case
- It checks their usage scores for different product areas
- It weighs their switching intent from the survey

**What it produces:**
Every customer now has a primary need state, a list of all their need states, and a need state risk score.

---

### Agent 3 — The Competitor Scraper

**Job:** Visits the public websites of Claude, Gemini, ChatGPT, and Perplexity and collects every campaign, product launch, pricing change, and announcement from the last 60 days.

**Important:** This agent runs separately from the main app. You run it first with one command, it saves its findings to a local file, and then the main app reads that file. This means the app starts instantly without waiting for web scraping.

**Sources it scrapes:**
- Claude: anthropic.com/news and anthropic.com/research
- ChatGPT: openai.com/blog and openai.com/index
- Gemini: blog.google/technology/ai and workspace.google.com/blog
- Perplexity: blog.perplexity.ai and perplexity.ai/hub/blog

**What happens if a website blocks it:**
Real websites sometimes block automated scrapers. When this happens, the agent automatically falls back to a library of realistic mock campaigns that represent the kinds of things these competitors actually do. The system always has data to work with.

**For each campaign it finds, it records:**
- Which competitor launched it
- What the headline says
- What type of campaign it is (product launch, pricing change, feature release, comparison campaign)
- Which customer need states it targets
- How severe the threat is to Microsoft (CRITICAL, HIGH, MEDIUM, or LOW)
- What offer or incentive they are using
- Which Microsoft products are most at risk
- The date it was published

**What it produces:**
A file called `competitor_campaigns.json` saved to your local machine. This file is the input for the next agent.

---

### Agent 4 — The Segment Tagger

**Job:** Connects the dots between customer need states and competitor campaigns. This is the core intelligence of the whole system.

**The logic is simple but powerful:**

If a customer's need state overlaps with a competitor campaign's target audience — that customer is tagged as a high-priority retention target.

**Example:**
- Fabrikam Finance has the need state: **Data Analysis & Insights**
- ChatGPT just launched a campaign: *"Advanced Data Analysis — now supports live Excel uploads"*
- ChatGPT's campaign targets: **Data Analysis & Insights**
- Result: **Fabrikam Finance is TAGGED** — ChatGPT is directly targeting what they need

**This agent also calculates the churn score for every customer (0 to 100):**

```
Churn Score =
  Product usage decline  (how much less are they using Copilot)
  + Switching intent     (what did they say in the survey)
  + NPS penalty          (how low is their satisfaction score)
  + Recency penalty      (how many days since they last logged in)
  + Campaign exposure    (how many competitor campaigns are targeting them)
```

A score of 100 means the customer is almost certainly about to leave. A score below 40 is considered safe.

**What it produces:**
Every customer now has a churn score, a list of which competitor campaigns are targeting them, which competitor is their biggest threat, and an overall campaign exposure score.

---

### Agent 5 — The Prompt Generator

**Job:** Automatically builds the instructions (prompt) that will be sent to the AI language model to generate personalised retention content.

**This is the agent that eliminates the need for a human to write prompts.** Most companies using AI for content generation have a copywriter or marketer who writes the prompt. This agent does it automatically using everything the system knows about the customer.

**For each customer, it assembles a prompt that includes:**
- The customer's company name, industry, plan, and revenue
- Their product usage data from the CSV
- Their pain point, switching intent, NPS score, and open feedback from the survey
- Their primary need state and why they are at risk
- Which competitor is targeting them and what that competitor is offering
- Which channel the message will be delivered on (Teams, email, LinkedIn, SMS, or paid retargeting)
- Tone instructions based on the customer's AI maturity level (beginner customers get simpler language, expert customers get peer-level technical language)

**Channel-specific rules the prompt includes:**

| Channel | Rules |
|---|---|
| Email | Formal Microsoft tone, 150–200 words, subject line, one CTA |
| Teams Message | Conversational, 60–100 words, inside Microsoft ecosystem |
| LinkedIn | Professional, 80–120 words, value-led, no hard sell |
| SMS | Under 140 characters, first name, one link |
| Push Notification | Under 80 characters, urgency, one emoji allowed |
| Paid Retargeting | Headline 30 chars, description 90 chars, CTA 15 chars |

**What it produces:**
A complete, detailed prompt ready to send to Azure OpenAI GPT.

---

### Agent 6 — The Content Agent

**Job:** Sends the auto-built prompt to Azure OpenAI GPT and returns the personalised retention content.

**What it generates:**
Human-sounding, personalised messages that:
- Never mention churn, risk, or that the company knows the customer is at risk
- Lead with the specific Microsoft feature the customer has been using less
- Counter the competitor threat without naming the competitor directly
- End with exactly one clear call to action appropriate for the channel
- Match the customer's AI maturity level in tone and vocabulary

**Example output for Northwind Retail (Teams channel, Gemini threat, Meeting Intelligence need state):**

> *"Hi Northwind Retail team — for meeting follow-through, Copilot for Teams can do more than a generic recap. You can use meeting recap prompts to pull out decisions, next steps, and draft action items by person, all inside your Microsoft 365 workflow with enterprise-grade security and compliance your IT team already knows. Since you're focused on one quick win, we can help tune this for clearer owner tagging and better summaries fast. Action card: Book a 15-minute Copilot for Teams action-item setup session."*

**What it produces:**
The final content ready to copy and send, plus metadata about which channel, churn score, MRR, and competitor threat was involved.

---

## The Dashboard — 7 Sections

Once `app.py` is running, you open a browser to `localhost:5000` and see the CXO dashboard. It has 7 sections accessible from the left sidebar.

---

### Section 1 — Executive Overview

The first thing you see when you open the dashboard. Four KPI cards at the top:

- **Customers at Risk** — how many customers have a churn score above 40
- **Campaign-Targeted** — how many customers have a competitor campaign directly targeting their need state
- **ARR at Risk** — the total annual recurring revenue at risk if these customers churn
- **Save Potential** — how much revenue you could protect if 40% of at-risk customers are retained

Below the KPIs: a bar chart of customers by need state, a donut chart of which competitors are targeting the most customers, a budget allocation recommendation chart, an AI maturity distribution chart, and a table of the top 5 highest-priority accounts to retain.

---

### Section 2 — Need State Analysis

Shows the full need state classification for every customer. You can see which customers fall into each of the 8 need states, their switching intent, satisfaction score, AI maturity level, and all their secondary need states. There is a search box to find any company instantly.

---

### Section 3 — Competitor Campaigns

Shows every campaign detected from Claude, Gemini, ChatGPT, and Perplexity. Each campaign card shows:
- Which competitor launched it and when
- Whether it was scraped live or from the mock library (marked LIVE or MOCK)
- The threat level (CRITICAL, HIGH, MEDIUM, LOW)
- The campaign headline
- The offer they are making
- Why it threatens Microsoft specifically
- Which need states it targets

---

### Section 4 — At-Risk Users

A full table of all at-risk customers ranked from highest churn score to lowest. For each customer you can see their need state, plan, churn score with a colour-coded progress bar, MRR, which competitor is their biggest threat, how many campaigns are targeting them, and their switching intent. Each row has a Generate button that jumps directly to the Content Generator for that customer.

---

### Section 5 — Content Generator

The most interactive section. You:
1. Select an at-risk customer from the dropdown
2. See their full profile and threat context automatically populated
3. Optionally override the recommended channel
4. Click Generate Content

The system then:
- Shows you the auto-built prompt in a purple box on the left
- Shows you the GPT-generated retention content in a blue box on the right
- Displays metadata cards below: channel, churn score, MRR, and top threat

---

### Section 6 — AI Executive Summary

One button that generates a complete boardroom-ready briefing for the CMO or CXO. The summary covers:
- The scale of the revenue risk with exact numbers
- Which competitor is the biggest threat and why
- Which customer need states are most exposed
- The recommended retention strategy by segment
- Expected ROI if 40% of at-risk customers are saved

---

### Section 7 — Survey Insights

Shows the customer satisfaction story from the survey data. Two charts — switching intent distribution and satisfaction scores by need state — plus a full table of every customer's survey response including their pain point, competitor awareness, and open feedback quote.

---

## The Files and What Each One Does

```
conquest-agent/
│
├── .env
│   Your API keys. Never share this file or commit it to git.
│
├── .gitignore
│   Tells git to ignore .env, pycache, and virtual environments.
│
├── requirements.txt
│   The list of Python packages the project needs.
│   Install with: pip install -r requirements.txt
│
├── app.py
│   The main Flask web application. Runs the full pipeline on
│   startup, then serves the dashboard at localhost:5000.
│   Reads ALL data from local files — no internet required.
│
├── scrapers/
│   ├── run_scraper.py
│   │   RUN THIS FIRST. Visits Claude, Gemini, ChatGPT and
│   │   Perplexity websites and collects 60 days of campaign data.
│   │   Saves to data/scraped_cache/competitor_campaigns.json
│   │
│   └── competitor_scraper.py
│       Internal module used by run_scraper.py. Contains the
│       scraping logic, mock fallback data, and threat detection.
│
├── agents/
│   ├── need_state_agent.py
│   │   Agent 2. Classifies every customer into need states
│   │   using their product usage data and survey responses.
│   │
│   ├── segment_tagger.py
│   │   Agent 4. Matches customers to competitor campaigns
│   │   via need state overlap. Calculates churn scores.
│   │
│   ├── roi_agent.py
│   │   Agent 5. Ranks at-risk customers by expected revenue
│   │   impact and recommends budget allocation per channel.
│   │
│   └── content_agent.py
│       Agent 6. Calls Azure OpenAI GPT to generate
│       personalised retention content using the auto-built prompt.
│
├── prompts/
│   └── prompt_generator.py
│       Automatically constructs the full LLM prompt from customer
│       data, need state, competitor threat, survey intelligence,
│       and channel rules. Zero human prompt writing required.
│
├── utils/
│   └── azure_client.py
│       Handles all communication with Azure OpenAI. Contains
│       the httpx fix for the proxies error. All API keys
│       are read from .env — never hardcoded.
│
├── data/
│   ├── loader.py
│   │   Reads the CSV and survey JSON from local files
│   │   and merges them into unified customer records.
│   │
│   ├── local/
│   │   └── microsoft_customers.csv
│   │       Your customer data. 20 sample Microsoft named companies.
│   │       Replace with your real CRM export.
│   │
│   ├── surveys/
│   │   └── survey_responses.json
│   │       Customer survey responses. One record per customer
│   │       matching the customer_id in the CSV.
│   │
│   └── scraped_cache/
│       └── competitor_campaigns.json
│           Written by run_scraper.py. Read by app.py.
│           Contains all competitor campaigns from the last 60 days.
│
└── templates/
    └── dashboard.html
        The complete CXO dashboard. Single HTML file with
        all CSS, JavaScript, and Chart.js charts embedded.
        Served by Flask at localhost:5000.
```

---

## How to Run It — Step by Step

### Before you start — what you need

- Python 3.10 or newer installed on your computer
- An Azure OpenAI account with a GPT deployment
- A terminal (Command Prompt on Windows, Terminal on Mac or Linux)

---

### Step 1 — Get the files

Download or clone the project to your computer. Open your terminal and navigate to the project folder:

```bash
cd conquest-agent
```

---

### Step 2 — Create a virtual environment (recommended)

This keeps the project's packages separate from your system Python:

```bash
python -m venv venv
```

Activate it:

- On Mac or Linux: `source venv/bin/activate`
- On Windows: `venv\Scripts\activate`

You will see `(venv)` appear at the start of your terminal prompt.

---

### Step 3 — Install the required packages

```bash
pip install -r requirements.txt
```

This installs Flask, the OpenAI library, BeautifulSoup for scraping, and all other dependencies. Takes about 1–2 minutes.

---

### Step 4 — Add your API key

Open the `.env` file in any text editor. Find this line:

```
AZURE_OPENAI_API_KEY=YOUR_ROTATED_API_KEY_HERE
```

Replace `YOUR_ROTATED_API_KEY_HERE` with your actual Azure OpenAI API key. Also update the endpoint URL if yours is different. Save the file. Do not share this file with anyone.

---

### Step 5 — Run the scraper

```bash
python scrapers/run_scraper.py
```

You will see output like this:

```
============================================================
  Competitor Scraper — Last 60 Days
  2026-04-30 07:12:51
============================================================

  Starting live scrape — last 60 days...
    Scraping Claude...     blocked -> 4 mock campaigns
    Scraping ChatGPT...    blocked -> 3 mock campaigns
    Scraping Gemini...     LIVE 8 items
    Scraping Perplexity... blocked -> 2 mock campaigns

  Done — 17 campaigns from last 60 days

  Saved to: data/scraped_cache/competitor_campaigns.json
  Now run:  python app.py
```

LIVE means the scraper successfully visited the website. MOCK means the website blocked the scraper and realistic fallback data was used instead. Both are fine — the pipeline works with either.

---

### Step 6 — Start the app

```bash
python app.py
```

You will see the pipeline running in the terminal:

```
==============================================================
  Microsoft Conquest Agent — Loading Pipeline
==============================================================

  [1/3] Loading local customer data...
        20 customers from CSV + survey JSON

  [2/3] Running Need State Analysis Agent...
        20 customers → 8 need states
        · Content Creation                     5 customers
        · Code Generation & Development        4 customers
        · Document Intelligence                2 customers
        · Data Analysis & Insights             2 customers
        · Meeting & Collaboration Intelligence 2 customers
        · Communication & Email Automation     2 customers
        · Research Assistance                  2 customers
        · Customer Service Automation          1 customer

  [3/3] Loading competitor campaigns from local cache...
        17 campaigns loaded
        Scraped at:  2026-04-30 07:12
        · Gemini        8 campaigns  [LIVE]
        · Claude        4 campaigns  [MOCK]
        · ChatGPT       3 campaigns  [MOCK]
        · Perplexity    2 campaigns  [MOCK]

  [+] Segment Tagging...
      At-risk:           12 customers
      Campaign-targeted: 20 customers
      MRR at risk:       $15,788/month
      ARR at risk:       $189,456/year

==============================================================
  Ready in 2.3s — http://localhost:5000
==============================================================
```

---

### Step 7 — Open the dashboard

Open your web browser and go to:

```
http://localhost:5000
```

The CXO dashboard loads instantly. All 7 sections are available from the left sidebar.

To generate retention content, click **Content Generator** in the sidebar, select a customer from the dropdown, choose a channel, and click Generate Content. The auto-built prompt appears on the left and the GPT-generated content appears on the right.

To generate the executive summary, click **Executive Summary** in the sidebar, then click the Generate Summary button.

---

## What Each Column in the Customer CSV Means

| Column | What It Means |
|---|---|
| customer_id | Unique ID like MSFT-1001 |
| company | Company name |
| industry | What industry they are in |
| plan | Starter, Business, or Enterprise |
| mrr | Monthly recurring revenue in dollars |
| tenure_months | How long they have been a customer |
| copilot_usage_score | How actively they use Microsoft Copilot (0–100) |
| m365_usage_score | How actively they use Microsoft 365 overall (0–100) |
| azure_usage_score | How actively they use Azure services (0–100) |
| teams_usage_score | How actively they use Microsoft Teams (0–100) |
| feature_last_used | Which Copilot feature they used most recently |
| days_since_login | How many days since they last logged in |
| support_tickets | Number of open support tickets |
| nps_score | Net Promoter Score from 1 to 10 |
| primary_use_case | What they mainly use the product for |
| company_size | Number of employees |
| region | North America, Europe, or Asia Pacific |
| budget_cycle | Which quarter their budget renews |

---

## What Each Field in the Survey JSON Means

| Field | What It Means |
|---|---|
| customer_id | Must match the customer_id in the CSV |
| survey_date | When the survey was completed |
| satisfaction_score | Overall satisfaction from 1 to 10 |
| would_recommend | True or false — would they recommend Microsoft |
| top_pain_point | The biggest problem they have with the product right now |
| desired_feature | The one thing they wish the product could do |
| competitor_awareness | Which competitors they know about or are evaluating |
| switching_intent | Very Low, Low, Medium, High, or Very High |
| primary_need_state | Which of the 8 need states best describes them |
| budget_pressure | How much financial pressure they are under |
| ai_maturity | Beginner, Intermediate, Advanced, or Expert |
| open_feedback | Their own words — what they think about the product |

---

## Replacing Sample Data With Real Data

**To use your real customers:**
Replace `data/local/microsoft_customers.csv` with your own CRM export. Keep the same column headers exactly. The loader will read it automatically.

**To use your real surveys:**
Replace `data/surveys/survey_responses.json` with your survey platform export. Each record needs a `customer_id` that matches a row in the CSV.

**To add more competitors:**
Open `scrapers/run_scraper.py` and find the `SOURCES` dictionary at the top. Add a new entry following the same structure as the existing four competitors.

**To change the lookback window:**
Open `scrapers/run_scraper.py` and change `LOOKBACK_DAYS = 60` to however many days you want.

**To force a fresh scrape:**
```bash
python scrapers/run_scraper.py --refresh
```

Or set the environment variable:
```bash
FORCE_SCRAPE=1 python app.py
```

---

## Common Errors and How to Fix Them

### `Client.__init__() got an unexpected keyword argument 'proxies'`

This means your httpx library version is too new. Fix it with:

```bash
pip install openai==1.57.0 httpx==0.27.2
```

This is already set correctly in `requirements.txt`. If you see this error, run `pip install -r requirements.txt` again.

---

### `Competitor campaign data not found`

You tried to run `app.py` before running the scraper. Fix it by running:

```bash
python scrapers/run_scraper.py
```

Then try `python app.py` again.

---

### `AuthenticationError` or `401`

Your Azure OpenAI API key is wrong or expired. Open `.env`, update `AZURE_OPENAI_API_KEY` with a fresh key from your Azure portal, and restart the app.

---

### `ModuleNotFoundError`

A required package is not installed. Fix it with:

```bash
pip install -r requirements.txt
```

If you are using a virtual environment, make sure it is activated first.

---

### Dashboard loads but shows no data

The pipeline may have failed silently. Check the terminal where you ran `python app.py`. Look for any error messages in the startup output. The most common cause is a missing or malformed `.env` file.

---

## Security Notes

- Never commit the `.env` file to git. The `.gitignore` file blocks it automatically but double-check before pushing to any repository.
- Never share your `AZURE_OPENAI_API_KEY` in a chat, email, or screenshot.
- If you accidentally expose a key, go to your Azure portal immediately, regenerate the key, and update your `.env` file.
- The `competitor_campaigns.json` file is safe to commit — it contains only publicly available information from competitor websites.

---

## The Complete Pipeline in One Diagram

```
YOUR LOCAL FILES
─────────────────────────────────────────────────────────
microsoft_customers.csv          survey_responses.json
        │                                  │
        └──────────────────────────────────┘
                          │
                          ▼
                ┌──────────────────┐
                │   DATA LOADER    │
                │  Merges CSV +    │
                │  Survey JSON     │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │  NEED STATE      │
                │  AGENT           │
                │  Classifies 8    │
                │  need states     │
                └────────┬─────────┘
                         │
                         │    ┌───────────────────────────┐
                         │    │   COMPETITOR SCRAPER       │
                         │    │   (run separately first)   │
                         │    │   Claude · Gemini          │
                         │    │   ChatGPT · Perplexity     │
                         │    │   60-day lookback          │
                         │    └─────────────┬─────────────┘
                         │                  │
                         │   competitor_campaigns.json
                         │                  │
                         └──────────┬───────┘
                                    │
                                    ▼
                          ┌──────────────────┐
                          │  SEGMENT         │
                          │  TAGGER          │
                          │  Need state ×    │
                          │  Campaign match  │
                          │  Churn scores    │
                          └────────┬─────────┘
                                   │
                                   ▼
                          ┌──────────────────┐
                          │  PROMPT          │
                          │  GENERATOR       │
                          │  Auto-builds     │
                          │  LLM prompts     │
                          └────────┬─────────┘
                                   │
                                   ▼
                          ┌──────────────────┐
                          │  CONTENT         │
                          │  AGENT           │
                          │  Azure OpenAI    │
                          │  GPT generates   │
                          │  content         │
                          └────────┬─────────┘
                                   │
           ┌───────────────────────┼───────────────────────┐
           │                       │                        │
           ▼                       ▼                        ▼
      💬 Teams                 📧 Email               💼 LinkedIn
      📱 SMS                   🎯 Retargeting

                                   │
                                   ▼
                       ↺  LEARNING LOOP
                       Campaign outcomes feed
                       back into churn scoring
                       and prompt refinement
```

---

## Environment Variables Reference

```bash
# Azure OpenAI — LLM
AZURE_OPENAI_API_KEY=              # Your Azure OpenAI API key
AZURE_OPENAI_ENDPOINT=             # https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=           # Deployment name e.g. gpt-5.4-gamma
AZURE_OPENAI_API_VERSION=          # e.g. 2024-12-01-preview

# Azure OpenAI — Embeddings
AZURE_EMBEDDING_DEPLOYMENT=        # e.g. text-embedding-3-small-gamma
AZURE_EMBEDDING_API_VERSION=       # e.g. 2024-12-01-preview

# Flask
FLASK_SECRET_KEY=                  # Any random string
FLASK_DEBUG=True                   # Set False in production

# Company
COMPANY_NAME=Microsoft
COMPANY_PRODUCT=Microsoft Copilot

# Force fresh scrape (optional)
FORCE_SCRAPE=1                     # Set to 1 to bypass cache
```

---

## Tech Stack Reference

| Layer | Technology | Why |
|---|---|---|
| LLM | Azure OpenAI GPT-5.4 | Enterprise-grade, compliant, Microsoft ecosystem |
| Embeddings | Azure OpenAI text-embedding-3-small | Vector similarity for need state matching |
| Backend | Python 3.10+ / Flask 3.0 | Lightweight, fast, easy to run locally |
| Scraping | BeautifulSoup4 + Requests | Robust HTML parsing with graceful failure |
| Frontend | Vanilla JS + Chart.js 4.4 | No build step, single HTML file, runs anywhere |
| HTTP Client | httpx 0.27.2 | Pinned version to avoid the proxies conflict error |
| Data | Pandas + CSV + JSON | Simple local file reading, no database required |

---

*That is the complete project — from the problem it solves, to every agent, every file, every error, and every column of data. If you can read this document, you can understand, run, and explain the entire Microsoft Conquest Agent.*
