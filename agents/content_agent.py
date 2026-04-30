"""
Agent 4 — Content Generation Agent
=====================================
Uses the Automated Prompt Generator to build
context-aware prompts and generate personalised
Microsoft retention content per customer per channel.
"""
from utils.azure_client import chat_complete
from prompts.prompt_generator import build_retention_prompt, build_exec_summary_prompt
from agents.roi_agent import get_best_channel


def generate_content(customer: dict, channel: str = None) -> dict:
    channel = channel or get_best_channel(customer)
    prompt  = build_retention_prompt(customer, channel)
    content = chat_complete([
        {"role":"system","content":"You are a Microsoft Copilot senior retention marketing specialist. Write personalised, human-sounding retention messages that reinforce Microsoft's enterprise value."},
        {"role":"user",  "content":prompt},
    ], temperature=0.75)
    return {
        "customer_id":      customer["customer_id"],
        "company":          customer["company"],
        "channel":          channel,
        "churn_score":      customer.get("churn_score",0),
        "primary_need_state": customer.get("primary_need_state",""),
        "top_threat":       customer.get("top_threat_competitor",""),
        "mrr":              customer["mrr"],
        "content":          content,
        "prompt_used":      prompt,
    }


def generate_executive_summary(analysis: dict) -> str:
    prompt = build_exec_summary_prompt(analysis)
    return chat_complete([
        {"role":"system","content":"You are a strategic advisor to the Microsoft CMO. Write precise, boardroom-ready executive summaries."},
        {"role":"user",  "content":prompt},
    ], temperature=0.5)
