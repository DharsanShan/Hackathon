"""
Automated Prompt Generator — Microsoft Edition
================================================
Builds context-aware prompts per customer per channel,
informed by:
  - Need state analysis
  - Competitor campaign that is targeting this customer
  - Survey pain points and desired features
  - AI maturity level
  - Product usage signals from local data
"""

CHANNEL_GUIDANCE = {
    "email": "Formal Microsoft tone. Subject line + body. 150-200 words. One CTA. Reference their specific Microsoft product.",
    "push": "Under 80 chars. Copilot brand. Urgency. Single emoji allowed.",
    "linkedin": "Professional. 80-120 words. Value-led. No hard sell. Microsoft business angle.",
    "sms": "Under 140 chars. First name. One link. Conversational.",
    "paid_retargeting": "Ad format: Headline (30 chars) + Description (90 chars) + CTA (15 chars). Microsoft brand voice.",
    "teams_message": "Conversational. 60-100 words. Inside Microsoft ecosystem. Direct and helpful. One action card.",
}

MATURITY_TONE = {
    "Expert":       "peer-to-peer technical tone — assume they know the product deeply",
    "Advanced":     "consultative tone — offer advanced tips and roadmap previews",
    "Intermediate": "helpful coaching tone — focus on unlocking features they have not tried",
    "Beginner":     "warm and simple — avoid jargon, focus on one quick win",
    "Unknown":      "helpful and clear — keep it straightforward",
}

SWITCHING_URGENCY = {
    "Very High": "CRITICAL — act now, this customer is actively evaluating leaving",
    "High":      "HIGH — competitor campaign directly targeting their use case",
    "Medium":    "MEDIUM — awareness campaign to reinforce Microsoft value",
    "Low":       "LOW — loyalty reinforcement, no hard sell needed",
    "Very Low":  "VERY LOW — appreciation message, mention new features",
}


def build_retention_prompt(customer: dict, channel: str) -> str:
    """
    Automatically builds a context-aware retention prompt
    for a Microsoft customer being targeted by a competitor campaign.
    """
    ch_guide       = CHANNEL_GUIDANCE.get(channel, "Professional. Concise. One CTA.")
    maturity_tone  = MATURITY_TONE.get(customer.get("survey_ai_maturity","Unknown"), MATURITY_TONE["Unknown"])
    urgency        = SWITCHING_URGENCY.get(customer.get("survey_switching_intent","Medium"), SWITCHING_URGENCY["Medium"])
    primary_ns     = customer.get("primary_need_state","")
    pain_point     = customer.get("survey_pain_point","")
    desired        = customer.get("survey_desired_feature","")
    top_threat     = customer.get("top_threat_competitor","a competitor")
    campaign       = customer.get("matched_campaigns", [{}])[0] if customer.get("matched_campaigns") else {}
    comp_offer     = campaign.get("offer","")
    comp_headline  = campaign.get("headline","")
    ms_risk        = campaign.get("microsoft_risk","")
    open_feedback  = customer.get("survey_open_feedback","")

    return f"""You are a Microsoft Copilot senior retention marketing specialist.

━━━━━━━━━━━━ CUSTOMER CONTEXT ━━━━━━━━━━━━
Company:             {customer['company']}
Industry:            {customer['industry']}
Plan:                {customer['plan']}  (MRR: ${customer['mrr']}/mo · ARR: ${customer.get('arr', customer['mrr']*12):,}/yr)
Tenure:              {customer.get('tenure_months','?')} months
Region:              {customer.get('region','')}

━━━━━━━━━━━━ MICROSOFT PRODUCT USAGE ━━━━━━━━━━━━
Primary Product:     {customer.get('feature_last_used','')}
Copilot Usage Score: {customer.get('copilot_usage_score',0)}/100
M365 Usage Score:    {customer.get('m365_usage_score',0)}/100
Days Since Login:    {customer.get('days_since_login',0)}
Support Tickets:     {customer.get('support_tickets',0)} open

━━━━━━━━━━━━ NEED STATE ANALYSIS ━━━━━━━━━━━━
Primary Need State:  {primary_ns}
All Need States:     {', '.join(customer.get('all_need_states',[]))}
AI Maturity:         {customer.get('survey_ai_maturity','')}

━━━━━━━━━━━━ SURVEY INTELLIGENCE ━━━━━━━━━━━━
NPS Score:           {customer.get('nps_score','?')}/10
Satisfaction:        {customer.get('survey_satisfaction','?')}/10
Switching Intent:    {customer.get('survey_switching_intent','')}
Top Pain Point:      {pain_point}
Desired Feature:     {desired}
Open Feedback:       {open_feedback}

━━━━━━━━━━━━ COMPETITOR THREAT ━━━━━━━━━━━━
Competitor:          {top_threat}
Campaign:            {comp_headline}
Their Offer:         {comp_offer}
Why Microsoft Risks: {ms_risk}
Threat Level:        {customer.get('top_threat_level','')}

━━━━━━━━━━━━ CHANNEL & TONE ━━━━━━━━━━━━
Channel:             {channel.upper()}
Channel rules:       {ch_guide}
Tone:                {maturity_tone}
Urgency:             {urgency}

━━━━━━━━━━━━ WRITING INSTRUCTIONS ━━━━━━━━━━━━
1. This customer's PRIMARY NEED is {primary_ns}. Lead with Microsoft's answer to this need.
2. Address their specific pain point ({pain_point}) by showing Microsoft Copilot ALREADY solves or is solving it.
3. The competitor ({top_threat}) is offering: "{comp_offer}" — counter this with Microsoft's unique advantage (security, enterprise integration, compliance, M365 ecosystem).
4. Reference their specific product ({customer.get('feature_last_used','Microsoft Copilot')}) to show you know their workflow.
5. NEVER mention churn, cancellation, or that you know they are at risk.
6. DO NOT name the competitor directly — instead position Microsoft as the superior choice.
7. End with exactly ONE clear CTA appropriate for {channel}.
8. Match the {customer.get('survey_ai_maturity','')} maturity tone — {maturity_tone}.

OUTPUT: Return ONLY the final message, ready to send. No preamble."""


