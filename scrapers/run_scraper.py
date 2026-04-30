"""
╔══════════════════════════════════════════════════════════╗
║         COMPETITOR SCRAPER — Run This First              ║
║                                                          ║
║  Scrapes Claude, Gemini, ChatGPT, Perplexity            ║
║  for the last 60 days of campaigns and signals.          ║
║                                                          ║
║  OUTPUT: data/scraped_cache/competitor_campaigns.json   ║
║                                                          ║
║  Run:  python scrapers/run_scraper.py                   ║
║  Then: python app.py                                     ║
╚══════════════════════════════════════════════════════════╝
"""

import os
import json
import time
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

# ── paths ──────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "scraped_cache")
OUTPUT_FILE= os.path.join(OUTPUT_DIR, "competitor_campaigns.json")

# ── config ─────────────────────────────────────────────────────────────────────
LOOKBACK_DAYS = 60
REQUEST_DELAY = 1.5
TIMEOUT       = 12

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# ── competitor sources ─────────────────────────────────────────────────────────
SOURCES = {
    "Claude": {
        "vendor": "Anthropic",
        "urls": [
            "https://www.anthropic.com/news",
            "https://www.anthropic.com/research",
            "https://www.anthropic.com/claude",
        ],
        "need_keywords": {
            "Document Intelligence":               ["document","pdf","summariz","extract","file upload"],
            "Code Generation & Development":       ["code","developer","api","github","programm","engineer"],
            "Content Creation":                    ["creat","writ","content","draft","generat","blog"],
            "Research Assistance":                 ["research","academ","scholar","citat","source"],
            "Data Analysis & Insights":            ["data","analys","insight","excel","chart","spread"],
            "Communication & Email Automation":    ["email","communicat","message","outreach","inbox"],
            "Meeting & Collaboration Intelligence":["meeting","collaborat","team","transcript","summar"],
            "Customer Service Automation":         ["customer service","support","chatbot","automat","agent"],
        },
        "ms_attack_keywords": [
            "enterprise","microsoft","office","workspace",
            "productivity","switch","alternative","copilot","365"
        ],
    },
    "ChatGPT": {
        "vendor": "OpenAI",
        "urls": [
            "https://openai.com/blog",
            "https://openai.com/index/",
            "https://openai.com/chatgpt",
        ],
        "need_keywords": {
            "Data Analysis & Insights":            ["data analysis","advanced data","excel","csv","spreadsheet","formula"],
            "Code Generation & Development":       ["code","github","developer","programm","codex","gpt-4o"],
            "Content Creation":                    ["creat","writ","generat","image","dall-e","sora"],
            "Document Intelligence":               ["pdf","document","file","upload","summariz"],
            "Research Assistance":                 ["research","browse","search","web","bing"],
            "Customer Service Automation":         ["api","enterprise","custom gpt","assistant","automat"],
            "Communication & Email Automation":    ["email","draft","write","communicat"],
            "Meeting & Collaboration Intelligence":["meeting","transcript","whisper","audio","voice"],
        },
        "ms_attack_keywords": [
            "microsoft","copilot","azure","office","365",
            "enterprise","teams","outlook","alternative","switch","migrat"
        ],
    },
    "Gemini": {
        "vendor": "Google",
        "urls": [
            "https://blog.google/technology/ai/",
            "https://workspace.google.com/blog/",
            "https://ai.google.dev/gemini-api/docs",
        ],
        "need_keywords": {
            "Meeting & Collaboration Intelligence":["meet","workspace","docs","sheets","slides","collaborat","gmail"],
            "Communication & Email Automation":    ["gmail","email","draft","smart compose","workspace"],
            "Content Creation":                    ["image","creat","generat","write","gemini"],
            "Data Analysis & Insights":            ["sheets","data","analytics","bigquery","analys"],
            "Code Generation & Development":       ["code","duet","developer","vertex","cloud","kotlin"],
            "Research Assistance":                 ["search","grounding","research","notebooklm","scholar"],
            "Document Intelligence":               ["docs","pdf","document","drive","summariz"],
            "Customer Service Automation":         ["contact center","agent","support","customer","ccai"],
        },
        "ms_attack_keywords": [
            # explicit Microsoft references
            "microsoft","office","365","teams","outlook","azure","copilot",
            "workspace migration","switch","alternative","migrat",
            # Google Workspace IS the M365 alternative — any Workspace content is a threat
            "workspace","google workspace","google docs","google sheets",
            "google meet","google slides","gmail","google drive",
            # AI features that directly overlap with Microsoft Copilot
            "gemini","ai in","with ai","ai-powered","ai feature",
            "generate","create with","write with","summarize",
            # product announcement terms signal new competitive capability
            "announc","cloud next","new ways","drop","update","launch",
        ],
    },
    "Perplexity": {
        "vendor": "Perplexity AI",
        "urls": [
            "https://blog.perplexity.ai",
            "https://www.perplexity.ai/hub/blog",
        ],
        "need_keywords": {
            "Research Assistance":                 ["research","search","academic","scholar","source","citat","pubmed","arxiv"],
            "Data Analysis & Insights":            ["data","analys","insight","report","dashboard"],
            "Document Intelligence":               ["document","pdf","summariz","upload","file"],
            "Content Creation":                    ["writ","content","generat","draft"],
            "Code Generation & Development":       ["code","developer","api","programm"],
            "Communication & Email Automation":    ["email","communicat","draft"],
            "Meeting & Collaboration Intelligence":["meeting","collaborat","team"],
            "Customer Service Automation":         ["support","automat","chatbot","agent"],
        },
        "ms_attack_keywords": [
            "microsoft","bing","copilot","enterprise","search","alternative"
        ],
    },
}

