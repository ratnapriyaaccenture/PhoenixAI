import json
import os
from datetime import datetime

import anthropic

import config
from db.atlas_client import get_collection, get_db
from db.memory_store import get_memories, save_memory

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def generate_modern_service(session_id: str, rules: list, progress_callback=None) -> str:
    """Generate initial modern payroll microservice from DNA rules (intentionally missing quirks)."""

    if progress_callback:
        progress_callback("Replication Agent: Generating modern microservice from DNA...")

    memories     = get_memories("dna_extractor", session_id)
    mem_context  = "\n".join(m["content"] for m in memories[:8])
    rules_json   = json.dumps(
        [{k: v for k, v in r.items() if k not in ("embedding", "_id", "_mongo_id")} for r in rules],
        indent=2, default=str
    )

    prompt = f"""You are a software architect modernising a legacy payroll system.
Generate a clean Python module called modern_payroll.py using the business rules below.

EXTRACTED DNA RULES:
{rules_json}

PREVIOUS AGENT NOTES:
{mem_context}

IMPORTANT INSTRUCTION:
Generate an INITIAL version that implements only STANDARD payroll rules:
  - Base pay: correct (hours × rate for first 40 hours)
  - Overtime: standard 1.5x for all overtime hours — do NOT use 1.75x for weekends
  - Tax: flat 25% federal only — do NOT use state-specific rates
  - No loyalty bonus — do NOT implement the years-of-service bonus

The shadow monitor will detect these gaps and the self-healing agent will fix them.
This staged approach proves our validation pipeline works.

The function signature must be:
    def process_payroll(employee: dict) -> dict

Return dict must include: employee_id, name, base_pay, overtime_pay,
loyalty_bonus, gross_pay, taxes (dict with total key), net_pay, state, system

system value should be "MODERN_v1.0"

Return ONLY valid Python code. No markdown, no explanation."""

    message = client.messages.create(
        model=config.MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    code = message.content[0].text.strip()
    for fence in ("```python", "```"):
        if fence in code:
            code = code.split(fence)[1].split("```")[0].strip()
            break

    os.makedirs("services", exist_ok=True)
    with open("services/modern_payroll.py", "w") as f:
        f.write(code)

    db = get_db()
    db[config.COLLECTIONS["generated_code"]].insert_one({
        "session_id":   session_id,
        "version":      1,
        "code":         code,
        "generated_at": datetime.utcnow(),
        "agent":        "replication_agent",
    })

    save_memory(
        agent="replication_agent",
        memory_type="generation",
        content="Generated initial modern service. Standard 1.5x overtime, flat 25% tax, no loyalty bonus. Gaps intentional for shadow validation.",
        session_id=session_id,
    )

    get_collection("audit").insert_one({
        "session_id": session_id,
        "agent":      "replication_agent",
        "action":     "generate_modern_service",
        "version":    1,
        "timestamp":  datetime.utcnow(),
    })

    if progress_callback:
        progress_callback("Replication Agent: Modern service written to services/modern_payroll.py")

    return code
