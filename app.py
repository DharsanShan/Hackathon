"""
╔══════════════════════════════════════════════════════════╗
║         MICROSOFT CONQUEST AGENT — app.py               ║
║                                                          ║
║  Reads ALL data from LOCAL files:                        ║
║    • data/local/microsoft_customers.csv                  ║
║    • data/surveys/survey_responses.json                  ║
║    • data/scraped_cache/competitor_campaigns.json        ║
║                                                          ║
║  Run scraper FIRST:  python scrapers/run_scraper.py      ║
║  Then run app:       python app.py                       ║
╚══════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import time
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv

load_dotenv()

from data.loader             import load_merged
from agents.need_state_agent import run_need_state_analysis
from agents.segment_tagger   import run_segment_tagging
from agents.roi_agent        import rank_by_roi, channel_budget_split
from agents.content_agent    import generate_content, generate_executive_summary

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "msft_dev_2026")

# ── file paths ─────────────────────────────────────────────────────────────────
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
CAMPAIGNS_FILE = os.path.join(BASE_DIR, "data", "scraped_cache", "competitor_campaigns.json")


# ── helpers ────────────────────────────────────────────────────────────────────

def _load_campaigns():
    """Load competitor campaigns from local JSON saved by run_scraper.py"""
    if not os.path.exists(CAMPAIGNS_FILE):
        print("\n" + "!"*62)
        print("  ERROR: Competitor campaign data not found.")
        print(f"  Expected: {CAMPAIGNS_FILE}")
        print("")
        print("  Run the scraper first:")
        print("    python scrapers/run_scraper.py")
        print("!"*62 + "\n")
        sys.exit(1)

    with open(CAMPAIGNS_FILE, encoding="utf-8") as f:
        data = json.load(f)

    campaigns  = data.get("campaigns", [])
    meta       = {
        "scraped_at":      data.get("scraped_at", ""),
        "lookback_days":   data.get("lookback_days", 60),
        "date_from":       data.get("date_from", ""),
        "date_to":         data.get("date_to", ""),
        "total_campaigns": data.get("total_campaigns", len(campaigns)),
        "scrape_log":      data.get("scrape_log", {}),
        "by_threat":       data.get("by_threat", {}),
        "by_competitor":   data.get("by_competitor", {}),
    }
    return campaigns, meta


# ── BOOT PIPELINE ──────────────────────────────────────────────────────────────

print("\n" + "="*62)
print("  Microsoft Conquest Agent — Loading Pipeline")
print("="*62)

t0 = time.time()

# Step 1: local customer data + surveys
print("\n  [1/3] Loading local customer data...")
_raw = load_merged()
print(f"        {len(_raw)} customers from CSV + survey JSON")

# Step 2: need state analysis
print("\n  [2/3] Running Need State Analysis Agent...")
_ns  = run_need_state_analysis(_raw)
print(f"        {_ns['total']} customers → {len(_ns['distribution'])} need states")
for ns, count in sorted(_ns["distribution"].items(), key=lambda x: -x[1]):
    print(f"        {'·'} {ns:<44} {count}")

# Step 3: load scraped competitor data from local file
print("\n  [3/3] Loading competitor campaigns from local cache...")
_campaigns, _scrape_meta = _load_campaigns()
print(f"        {len(_campaigns)} campaigns loaded")
print(f"        Scraped at:  {_scrape_meta['scraped_at'][:19]}")
print(f"        Date range:  {_scrape_meta['date_from']} → {_scrape_meta['date_to']}")
for comp, count in _scrape_meta.get("by_competitor", {}).items():
    status = _scrape_meta["scrape_log"].get(comp, {}).get("status", "unknown")
    tag    = "LIVE" if status == "live" else "MOCK"
    print(f"        {'·'} {comp:<14} {count:2} campaigns  [{tag}]")

# Step 4: segment tagging (customer need state × competitor campaign)
print("\n  [+] Segment Tagging — matching customers to campaigns...")
_tagged = run_segment_tagging(_ns["customers"], _campaigns)
print(f"      At-risk:          {_tagged['at_risk_count']} customers")
print(f"      Campaign-targeted:{_tagged['targeted_count']} customers")
print(f"      MRR at risk:      ${_tagged['mrr_at_risk']:,}/month")
print(f"      ARR at risk:      ${_tagged['arr_at_risk']:,}/year")
print(f"\n      Competitor threat:")
for comp, count in sorted(_tagged["by_competitor"].items(), key=lambda x: -x[1]):
    print(f"        · {comp:<14} targeting {count} customers")

_analysis = {
    **_tagged,
    "ns_distribution":  _ns["distribution"],
    "by_maturity":      _ns["by_maturity"],
    "active_campaigns": _campaigns,
    "scrape_meta":      _scrape_meta,
}

print(f"\n{'='*62}")
print(f"  Ready in {time.time()-t0:.1f}s — http://localhost:5000")
print(f"{'='*62}\n")


# ── ROUTES ─────────────────────────────────────────────────────────────────────

@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/overview")
def api_overview():
    ranked = rank_by_roi(_tagged["at_risk"])
    budget = channel_budget_split(_tagged["at_risk"])

    top = []
    for u in ranked[:5]:
        row = {k: v for k, v in u.items() if k != "matched_campaigns"}
        row["campaign_count"] = len(u.get("matched_campaigns", []))
        top.append(row)

    return jsonify({
        "total":            _tagged["total"],
        "at_risk":          _tagged["at_risk_count"],
        "targeted":         _tagged["targeted_count"],
        "mrr_at_risk":      _tagged["mrr_at_risk"],
        "arr_at_risk":      _tagged["arr_at_risk"],
        "potential_save":   round(_tagged["arr_at_risk"] * 0.40),
        "safe":             len(_tagged["safe"]),
        "top_users":        top,
        "budget_split":     budget,
        "by_competitor":    _tagged["by_competitor"],
        "ns_distribution":  _ns["distribution"],
        "by_maturity":      _ns["by_maturity"],
        "campaigns":        _campaigns,
        "scrape_meta":      _scrape_meta,
    })


@app.route("/api/need-states")
def api_need_states():
    return jsonify({
        "distribution": _ns["distribution"],
        "by_maturity":  _ns["by_maturity"],
        "high_risk":    [
            {k: v for k, v in c.items() if k != "matched_campaigns"}
            for c in _ns["high_risk"]
        ],
        "customers": [
            {
                "customer_id":             c["customer_id"],
                "company":                 c["company"],
                "industry":                c["industry"],
                "plan":                    c["plan"],
                "mrr":                     c["mrr"],
                "primary_need_state":      c["primary_need_state"],
                "all_need_states":         c["all_need_states"],
                "survey_switching_intent": c.get("survey_switching_intent", ""),
                "survey_ai_maturity":      c.get("survey_ai_maturity", ""),
                "survey_pain_point":       c.get("survey_pain_point", ""),
                "survey_satisfaction":     c.get("survey_satisfaction", ""),
                "survey_open_feedback":    c.get("survey_open_feedback", ""),
                "survey_competitor":       c.get("survey_competitor", ""),
            }
            for c in _ns["customers"]
        ],
    })


@app.route("/api/campaigns")
def api_campaigns():
    return jsonify({
        "campaigns":    _campaigns,
        "scrape_meta":  _scrape_meta,
        "total":        len(_campaigns),
        "by_threat":    _scrape_meta.get("by_threat", {}),
        "by_competitor":_scrape_meta.get("by_competitor", {}),
        "date_range": {
            "from":          _scrape_meta.get("date_from", ""),
            "to":            _scrape_meta.get("date_to", ""),
            "lookback_days": _scrape_meta.get("lookback_days", 60),
        },
    })


@app.route("/api/users")
def api_users():
    ranked = rank_by_roi(_tagged["at_risk"])
    slim   = []
    for u in ranked:
        row = {k: v for k, v in u.items() if k != "matched_campaigns"}
        row["campaign_count"] = len(u.get("matched_campaigns", []))
        row["top_threat"]     = u.get("top_threat_competitor", "—")
        slim.append(row)
    return jsonify(slim)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data     = request.get_json()
    cust_id  = data.get("customer_id")
    channel  = data.get("channel") or None
    customer = next(
        (c for c in _tagged["all_customers"] if c["customer_id"] == cust_id), None
    )
    if not customer:
        return jsonify({"error": f"Customer {cust_id} not found"}), 404
    try:
        return jsonify(generate_content(customer, channel))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/executive-summary")
def api_executive_summary():
    try:
        return jsonify({"summary": generate_executive_summary(_analysis)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    app.run(debug=debug, port=5000)
