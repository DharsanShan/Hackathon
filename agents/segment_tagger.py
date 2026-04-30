"""
Agent 2 — Segment Tagger
==========================
After need state analysis and competitor scraping,
this agent MATCHES customers to competitor campaigns
based on overlapping need states.

Logic:
  Customer need state ∩ Competitor campaign target need states → TAGGED

Tagged customers are the highest-priority retention targets
because a competitor is actively running a campaign
targeting exactly what this customer needs.
"""


def tag_customers_to_campaigns(
    customers: list,
    campaigns: list
) -> list:
    """
    For each customer, find which competitor campaigns
    directly target their need state(s).

    Args:
        customers: Enriched customer list from need_state_agent
        campaigns: Scraped/mock competitor campaigns

    Returns:
        Customer list with competitor_campaigns_matched field added
    """
    tagged = []
    for customer in customers:
        customer_need_states = set(customer.get("all_need_states", []))
        primary_ns           = customer.get("primary_need_state", "")

        matched_campaigns = []
        for campaign in campaigns:
            campaign_targets = set(campaign.get("target_need_states", []))
            overlap          = customer_need_states & campaign_targets

            if overlap:
                matched_campaigns.append({
                    "competitor":       campaign["competitor"],
                    "vendor":           campaign["vendor"],
                    "campaign_type":    campaign["campaign_type"],
                    "headline":         campaign["headline"],
                    "offer":            campaign.get("offer", ""),
                    "threat_level":     campaign["threat_level"],
                    "matched_on":       list(overlap),
                    "primary_match":    primary_ns in campaign_targets,
                    "microsoft_risk":   campaign.get("microsoft_risk", ""),
                    "date":             campaign.get("date", ""),
                    "source":           campaign.get("source", ""),
                })

        # sort matched campaigns: primary match + highest threat first
        matched_campaigns.sort(
            key=lambda x: (not x["primary_match"],
                           {"CRITICAL":0,"HIGH":1,"MEDIUM":2,"LOW":3}.get(x["threat_level"], 3))
        )

        # derive competitor tag string and top threat
        competitors_targeting = list({c["competitor"] for c in matched_campaigns})
        top_threat = matched_campaigns[0] if matched_campaigns else None

        # compute exposure score: 0-100
        if not matched_campaigns:
            exposure = 0
        else:
            threat_weights = {"CRITICAL": 40, "HIGH": 25, "MEDIUM": 15, "LOW": 5}
            exposure = min(100, sum(
                threat_weights.get(c["threat_level"], 5) for c in matched_campaigns
            ))

        tagged.append({
            **customer,
            "matched_campaigns":      matched_campaigns,
            "competitors_targeting":  competitors_targeting,
            "campaign_exposure_score":exposure,
            "top_threat_competitor":  top_threat["competitor"] if top_threat else None,
            "top_threat_level":       top_threat["threat_level"] if top_threat else "NONE",
            "is_campaign_targeted":   len(matched_campaigns) > 0,
        })

    return tagged


def compute_churn_score(customer: dict) -> int:
    """
    Composite churn score (0–100) combining:
    - Product usage signals (local data)
    - Survey switching intent
    - Competitor campaign exposure
    - NPS score
    - Days since login
    """
    # usage drop signal
    copilot_score   = customer.get("copilot_usage_score", 50)
    usage_penalty   = max(0, (100 - copilot_score) * 0.25)

    # survey signals
    switch_map      = {"Very High":35, "High":25, "Medium":15, "Low":5, "Very Low":2, "Unknown":10}
    switch_score    = switch_map.get(customer.get("survey_switching_intent","Unknown"), 10)

    # NPS
    nps             = customer.get("nps_score", 7)
    nps_penalty     = max(0, (10 - nps) * 2.5)

    # days since login
    days            = customer.get("days_since_login", 0)
    recency_penalty = min(20, days * 0.5)

    # competitor campaign exposure
    exposure        = customer.get("campaign_exposure_score", 0) * 0.15

    raw = usage_penalty + switch_score + nps_penalty + recency_penalty + exposure
    return min(100, int(raw))


def run_segment_tagging(customers: list, campaigns: list) -> dict:
    """
    Full segment tagging pipeline.
    Returns enriched customers with churn scores and campaign tags.
    """
    tagged   = tag_customers_to_campaigns(customers, campaigns)

    # compute final churn scores
    for c in tagged:
        c["churn_score"] = compute_churn_score(c)

    # sort by churn score descending
    tagged.sort(key=lambda x: x["churn_score"], reverse=True)

    # at-risk threshold
    at_risk  = [c for c in tagged if c["churn_score"] >= 40]
    safe     = [c for c in tagged if c["churn_score"] < 40]
    targeted = [c for c in tagged if c["is_campaign_targeted"]]

    # campaign exposure summary
    by_competitor: dict = {}
    for c in targeted:
        for comp in c["competitors_targeting"]:
            by_competitor[comp] = by_competitor.get(comp, 0) + 1

    return {
        "all_customers":    tagged,
        "at_risk":          at_risk,
        "safe":             safe,
        "targeted":         targeted,
        "total":            len(tagged),
        "at_risk_count":    len(at_risk),
        "targeted_count":   len(targeted),
        "by_competitor":    by_competitor,
        "mrr_at_risk":      sum(c["mrr"] for c in at_risk),
        "arr_at_risk":      sum(c["mrr"] * 12 for c in at_risk),
    }


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from data.loader import load_merged
    from agents.need_state_agent import run_need_state_analysis
    from scrapers.competitor_scraper import scrape_all_competitors

    customers  = load_merged()
    ns_result  = run_need_state_analysis(customers)
    campaigns  = scrape_all_competitors()
    result     = run_segment_tagging(ns_result["customers"], campaigns)

    print(f"\nSegment Tagging Results:")
    print(f"  Total customers:    {result['total']}")
    print(f"  At risk:            {result['at_risk_count']}")
    print(f"  Campaign targeted:  {result['targeted_count']}")
    print(f"  MRR at risk:        ${result['mrr_at_risk']:,}")
    print(f"\nCompetitor targeting counts:")
    for comp, count in sorted(result["by_competitor"].items(), key=lambda x:-x[1]):
        print(f"  {comp}: {count} customers")
