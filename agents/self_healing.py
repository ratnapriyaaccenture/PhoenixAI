import json
from datetime import datetime

import anthropic

import config
from db.atlas_client import get_collection, get_db
from db.memory_store import get_memories, save_memory
from db.timeseries_store import record_confidence

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def heal(session_id: str, discrepancies: list, progress_callback=None) -> dict:
    """Diagnose discrepancies, patch modern_payroll.py to match legacy behaviour."""

    if not discrepancies:
        if progress_callback:
            progress_callback("Self-Healing Agent: No discrepancies — system healthy.")
        return {"healed": 0, "fixes": []}

    if progress_callback:
        progress_callback(f"Self-Healing Agent: {len(discrepancies)} discrepancy pattern(s) detected. Diagnosing...")

    with open("services/modern_payroll.py", "r") as f:
        current_code = f.read()

    memories    = get_memories("shadow_monitor", session_id)
    mem_context = "\n".join(m["content"] for m in memories)

    disc_summary = json.dumps(discrepancies[:10], indent=2, default=str)

    prompt = f"""You are a self-healing agent for a legacy payroll migration project.

DETECTED DISCREPANCIES (legacy vs modern):
{disc_summary}

CURRENT MODERN SERVICE CODE:
{current_code}

SHADOW MONITOR NOTES:
{mem_context}

KNOWN LEGACY QUIRKS TO APPLY:
1. Weekend overtime → 1.75x (not 1.5x). weekend_hours field drives this.
2. State-specific tax rates:
   CA=9.3%, NY=8.82%, TX=0%, FL=0%, WA=0%, IL=4.95%,
   PA=3.07%, OH=4.0%, GA=5.5%, NC=5.25%, DEFAULT=5%
   These are ADDITIONAL to 22% federal tax.
3. Loyalty bonus → 2% of gross pay for employees with years_of_service > 10.
   Apply BEFORE tax calculation.

Generate a FULLY FIXED version of the modern payroll module that replicates all legacy behaviour exactly.

Return a JSON object (no markdown) with:
{{
  "root_causes": ["cause 1", ...],
  "fixes_applied": ["fix description 1", ...],
  "fixed_code": "<complete valid Python code as a string>"
}}"""

    message = client.messages.create(
        model=config.MODEL,
        max_tokens=8096,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text
    start, end = raw.find("{"), raw.rfind("}") + 1
    result = json.loads(raw[start:end])

    fixed_code = result.get("fixed_code", "")
    fixes      = result.get("fixes_applied", [])

    for fence in ("```python", "```"):
        if fence in fixed_code:
            fixed_code = fixed_code.split(fence)[1].split("```")[0].strip()
            break

    with open("services/modern_payroll.py", "w") as f:
        f.write(fixed_code)

    db  = get_db()
    col = db[config.COLLECTIONS["generated_code"]]
    prev = col.find_one({"session_id": session_id}, sort=[("version", -1)])
    new_ver = (prev["version"] + 1) if prev else 2

    col.insert_one({
        "session_id":   session_id,
        "version":      new_ver,
        "code":         fixed_code,
        "fixes":        fixes,
        "root_causes":  result.get("root_causes", []),
        "generated_at": datetime.utcnow(),
        "agent":        "self_healing_agent",
    })

    get_collection("shadow_runs").update_many(
        {"session_id": session_id, "healed": False, "match": False},
        {"$set": {"healed": True, "healed_at": datetime.utcnow(), "fixes": fixes}},
    )

    for fix in fixes:
        save_memory(
            agent="self_healing_agent",
            memory_type="fix_applied",
            content=f"Applied fix: {fix}",
            session_id=session_id,
        )
        if progress_callback:
            progress_callback(f"  Self-Heal: {fix}")

    get_collection("audit").insert_one({
        "session_id":  session_id,
        "agent":       "self_healing_agent",
        "action":      "heal",
        "fixes_count": len(fixes),
        "fixes":       fixes,
        "timestamp":   datetime.utcnow(),
    })

    if progress_callback:
        progress_callback(f"Self-Healing Agent: {len(fixes)} fix(es) applied and written to disk.")

    return {"healed": len(fixes), "fixes": fixes}
