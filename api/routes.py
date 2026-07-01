import json
import threading
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

from agents.orchestrator import run_pipeline
from db.atlas_client import get_collection, ping
from db.timeseries_store import get_confidence_history
from db.vector_store import get_all_rules, search_similar_rules

router = APIRouter()

_pipeline_log: list   = []
_pipeline_result: dict = {}
_pipeline_running      = False


class RunRequest(BaseModel):
    custom_transactions: Optional[list] = None


def _load_default_transactions() -> list:
    path = Path("sample_legacy/sample_transactions.json")
    with open(path) as f:
        return json.load(f)


def _run_bg(transactions: list):
    global _pipeline_log, _pipeline_result, _pipeline_running
    _pipeline_log    = []
    _pipeline_result = {}
    _pipeline_running = True

    def cb(msg: str):
        _pipeline_log.append(msg)

    try:
        _pipeline_result = run_pipeline(transactions, progress_callback=cb)
    except Exception as exc:
        _pipeline_log.append(f"ERROR: {exc}")
    finally:
        _pipeline_running = False


@router.get("/health")
def health():
    return {"status": "ok", "mongodb": ping()}


@router.post("/pipeline/run")
def start_pipeline(req: RunRequest, background_tasks: BackgroundTasks):
    global _pipeline_running
    if _pipeline_running:
        return {"status": "already_running"}
    txns = req.custom_transactions or _load_default_transactions()
    t = threading.Thread(target=_run_bg, args=(txns,), daemon=True)
    t.start()
    return {"status": "started", "transactions": len(txns)}


@router.get("/pipeline/log")
def get_log():
    return {"log": _pipeline_log, "running": _pipeline_running, "result": _pipeline_result}


@router.get("/dna/rules/{session_id}")
def get_rules(session_id: str):
    rules = get_all_rules(session_id)
    for r in rules:
        r.pop("_id", None)
        r.pop("embedding", None)
    return {"rules": rules}


@router.get("/dna/search")
def search_rules(q: str, limit: int = 5):
    results = search_similar_rules(q, limit)
    for r in results:
        r.pop("_id", None)
    return {"results": results}


@router.get("/shadow/{session_id}")
def get_shadow_runs(session_id: str, limit: int = 50):
    col  = get_collection("shadow_runs")
    docs = list(col.find({"session_id": session_id}, {"_id": 0}).limit(limit))
    return {"runs": docs}


@router.get("/confidence/{session_id}")
def get_confidence(session_id: str):
    return {"history": get_confidence_history(session_id)}


@router.get("/modern-code/{session_id}")
def get_modern_code(session_id: str):
    from db.atlas_client import get_db
    import config
    db  = get_db()
    col = db[config.COLLECTIONS["generated_code"]]
    doc = col.find_one({"session_id": session_id}, {"_id": 0}, sort=[("version", -1)])
    return doc or {}
