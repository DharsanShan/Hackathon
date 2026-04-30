"""
Agent 1 — Need State Analysis Agent
======================================
RUNS FIRST in the pipeline before any competitor analysis.

Analyses each Microsoft customer's:
  - Product usage patterns (local data)
  - Survey responses (primary need state, pain points)
  - Feature abandonment signals
  - AI maturity level

Classifies every customer into one or more NEED STATES
which are then used to match against competitor campaigns.

Need States:
  1. Document Intelligence
  2. Data Analysis & Insights
  3. Code Generation & Development
  4. Content Creation
  5. Communication & Email Automation
  6. Meeting & Collaboration Intelligence
  7. Research Assistance
  8. Customer Service Automation
"""

NEED_STATES = [
    "Document Intelligence",
    "Data Analysis & Insights",
    "Code Generation & Development",
    "Content Creation",
    "Communication & Email Automation",
    "Meeting & Collaboration Intelligence",
    "Research Assistance",
    "Customer Service Automation",
]

# Feature → need state mapping
FEATURE_NEED_MAP = {
    "Copilot for Word":       ["Document Intelligence", "Content Creation"],
    "Copilot for Excel":      ["Data Analysis & Insights"],
    "Copilot for Teams":      ["Meeting & Collaboration Intelligence"],
    "Copilot for Outlook":    ["Communication & Email Automation"],
    "Copilot for PowerPoint": ["Content Creation"],
    "Azure OpenAI":           ["Code Generation & Development", "Customer Service Automation"],
    "GitHub Copilot":         ["Code Generation & Development"],
}

# Primary use case → need state mapping
USE_CASE_MAP = {
    "Document Summarisation":       "Document Intelligence",
    "Data Analysis":                "Data Analysis & Insights",
    "Code Generation":              "Code Generation & Development",
    "Content Creation":             "Content Creation",
    "Email Drafting":               "Communication & Email Automation",
    "Meeting Summaries":            "Meeting & Collaboration Intelligence",
    "Research Assistance":          "Research Assistance",
    "Customer Service Automation":  "Customer Service Automation",
    "Presentation Creation":        "Content Creation",
}

# Need state urgency weights — some are more at-risk than others
NEED_STATE_URGENCY = {
    "Document Intelligence":           0.70,
    "Data Analysis & Insights":        0.85,
    "Code Generation & Development":   0.75,
    "Content Creation":                0.90,
    "Communication & Email Automation":0.65,
    "Meeting & Collaboration Intelligence": 0.80,
    "Research Assistance":             0.60,
    "Customer Service Automation":     0.55,
}


def analyse_need_states(customer: dict) -> dict:
    """
    Determine the primary and secondary need states for a customer.

    Args:
        customer: Merged customer + survey dict from data/loader.py

    Returns:
        customer dict enriched with need_state analysis
    """
    need_states = set()

    # 1. From survey — most reliable signal
    survey_ns = customer.get("survey_need_state", "")
    if survey_ns and survey_ns in NEED_STATES:
        need_states.add(survey_ns)

    # 2. From feature last used
    feature = customer.get("feature_last_used", "")
    for f, ns_list in FEATURE_NEED_MAP.items():
        if f.lower() in feature.lower():
            need_states.update(ns_list)

    # 3. From primary use case
    use_case = customer.get("primary_use_case", "")
    for uc, ns in USE_CASE_MAP.items():
        if uc.lower() in use_case.lower():
            need_states.add(ns)

    # 4. From usage scores — infer secondary needs
    if customer.get("azure_usage_score", 0) > 60:
        need_states.add("Code Generation & Development")
    if customer.get("copilot_usage_score", 0) < 30:
        # low copilot usage = content creation pain
        need_states.add("Content Creation")

    # primary need state — survey wins, else most-used feature
    primary = survey_ns if survey_ns in NEED_STATES else (
        USE_CASE_MAP.get(use_case, list(need_states)[0] if need_states else "Content Creation")
    )

    # need state urgency score
    urgency = NEED_STATE_URGENCY.get(primary, 0.70)
    switch_map = {
        "Very High": 1.0, "High": 0.75,
        "Medium": 0.50, "Low": 0.25, "Very Low": 0.10, "Unknown": 0.40,
    }
    switch_weight = switch_map.get(customer.get("survey_switching_intent", "Unknown"), 0.40)
    need_state_risk = round(urgency * switch_weight, 2)

    return {
        **customer,
        "primary_need_state":    primary,
        "all_need_states":       list(need_states),
        "need_state_risk_score": need_state_risk,
    }


def run_need_state_analysis(customers: list) -> dict:
    """
    Run need state analysis across all customers.

    Returns:
        dict with enriched customer list + need state distribution
    """
    enriched = [analyse_need_states(c) for c in customers]

    # distribution by need state
    distribution: dict = {}
    for c in enriched:
        ns = c["primary_need_state"]
        distribution[ns] = distribution.get(ns, 0) + 1

    # high-risk need states — switching intent High/Very High
    high_risk = [
        c for c in enriched
        if c.get("survey_switching_intent") in ("High", "Very High")
    ]

    # segment by AI maturity
    by_maturity: dict = {}
    for c in enriched:
        m = c.get("survey_ai_maturity", "Unknown")
        by_maturity[m] = by_maturity.get(m, 0) + 1

    return {
        "customers":         enriched,
        "distribution":      distribution,
        "high_risk_count":   len(high_risk),
        "high_risk":         high_risk,
        "by_maturity":       by_maturity,
        "total":             len(enriched),
    }


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from data.loader import load_merged
    customers = load_merged()
    result    = run_need_state_analysis(customers)
    print(f"\nNeed State Distribution ({result['total']} customers):\n")
    for ns, count in sorted(result["distribution"].items(), key=lambda x: -x[1]):
        print(f"  {ns:<42} {count} customers")
    print(f"\nHigh switching intent: {result['high_risk_count']} customers")
