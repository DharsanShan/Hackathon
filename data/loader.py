"""
Data Loader
===========
Loads Microsoft customer data from LOCAL CSV files
and merges with survey responses from LOCAL JSON.
In production replace file paths with your CRM / CDP / data warehouse.
"""
import os
import json
import csv

BASE_DIR       = os.path.dirname(__file__)
CUSTOMERS_CSV  = os.path.join(BASE_DIR, "local", "microsoft_customers.csv")
SURVEYS_JSON   = os.path.join(BASE_DIR, "surveys", "survey_responses.json")


def load_customers() -> list:
    """Load Microsoft customer records from local CSV."""
    customers = []
    with open(CUSTOMERS_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # cast numeric fields
            row["mrr"]                = int(row["mrr"])
            row["tenure_months"]      = int(row["tenure_months"])
            row["copilot_usage_score"]= int(row["copilot_usage_score"])
            row["m365_usage_score"]   = int(row["m365_usage_score"])
            row["azure_usage_score"]  = int(row["azure_usage_score"])
            row["teams_usage_score"]  = int(row["teams_usage_score"])
            row["days_since_login"]   = int(row["days_since_login"])
            row["support_tickets"]    = int(row["support_tickets"])
            row["nps_score"]          = int(row["nps_score"])
            row["arr"]                = row["mrr"] * 12
            customers.append(row)
    return customers


def load_surveys() -> dict:
    """Load survey responses keyed by customer_id."""
    with open(SURVEYS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    return {s["customer_id"]: s for s in data}


def load_merged() -> list:
    """
    Merge customer records with their survey responses.
    Returns a unified list of enriched customer dicts.
    """
    customers = load_customers()
    surveys   = load_surveys()

    merged = []
    for c in customers:
        survey = surveys.get(c["customer_id"], {})
        merged.append({
            **c,
            # survey fields — prefixed to avoid collisions
            "survey_satisfaction":    survey.get("satisfaction_score", None),
            "survey_recommend":       survey.get("would_recommend", None),
            "survey_pain_point":      survey.get("top_pain_point", ""),
            "survey_desired_feature": survey.get("desired_feature", ""),
            "survey_competitor":      survey.get("competitor_awareness", ""),
            "survey_switching_intent":survey.get("switching_intent", "Unknown"),
            "survey_need_state":      survey.get("primary_need_state", ""),
            "survey_budget_pressure": survey.get("budget_pressure", "Unknown"),
            "survey_ai_maturity":     survey.get("ai_maturity", "Unknown"),
            "survey_open_feedback":   survey.get("open_feedback", ""),
        })
    return merged


if __name__ == "__main__":
    data = load_merged()
    print(f"Loaded {len(data)} merged customer records")
    for d in data[:3]:
        print(f"  {d['customer_id']} | {d['company']:<28} | Need State: {d['survey_need_state']}")
