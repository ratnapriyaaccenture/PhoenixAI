import inspect
import json
from datetime import datetime

import anthropic

import config
import sample_legacy.legacy_payroll as legacy
from db.atlas_client import get_collection
from db.memory_store import save_memory
from db.vector_store import store_rule

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def extract_dna(session_id: str, progress_callback=None) -> list:
    """Read legacy payroll source, extract all business rules into MongoDB DNA store."""

    source_code = inspect.getsource(legacy)

    if progress_callback:
        progress_callback("DNA Extractor: Reading legacy system source code...")

    prompt = f"""You are a legacy system DNA extraction specialist.
Analyze the payroll system code below and extract EVERY business rule.

For each rule return a JSON object with:
  rule_id       – unique string e.g. "rule_001"
  rule_name     – short snake_case name
  category      – one of [base_pay, overtime, tax, bonus, deduction]
  description   – plain English explanation
  code_snippet  – the relevant 1-3 lines of code
  quirk         – true if this is non-standard / historically added
  parameters    – dict of key constants used

Return a JSON ARRAY only. No prose, no markdown fences.

LEGACY CODE:
{source_code}"""

    message = client.messages.create(
        model=config.MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text
    start, end = raw.find("["), raw.rfind("]") + 1
    rules: list = json.loads(raw[start:end])

    stored = []
    for rule in rules:
        rule["session_id"]   = session_id
        rule["module"]       = "PAYROLL-CALC"
        rule["extracted_at"] = datetime.utcnow().isoformat()
        rule["validated"]    = False

        rule_copy = rule.copy()
        rule_id = store_rule(rule_copy)
        rule["_mongo_id"] = rule_id
        stored.append(rule)

        if progress_callback:
            quirk_tag = " [QUIRK]" if rule.get("quirk") else ""
            progress_callback(f"  DNA: stored → {rule['rule_name']}{quirk_tag}")

        save_memory(
            agent="dna_extractor",
            memory_type="extracted_rule",
            content=f"{rule['rule_name']}: {rule['description']}",
            session_id=session_id,
        )

    get_collection("audit").insert_one({
        "session_id": session_id,
        "agent":      "dna_extractor",
        "action":     "extract_dna",
        "rules_count": len(stored),
        "timestamp":  datetime.utcnow(),
    })

    if progress_callback:
        progress_callback(f"DNA Extractor: {len(stored)} rules stored in MongoDB Atlas.")

    return stored