# ── mock fallback campaigns — used when sites block scraping ───────────────────
def _mock_campaigns():
    now = datetime.now()
    return [
        # ─── Claude ───────────────────────────────────────────────────────────
        {
            "competitor":"Claude","vendor":"Anthropic","campaign_type":"Product Launch",
            "headline":"Claude 4 Opus — 200K context window and best-in-class document analysis for enterprise",
            "detail":"Anthropic launched Claude 4 Opus with 200K token context marketed at enterprise document workflows, directly competing with Microsoft Copilot for Word.",
            "target_need_states":["Document Intelligence","Research Assistance","Content Creation"],
            "threat_level":"HIGH","offer":"Free 30-day enterprise trial — no credit card required",
            "channel":"Blog + LinkedIn + Email","microsoft_risk":"Direct attack on Copilot for Word. 200K context exceeds Copilot document limits.",
            "date":(now-timedelta(days=5)).strftime("%Y-%m-%d"),"source":"anthropic.com/news",
        },
        {
            "competitor":"Claude","vendor":"Anthropic","campaign_type":"Pricing Change",
            "headline":"Claude Pro price cut 30% — now $14/month vs Microsoft Copilot add-on at $30/month",
            "detail":"Anthropic reduced Claude Pro to $14/month targeting SMB and Starter plan Microsoft customers who primarily use Copilot for writing.",
            "target_need_states":["Content Creation","Communication & Email Automation","Document Intelligence"],
            "threat_level":"HIGH","offer":"30% price cut — $14/month vs Microsoft $30/month",
            "channel":"Email + Social + Paid search","microsoft_risk":"Price gap now significant for SMB customers.",
            "date":(now-timedelta(days=32)).strftime("%Y-%m-%d"),"source":"anthropic.com/news",
        },
        {
            "competitor":"Claude","vendor":"Anthropic","campaign_type":"Developer Campaign",
            "headline":"Claude API — repository-level context, explicit GitHub Copilot alternative with $5 free credits",
            "detail":"Targeted developer campaign positioning Claude as GitHub Copilot alternative with $5 free API credit for teams evaluating alternatives.",
            "target_need_states":["Code Generation & Development"],
            "threat_level":"MEDIUM","offer":"$5 free API credits for teams switching from GitHub Copilot",
            "channel":"GitHub + Hacker News + Dev.to","microsoft_risk":"Targeting GitHub Copilot and Azure OpenAI developers directly.",
            "date":(now-timedelta(days=18)).strftime("%Y-%m-%d"),"source":"anthropic.com/news",
        },
        {
            "competitor":"Claude","vendor":"Anthropic","campaign_type":"Feature Launch",
            "headline":"Claude for Teams — shared workspaces and collaborative AI for teams of 5-50 now in beta",
            "detail":"Anthropic launched team workspaces with shared conversations and outputs, targeting Microsoft Teams + Copilot collaboration use case.",
            "target_need_states":["Meeting & Collaboration Intelligence","Content Creation"],
            "threat_level":"MEDIUM","offer":"Beta priority onboarding for teams",
            "channel":"LinkedIn + Email + Product Hunt","microsoft_risk":"Shared workspace competes with Microsoft Teams Copilot.",
            "date":(now-timedelta(days=48)).strftime("%Y-%m-%d"),"source":"anthropic.com/news",
        },
        # ─── ChatGPT ──────────────────────────────────────────────────────────
        {
            "competitor":"ChatGPT","vendor":"OpenAI","campaign_type":"Feature Launch",
            "headline":"ChatGPT Advanced Data Analysis — live Excel uploads with automated formula generation and charts",
            "detail":"Direct attack on Microsoft Copilot for Excel — formula generation, pivot tables, chart output with no M365 required.",
            "target_need_states":["Data Analysis & Insights"],
            "threat_level":"HIGH","offer":"ChatGPT Plus 50% off first 3 months — $10/month",
            "channel":"Product page + Twitter + Email","microsoft_risk":"Feature parity attack on Copilot for Excel. Cheaper and no M365 required.",
            "date":(now-timedelta(days=3)).strftime("%Y-%m-%d"),"source":"openai.com/blog",
        },
        {
            "competitor":"ChatGPT","vendor":"OpenAI","campaign_type":"Comparison Campaign",
            "headline":"Why 50,000 teams switched from Microsoft Copilot to ChatGPT — new case study series",
            "detail":"Direct comparison campaign with case studies from companies switching from Microsoft Copilot, citing better output quality and lower total cost.",
            "target_need_states":["Content Creation","Communication & Email Automation","Data Analysis & Insights"],
            "threat_level":"HIGH","offer":"Free migration support + 60-day trial for Microsoft Copilot users",
            "channel":"LinkedIn ads + Google ads on Microsoft Copilot alternative keywords",
            "microsoft_risk":"Directly poaching Microsoft customers. Bidding on Microsoft Copilot alternative paid search keywords.",
            "date":(now-timedelta(days=41)).strftime("%Y-%m-%d"),"source":"openai.com/blog",
        },
        {
            "competitor":"ChatGPT","vendor":"OpenAI","campaign_type":"Enterprise Campaign",
            "headline":"ChatGPT Enterprise — SOC 2 Type II, no training on your data, custom GPTs for internal tools",
            "detail":"OpenAI expanded enterprise compliance certifications and launched custom GPT builder, targeting Microsoft enterprise security argument.",
            "target_need_states":["Code Generation & Development","Document Intelligence","Customer Service Automation"],
            "threat_level":"MEDIUM","offer":"Enterprise demo + 30-day pilot program",
            "channel":"LinkedIn + Sales outreach + Industry events",
            "microsoft_risk":"Eroding Microsoft enterprise security advantage — OpenAI matching compliance claims.",
            "date":(now-timedelta(days=25)).strftime("%Y-%m-%d"),"source":"openai.com/blog",
        },
        # ─── Gemini ───────────────────────────────────────────────────────────
        {
            "competitor":"Gemini","vendor":"Google","campaign_type":"Pricing Campaign",
            "headline":"Gemini included FREE in Google Workspace Business Starter — zero additional cost for all users",
            "detail":"Google bundled Gemini into all Workspace tiers at no extra cost. SMBs paying for Microsoft 365 Copilot add-on now have a direct free alternative.",
            "target_need_states":["Meeting & Collaboration Intelligence","Communication & Email Automation","Content Creation","Document Intelligence"],
            "threat_level":"CRITICAL","offer":"Free migration from Microsoft 365 + 3 months free Workspace Business",
            "channel":"Google Ads + YouTube + Email + Comparison pages",
            "microsoft_risk":"Zero-cost alternative attacking all Microsoft 365 SMB customers. Free migration removes all switching friction.",
            "date":(now-timedelta(days=1)).strftime("%Y-%m-%d"),"source":"blog.google/technology/ai",
        },
        {
            "competitor":"Gemini","vendor":"Google","campaign_type":"Feature Launch",
            "headline":"Gemini for Google Meet — auto meeting notes, action items, follow-up email drafts",
            "detail":"Deep Gemini integration with Google Meet automatically generating meeting notes, tagging action item owners, drafting follow-up emails.",
            "target_need_states":["Meeting & Collaboration Intelligence","Communication & Email Automation"],
            "threat_level":"HIGH","offer":"Free upgrade for all Workspace users",
            "channel":"In-product + Email to Workspace admins + LinkedIn",
            "microsoft_risk":"Feature-for-feature match against Microsoft Teams Copilot. Zero incremental cost.",
            "date":(now-timedelta(days=14)).strftime("%Y-%m-%d"),"source":"blog.google/technology/ai",
        },
        {
            "competitor":"Gemini","vendor":"Google","campaign_type":"Enterprise Campaign",
            "headline":"Google Workspace migration programme — dedicated engineers to move companies from Microsoft 365",
            "detail":"Structured migration programme with dedicated engineers, data migration, training, and 6-month price lock for companies leaving Microsoft 365.",
            "target_need_states":["Meeting & Collaboration Intelligence","Communication & Email Automation","Document Intelligence","Content Creation"],
            "threat_level":"CRITICAL","offer":"Free migration + dedicated support engineer + 6-month price lock",
            "channel":"Direct sales + LinkedIn + Industry events + Google Ads",
            "microsoft_risk":"Structured programme removing every barrier to leaving Microsoft 365. Highest competitive threat in 5 years.",
            "date":(now-timedelta(days=55)).strftime("%Y-%m-%d"),"source":"workspace.google.com/blog",
        },
        {
            "competitor":"Gemini","vendor":"Google","campaign_type":"Developer Campaign",
            "headline":"Gemini Code Assist — free tier for individual developers in VS Code and JetBrains",
            "detail":"Free tier of Gemini Code Assist for individual developers, directly attacking GitHub Copilot individual tier pricing.",
            "target_need_states":["Code Generation & Development"],
            "threat_level":"MEDIUM","offer":"Free — 2000 code completions/month for individuals",
            "channel":"GitHub + Stack Overflow + YouTube","microsoft_risk":"Free alternative to GitHub Copilot targeting cost-sensitive developers.",
            "date":(now-timedelta(days=38)).strftime("%Y-%m-%d"),"source":"blog.google/technology/ai",
        },
        # ─── Perplexity ───────────────────────────────────────────────────────
        {
            "competitor":"Perplexity","vendor":"Perplexity AI","campaign_type":"Feature Launch",
            "headline":"Perplexity Pro — PubMed, arXiv, Semantic Scholar native integration for research teams",
            "detail":"Native integrations with academic databases directly addressing the gap Microsoft Copilot survey respondents identified as top pain point.",
            "target_need_states":["Research Assistance"],
            "threat_level":"MEDIUM","offer":"Annual plan 30% discount for academic institutions — $120/year",
            "channel":"Academic email + Twitter research community + LinkedIn",
            "microsoft_risk":"Filling the research gap Microsoft Copilot survey respondents flagged as top pain.",
            "date":(now-timedelta(days=8)).strftime("%Y-%m-%d"),"source":"blog.perplexity.ai",
        },
        {
            "competitor":"Perplexity","vendor":"Perplexity AI","campaign_type":"Enterprise Campaign",
            "headline":"Perplexity Enterprise Pro — internal knowledge base + real-time web grounding for knowledge workers",
            "detail":"Enterprise tier combining internal document search with real-time web research, positioning as smarter alternative to Microsoft Copilot for knowledge workers.",
            "target_need_states":["Research Assistance","Document Intelligence","Data Analysis & Insights"],
            "threat_level":"MEDIUM","offer":"Enterprise pilot — 25 seats free for 60 days",
            "channel":"LinkedIn + Direct sales + Product Hunt",
            "microsoft_risk":"Targeting knowledge workers who use Copilot for research and document analysis.",
            "date":(now-timedelta(days=44)).strftime("%Y-%m-%d"),"source":"blog.perplexity.ai",
        },
    ]


