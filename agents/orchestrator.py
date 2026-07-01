import uuid

import config
from agents.cutover_advisor import advise
from agents.dna_extractor import extract_dna
from agents.replication_agent import generate_modern_service
from agents.self_healing import heal
from agents.shadow_monitor import run_shadow_comparison


def run_pipeline(transactions: list, progress_callback=None) -> dict:
    """
    End-to-end PhoenixAI pipeline:
      1. DNA Extraction
      2. Replication (modern service generation)
      3. Shadow Run Round 1
      4. Self-Healing  (if match_rate < threshold)
      5. Shadow Run Round 2
      6. Cutover Advisory
    """
    session_id = str(uuid.uuid4())[:8].upper()
    results    = {"session_id": session_id, "phases": {}}

    def cb(msg):
        if progress_callback:
            progress_callback(msg)

    cb(f"Orchestrator: PhoenixAI pipeline started | Session {session_id}")

    # ── Phase 1: DNA Extraction ──────────────────────────────────────────
    cb("═" * 55)
    cb("PHASE 1 — DNA EXTRACTION")
    cb("═" * 55)
    rules = extract_dna(session_id, cb)
    results["phases"]["dna_extraction"] = {
        "status": "complete",
        "rules_extracted": len(rules),
        "rules": rules,
    }

    # ── Phase 2: Replication ─────────────────────────────────────────────
    cb("═" * 55)
    cb("PHASE 2 — REPLICATION (generating modern service)")
    cb("═" * 55)
    code = generate_modern_service(session_id, rules, cb)
    results["phases"]["replication"] = {"status": "complete", "code_length": len(code)}

    # ── Phase 3: Shadow Run 1 ────────────────────────────────────────────
    cb("═" * 55)
    cb("PHASE 3 — SHADOW RUN  (round 1)")
    cb("═" * 55)
    shadow1 = run_shadow_comparison(session_id, transactions, cb)
    results["phases"]["shadow_round_1"] = shadow1

    final_match_rate = shadow1["match_rate"]

    # ── Phase 4 + 5: Self-Healing if needed ──────────────────────────────
    if shadow1["match_rate"] < config.CONFIDENCE_THRESHOLD:
        cb("═" * 55)
        cb("PHASE 4 — SELF-HEALING")
        cb("═" * 55)
        heal_result = heal(session_id, shadow1["discrepancies"], cb)
        results["phases"]["self_healing"] = heal_result

        cb("═" * 55)
        cb("PHASE 5 — SHADOW RUN  (round 2 — post-healing)")
        cb("═" * 55)
        shadow2 = run_shadow_comparison(session_id, transactions, cb)
        results["phases"]["shadow_round_2"] = shadow2
        final_match_rate = shadow2["match_rate"]
    else:
        cb("Match rate already above threshold — self-healing skipped.")

    # ── Phase 6: Cutover Advisory ────────────────────────────────────────
    cb("═" * 55)
    cb("PHASE 6 — CUTOVER ADVISORY")
    cb("═" * 55)
    total_validated = (
        results["phases"]["shadow_round_1"]["total"]
        + results["phases"].get("shadow_round_2", {}).get("total", 0)
    )
    advice = advise(session_id, final_match_rate, total_validated)
    results["phases"]["cutover_advisory"] = advice
    results["final_match_rate"]           = final_match_rate
    results["recommendation"]             = advice.get("recommendation")

    cb(f"Pipeline complete | Match rate: {final_match_rate*100:.1f}% | {advice.get('recommendation')}")

    return results
