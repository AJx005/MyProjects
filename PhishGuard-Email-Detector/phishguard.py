#!/usr/bin/env python3
"""
PhishGuard — AI-powered phishing email detector
Uses the Anthropic API to analyze emails for phishing indicators.
"""

import os
import json
import anthropic

# ── Setup ─────────────────────────────────────────────
client = anthropic.Anthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY")
)

SYSTEM_PROMPT = """You are a cybersecurity expert specialising in phishing detection.
Analyse the provided email for phishing indicators.

Respond ONLY with a JSON object — no markdown, no backticks:
{
  "verdict": "safe" | "suspicious" | "phishing",
  "risk_score": <integer 0–100>,
  "summary": "<2–3 sentence plain-English finding>",
  "flags": [
    {
      "name": "<short flag name>",
      "severity": "high" | "medium" | "low",
      "description": "<why this is concerning>",
      "evidence": "<exact text/element that triggered the flag>"
    }
  ]
}

Severity guide:
- high   : spoofed domain, credential requests, deceptive URLs, typosquatting
- medium : urgency language, generic greeting, mismatched branding
- low    : minor anomalies, unusual formatting, circumstantial red flags"""


# ── Core analyser ─────────────────────────────────────
def analyse_email(
    body: str,
    sender: str = "",
    subject: str = ""
) -> dict:
    """
    Analyse an email for phishing indicators.

    Args:
        body    : The full message body (required).
        sender  : The From address (optional, improves accuracy).
        subject : The Subject line (optional, improves accuracy).

    Returns:
        dict with keys: verdict, risk_score, summary, flags
    """
    user_content = f"""From: {sender or 'Not provided'}
Subject: {subject or 'Not provided'}

Body:
{body}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}]
    )

    raw = message.content[0].text.strip()
    return json.loads(raw)


# ── Pretty printer ────────────────────────────────────
SEV_ICONS = {"high": "🔴", "medium": "🟡", "low": "🔵"}
VERDICT_ICONS = {"safe": "✅", "suspicious": "⚠️ ", "phishing": "🚨"}

def print_report(result: dict) -> None:
    v = result["verdict"]
    icon = VERDICT_ICONS.get(v, "❓")

    print(f"\n{'═'*54}")
    print(f"  {icon}  VERDICT: {v.upper()}  —  Risk score: {result['risk_score']}/100")
    print(f"{'═'*54}")
    print(f"\n  {result['summary']}\n")

    flags = result.get("flags", [])
    if not flags:
        print("  No warning signs detected.\n")
        return

    print(f"  Indicators found: {len(flags)}\n")
    for f in flags:
        sev_icon = SEV_ICONS.get(f["severity"], "⚪")
        print(f"  {sev_icon} [{f['severity'].upper()}] {f['name']}")
        print(f"     {f['description']}")
        if f.get("evidence"):
            print(f"     Evidence: \"{f['evidence']}\"")
        print()


# ── CLI entry point ───────────────────────────────────
if __name__ == "__main__":
    print("PhishGuard — paste your email then press Ctrl+D (Mac/Linux) or Ctrl+Z (Windows)")
    print("Optional — From address (press Enter to skip):")
    sender = input("> ").strip()

    print("Optional — Subject (press Enter to skip):")
    subject = input("> ").strip()

    print("Paste message body:")
    lines = []
    try:
        while True:
            lines.append(input())
    except EOFError:
        pass

    body = "\n".join(lines)
    if not body.strip():
        print("No message body provided. Exiting.")
    else:
        print("\nAnalysing…")
        result = analyse_email(body, sender, subject)
        print_report(result)