# ── scraping helpers ───────────────────────────────────────────────────────────

def _fetch_page(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, "html.parser")
        print(f"         HTTP {resp.status_code}")
    except requests.exceptions.Timeout:
        print(f"         Timeout")
    except Exception as e:
        print(f"         Error: {type(e).__name__}")
    return None


def _extract_items(soup, url):
    items = []
    for tag in ["h1", "h2", "h3"]:
        for el in soup.find_all(tag)[:10]:
            text = el.get_text(strip=True)
            if len(text) > 35:
                nxt  = el.find_next_sibling(["p", "div"])
                desc = nxt.get_text(strip=True)[:250] if nxt else ""
                items.append({"headline": text[:200], "detail": desc, "source_url": url})
    return items[:6]


def _infer_need_states(text, kmap):
    t, found = text.lower(), []
    for ns, kws in kmap.items():
        if any(kw in t for kw in kws):
            found.append(ns)
    return found or ["Content Creation"]


def _infer_threat(text, ms_kws, ns_count, competitor=None):
    """
    Competitor-aware threat scoring.
    For Gemini/Google: any Workspace content is inherently a Microsoft threat
    because Google Workspace is the direct M365 alternative.
    """
    t    = text.lower()
    hits = sum(1 for k in ms_kws if k in t)

    # CRITICAL triggers — explicit attack signals
    if hits >= 4 or "free migration" in t or "switch from microsoft" in t:
        return "CRITICAL"
    if "free" in t and ("migration" in t or "switch" in t or "workspace" in t):
        return "CRITICAL"

    # HIGH triggers
    if hits >= 3 or "copilot alternative" in t or "microsoft 365" in t:
        return "HIGH"
    # Gemini/Google: Cloud Next, Workspace Drop, announcements = HIGH threat
    # because these are direct competitive product updates against M365
    if competitor == "Gemini" and any(w in t for w in [
        "workspace","cloud next","google meet","gmail","google docs",
        "google sheets","gemini app","drop","announc","new ways","new in",
    ]):
        return "HIGH"

    # MEDIUM triggers
    if hits >= 1 or ns_count >= 3:
        return "MEDIUM"
    if competitor == "Gemini" and any(w in t for w in ["ai","generat","creat","write"]):
        return "MEDIUM"

    return "LOW"


