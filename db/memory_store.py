from db.atlas_client import get_collection
from datetime import datetime


def save_memory(agent: str, memory_type: str, content: str, session_id: str):
    get_collection("memory").insert_one({
        "session_id": session_id,
        "agent": agent,
        "memory_type": memory_type,
        "content": content,
        "timestamp": datetime.utcnow(),
    })


def get_memories(agent: str, session_id: str) -> list:
    return list(
        get_collection("memory")
        .find({"session_id": session_id, "agent": agent}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(10)
    )


def get_all_memories(session_id: str) -> list:
    return list(
        get_collection("memory")
        .find({"session_id": session_id}, {"_id": 0})
        .sort("timestamp", 1)
    )
