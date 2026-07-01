import json
from datetime import datetime

import anthropic

import config
from db.atlas_client import get_collection
from db.memory_store import get_all_memories
from db.timeseries_store import get_confidence_history

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def advise(session_id: str, match_rate: float, total_transactions: int) -> dict:
    """Provide GO / NOT_READY cutover recommendation based on confidence metrics."""

    history  = get_confidence_history(session_id)
    memories = get_all_memories(session_id)

    mem_context  = "\n".join(f"[{m['agent']}] {m['content']}" for m in memories[-12:])
    hist_summary = json.dumps(history, indent=2, default=str)

    prompt = f"""You are a migration cutover advisor.

CONFIDENCE METRICS:
  Current match rate    : {match_rate * 100:.2f}%
  Transactions validated: {total_transactions}
  Required threshold    : {config.CONFIDENCE_THRESHOLD * 100:.1f}%

CONFIDENCE HISTORY:
{hist_summary}

AGENT EXECUTION SUMMARY:
{mem_context}

Provide a cutover recommendation as a JSON object (no markdown):
{{
  "recommendation"  : "GO" | "NOT_READY" | "CONDITIONAL",
  "confidence_score": <0.0–1.0>,
  "reasoning"       : "...",
  "risks"           : ["risk 1", "risk 2"],
  "next_steps"      : ["step 1", "step 2"],
  "estimated_savings": {{
    "time_saved_months": <number>,
    "cost_saved_usd"   : <number>,
    "risk_reduction"   : "description"
  }}
}}"""

    message = client.messages.create(
        model=config.MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    raw   = message.content[0].text
    start = raw.find("{")
    end   = raw.rfind("}") + 1
    advice = json.loads(raw[start:end])

    get_collection("audit").insert_one({
        "session_id":       session_id,
        "agent":            "cutover_advisor",
        "action":           "advise",
        "recommendation":   advice.get("recommendation"),
        "confidence_score": advice.get("confidence_score"),
        "timestamp":        datetime.utcnow(),
    })

    return advice