def _infer_campaign_type(text):
    t = text.lower()
    if any(w in t for w in ["launch","announc","introduc","new release","released"]): return "Product Launch"
    if any(w in t for w in ["pric","cost","free","discount","plan","tier","cheaper"]): return "Pricing Campaign"
    if any(w in t for w in ["developer","api","sdk","code","engineer","devs"]):        return "Developer Campaign"
    if any(w in t for w in ["enterprise","business","team","organization","b2b"]):     return "Enterprise Campaign"
    if any(w in t for w in ["switch","migrat","alternative","vs ","compari"]):         return "Comparison Campaign"
    return "Feature Launch"


def _in_lookback(date_str):
    try:
        return (datetime.now() - datetime.strptime(date_str, "%Y-%m-%d")).days <= LOOKBACK_DAYS
    except Exception:
        return True


# ── main scraper ───────────────────────────────────────────────────────────────


def _infer_ms_risk(headline, competitor, need_states):
    """Generate a meaningful Microsoft risk description for live scraped content."""
    h     = headline.lower()
    ns_str = ", ".join(need_states[:2])

    # Gemini / Google Workspace specific
    if competitor == "Gemini":
        if "workspace" in h or "cloud next" in h:
            return f"Google Workspace product update directly competes with Microsoft 365 Copilot features covering {ns_str}"
        if "meet" in h:
            return "Google Meet AI update competes directly with Microsoft Teams Copilot meeting intelligence"
        if "gmail" in h or "email" in h:
            return "Gmail AI feature competes with Microsoft Copilot for Outlook email automation"
        if "sheets" in h or "docs" in h or "slides" in h:
            return "Google Workspace productivity AI competes with Microsoft 365 Copilot suite"
        if "generate" in h or "create" in h or "ai" in h:
            return f"Google Gemini AI capability overlaps with Microsoft Copilot for {ns_str}"
        return f"Live Google/Gemini update targeting the same user base as Microsoft Copilot ({ns_str})"

    # Claude / Anthropic
    if competitor == "Claude":
        if "document" in h or "pdf" in h:
            return "Claude document intelligence directly competes with Microsoft Copilot for Word and SharePoint"
        if "code" in h or "api" in h or "developer" in h:
            return "Claude coding capabilities compete with GitHub Copilot and Azure OpenAI"
        if "pric" in h or "cost" in h or "free" in h:
            return "Anthropic pricing change makes Claude more cost-competitive vs Microsoft Copilot add-on"
        return f"Anthropic product update targeting Microsoft Copilot users in {ns_str}"

    # ChatGPT / OpenAI
    if competitor == "ChatGPT":
        if "excel" in h or "data" in h or "analysis" in h:
            return "ChatGPT data analysis directly competes with Microsoft Copilot for Excel"
        if "switch" in h or "migrat" in h or "microsoft" in h:
            return "OpenAI actively targeting Microsoft Copilot users with direct comparison campaign"
        if "enterprise" in h:
            return "ChatGPT Enterprise eroding Microsoft enterprise security differentiation"
        return f"OpenAI product update competing with Microsoft Copilot for {ns_str}"

    # Perplexity
    if competitor == "Perplexity":
        if "research" in h or "pubmed" in h or "arxiv" in h:
            return "Perplexity research features fill gap Microsoft Copilot survey respondents flagged as top pain point"
        return f"Perplexity capability update competing with Microsoft Copilot for {ns_str}"

    return f"Live {competitor} update detected — competes with Microsoft Copilot for {ns_str}"