def build_exec_summary_prompt(analysis: dict) -> str:
    """Builds boardroom-ready executive summary prompt for Microsoft CXO."""
    at_risk    = analysis.get("at_risk", [])
    targeted   = analysis.get("targeted", [])
    by_comp    = analysis.get("by_competitor", {})
    mrr        = analysis.get("mrr_at_risk", 0)
    campaigns  = analysis.get("active_campaigns", [])

    top_comp   = max(by_comp, key=by_comp.get) if by_comp else "Unknown"
    top_ns_map: dict = {}
    for c in at_risk:
        ns = c.get("primary_need_state","")
        top_ns_map[ns] = top_ns_map.get(ns, 0) + 1
    top_ns = max(top_ns_map, key=top_ns_map.get) if top_ns_map else "Content Creation"

    return f"""You are advising the Microsoft CMO and VP of Customer Success.
Write a 3-paragraph executive summary for the CXO retention intelligence dashboard.

━━━━━━━━━━━━ DATA SUMMARY ━━━━━━━━━━━━
Total customers analysed:        {analysis.get('total',0)}
Customers at risk:               {len(at_risk)}
Customers campaign-targeted:     {len(targeted)}
Total MRR at risk:               ${mrr:,}/month (${mrr*12:,}/year)
Active competitor campaigns:     {len(campaigns)}
Top competitor threat:           {top_comp} ({by_comp.get(top_comp,0)} customers)
Highest-risk need state:         {top_ns}
Potential revenue if 40% saved:  ${mrr*12*0.40:,.0f}/year

━━━━━━━━━━━━ ACTIVE COMPETITOR CAMPAIGNS ━━━━━━━━━━━━
{chr(10).join([f"- {c['competitor']}: {c['headline'][:80]}" for c in campaigns[:4]])}

STRUCTURE:
Para 1: Revenue risk scale — how many customers, how much ARR, which competitor is the biggest threat.
Para 2: Need state analysis — which customer need states are most exposed and why competitors are winning there.
Para 3: Recommended action — targeted retention plays by segment, with expected ROI at 40% retention rate.

STYLE: Boardroom-ready. Data-precise. Under 250 words. No bullets. Flowing paragraphs."""
