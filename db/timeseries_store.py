from db.atlas_client import get_db
from datetime import datetime
import config


def record_confidence(session_id: str, match_rate: float, total: int, discrepancies: int, healed: int):
    get_db()[config.COLLECTIONS["confidence"]].insert_one({
        "timestamp": datetime.utcnow(),
        "metadata": {"session_id": session_id},
        "match_rate": match_rate,
        "total_transactions": total,
        "discrepancies": discrepancies,
        "healed_count": healed,
    })


def get_confidence_history(session_id: str) -> list:
    return list(
        get_db()[config.COLLECTIONS["confidence"]]
        .find(
            {"metadata.session_id": session_id},
            {"_id": 0, "timestamp": 1, "match_rate": 1, "discrepancies": 1, "total_transactions": 1},
        )
        .sort("timestamp", 1)
    )