def scrape_competitor(name, config):
    """Scrape all URLs for one competitor. Returns list of campaign dicts."""
    campaigns = []
    for url in config["urls"]:
        print(f"         GET {url} ... ", end="", flush=True)
        soup = _fetch_page(url)
        if not soup:
            print("skipped")
            continue
        items = _extract_items(soup, url)
        print(f"{len(items)} items")
        for item in items:
            full   = item["headline"] + " " + item["detail"]
            ns     = _infer_need_states(full, config["need_keywords"])
            threat = _infer_threat(full, config["ms_attack_keywords"], len(ns), competitor=name)
            campaigns.append({
                "competitor":         name,
                "vendor":             config["vendor"],
                "campaign_type":      _infer_campaign_type(full),
                "headline":           item["headline"],
                "detail":             item["detail"],
                "target_need_states": ns,
                "threat_level":       threat,
                "offer":              "",
                "channel":            "Web",
                "microsoft_risk":     _infer_ms_risk(item["headline"], name, ns),
                "date":               datetime.now().strftime("%Y-%m-%d"),
                "source":             item["source_url"],
                "scraped":            True,
                "days_ago":           0,
            })
        time.sleep(REQUEST_DELAY)
    return campaigns


def run():
    """
    Main entry point.
    Scrapes all competitors, falls back to mock per competitor if blocked,
    date-filters to last 60 days, deduplicates, and saves to JSON.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    now = datetime.now()

    print(f"\n{'='*62}")
    print(f"  COMPETITOR SCRAPER — Last {LOOKBACK_DAYS} Days")
    print(f"  Started: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Output:  {OUTPUT_FILE}")
    print(f"{'='*62}\n")

    all_campaigns = []
    scrape_log    = {}

    for name, config in SOURCES.items():
        print(f"\n  [{name}] ({config['vendor']}) — {len(config['urls'])} URLs")
        live = scrape_competitor(name, config)

        if live:
            all_campaigns.extend(live)
            scrape_log[name] = {"status": "live", "count": len(live), "source": "web"}
            print(f"  [{name}] ✅ {len(live)} live items collected")
        else:
            mocks = [c for c in _mock_campaigns() if c["competitor"] == name]
            all_campaigns.extend(mocks)
            scrape_log[name] = {"status": "mock_fallback", "count": len(mocks), "source": "mock"}
            print(f"  [{name}] ⚠  All URLs blocked — using {len(mocks)} mock campaigns")

    # ── date filter: last 60 days only ────────────────────────────────────────
    filtered = [c for c in all_campaigns if _in_lookback(c["date"])]

    # ── deduplicate by (competitor, headline prefix) ──────────────────────────
    seen, deduped = set(), []
    for c in filtered:
        key = (c["competitor"], c["headline"][:55].lower().strip())
        if key not in seen:
            seen.add(key)
            c["days_ago"] = (now - datetime.strptime(c["date"], "%Y-%m-%d")).days
            deduped.append(c)

    # ── sort: CRITICAL > HIGH > MEDIUM > LOW, then newest first ──────────────
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    deduped.sort(key=lambda x: (order.get(x.get("threat_level","LOW"), 3), x.get("days_ago", 0)))

    # ── build output payload ──────────────────────────────────────────────────
    output = {
        "scraped_at":      now.isoformat(),
        "lookback_days":   LOOKBACK_DAYS,
        "date_from":       (now - timedelta(days=LOOKBACK_DAYS)).strftime("%Y-%m-%d"),
        "date_to":         now.strftime("%Y-%m-%d"),
        "total_campaigns": len(deduped),
        "scrape_log":      scrape_log,
        "by_threat": {
            t: len([c for c in deduped if c.get("threat_level") == t])
            for t in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        },
        "by_competitor": {
            name: len([c for c in deduped if c["competitor"] == name])
            for name in SOURCES
        },
        "campaigns": deduped,
    }

    # ── save to JSON ──────────────────────────────────────────────────────────
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    # ── print summary ─────────────────────────────────────────────────────────
    print(f"\n{'─'*62}")
    print(f"  SCRAPE COMPLETE")
    print(f"  Total campaigns saved: {len(deduped)}")
    print(f"  Date range:            {output['date_from']} → {output['date_to']}")
    print(f"\n  By threat level:")
    for t, count in output["by_threat"].items():
        bar = "█" * count
        print(f"    {t:<10} {bar} {count}")
    print(f"\n  By competitor:")
    for comp, count in output["by_competitor"].items():
        status = scrape_log.get(comp, {}).get("status", "unknown")
        tag    = "LIVE" if status == "live" else "MOCK"
        print(f"    {comp:<14} {count:2} campaigns  [{tag}]")
    print(f"\n  Saved to: {OUTPUT_FILE}")
    print(f"  Now run:  python app.py")
    print(f"{'─'*62}\n")

    return output


if __name__ == "__main__":
    run()


def scrape_all_competitors(force_refresh=False):
    """Alias for run() — returns campaign list. Used by competitor_scraper.py imports."""
    result = run()
    return result.get("campaigns", [])


def get_scrape_summary():
    """Read metadata from saved JSON."""
    try:
        import json as _json
        with open(OUTPUT_FILE, encoding="utf-8") as f:
            d = _json.load(f)
        return {k: d[k] for k in ["scraped_at","lookback_days","date_from","date_to",
                                    "total_campaigns","scrape_log","by_threat","by_competitor"] if k in d}
    except Exception:
        return {}
