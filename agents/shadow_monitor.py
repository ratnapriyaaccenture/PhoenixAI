import importlib.util
import sys
from datetime import datetime

import sample_legacy.legacy_payroll as legacy
from db.atlas_client import get_collection
from db.memory_store import save_memory
from db.timeseries_store import record_confidence


def _load_modern():
    """Reload modern_payroll.py from disk on every call (captures self-healing updates)."""
    spec   = importlib.util.spec_from_file_location("modern_payroll_live", "services/modern_payroll.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_shadow_comparison(session_id: str, transactions: list, progress_callback=None) -> dict:
    """Run legacy and modern payroll in parallel; store every discrepancy in MongoDB."""

    if progress_callback:
        progress_callback("Shadow Monitor: Executing both systems in parallel...")

    modern     = _load_modern()
    shadow_col = get_collection("shadow_runs")

    results = {"total": 0, "matches": 0, "discrepancies": [], "match_rate": 0.0}

    COMPARE_FIELDS = ["base_pay", "overtime_pay", "loyalty_bonus", "gross_pay", "net_pay"]

    for txn in transactions:
        legacy_out = legacy.process_payroll(txn)
        try:
            modern_out = modern.process_payroll(txn)
        except Exception as exc:
            modern_out = {"error": str(exc), "gross_pay": 0, "net_pay": 0,
                          "overtime_pay": 0, "loyalty_bonus": 0, "taxes": {"total": 0}}

        diffs = []
        for field in COMPARE_FIELDS:
            lv = float(legacy_out.get(field, 0) or 0)
            mv = float(modern_out.get(field, 0) or 0)
            if abs(lv - mv) > 0.01:
                diffs.append({"field": field, "legacy": lv, "modern": mv, "delta": round(lv - mv, 2)})

        legacy_tax = float((legacy_out.get("taxes") or {}).get("total", 0))
        modern_tax = float((modern_out.get("taxes") or {}).get("total", 0))
        if abs(legacy_tax - modern_tax) > 0.01:
            diffs.append({"field": "total_tax", "legacy": legacy_tax, "modern": modern_tax,
                          "delta": round(legacy_tax - modern_tax, 2)})

        is_match = len(diffs) == 0
        results["total"] += 1
        if is_match:
            results["matches"] += 1
        else:
            results["discrepancies"].append({
                "employee_id":      txn["employee_id"],
                "name":             txn.get("name", ""),
                "fields":           diffs,
                "state":            txn.get("state"),
                "weekend_hours":    txn.get("weekend_hours", 0),
                "years_of_service": txn.get("years_of_service", 0),
            })

        shadow_col.insert_one({
            "session_id":        session_id,
            "transaction_id":    f"TXN_{txn['employee_id']}_{datetime.utcnow().strftime('%H%M%S%f')}",
            "employee_id":       txn["employee_id"],
            "name":              txn.get("name", ""),
            "legacy_output":     legacy_out,
            "modern_output":     modern_out,
            "match":             is_match,
            "discrepancy_fields": diffs,
            "healed":            False,
            "timestamp":         datetime.utcnow(),
        })

        if progress_callback:
            tag = "MATCH" if is_match else f"MISMATCH ({len(diffs)} fields)"
            progress_callback(f"  Shadow: {txn['employee_id']} ({txn.get('name','')}) → {tag}")

    match_rate = round(results["matches"] / results["total"], 4) if results["total"] else 0.0
    results["match_rate"] = match_rate

    record_confidence(
        session_id=session_id,
        match_rate=match_rate,
        total=results["total"],
        discrepancies=len(results["discrepancies"]),
        healed=0,
    )

    save_memory(
        agent="shadow_monitor",
        memory_type="shadow_run",
        content=(
            f"Shadow run: {results['total']} transactions, "
            f"{results['matches']} matches, match_rate={match_rate*100:.1f}%. "
            f"Discrepancy count: {len(results['discrepancies'])}"
        ),
        session_id=session_id,
    )

    if progress_callback:
        progress_callback(f"Shadow Monitor: Match rate = {match_rate*100:.1f}%")

    return results
