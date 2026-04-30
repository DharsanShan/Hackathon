"""
Agent 3 — ROI Optimisation Agent
===================================
Ranks at-risk customers by revenue impact and
recommends budget allocation across channels.
"""

CHANNEL_COST = {
    "email":            0.02,
    "push":             0.005,
    "linkedin":         1.20,
    "sms":              0.05,
    "paid_retargeting": 0.85,
    "teams_message":    0.01,
}

CHANNEL_CVR = {
    "email":            0.18,
    "push":             0.12,
    "linkedin":         0.22,
    "sms":              0.15,
    "paid_retargeting": 0.20,
    "teams_message":    0.25,
}

# Microsoft customers prefer these channels by plan
PLAN_CHANNEL = {
    "Enterprise": "teams_message",
    "Business":   "email",
    "Starter":    "email",
}


def get_best_channel(customer: dict) -> str:
    return PLAN_CHANNEL.get(customer.get("plan","Business"), "email")


def calculate_roi(customer: dict, channel: str = None) -> dict:
    channel      = channel or get_best_channel(customer)
    cost         = CHANNEL_COST.get(channel, 0.50)
    cvr          = CHANNEL_CVR.get(channel, 0.15)
    expected_rev = customer["mrr"] * 12 * cvr
    roi_pct      = round(((expected_rev - cost) / max(cost, 0.001)) * 100, 1)
    priority     = "HIGH" if roi_pct > 5000 else "MEDIUM" if roi_pct > 1000 else "LOW"
    return {
        "recommended_channel": channel,
        "cost_per_send":       round(cost, 3),
        "conv_rate_pct":       round(cvr * 100, 1),
        "expected_rev":        round(expected_rev, 2),
        "roi_pct":             roi_pct,
        "priority":            priority,
    }


def rank_by_roi(customers: list) -> list:
    ranked = []
    for c in customers:
        roi = calculate_roi(c)
        ranked.append({**c, **roi})
    return sorted(ranked, key=lambda x: x["roi_pct"], reverse=True)


def channel_budget_split(customers: list, total_budget: float = 5000.0) -> dict:
    scores: dict = {}
    for c in customers:
        ch = get_best_channel(c)
        scores[ch] = scores.get(ch, 0) + c["churn_score"] * c["mrr"]
    total = sum(scores.values()) or 1
    return {
        ch: round((s / total) * total_budget, 2)
        for ch, s in sorted(scores.items(), key=lambda x: -x[1])
    }
