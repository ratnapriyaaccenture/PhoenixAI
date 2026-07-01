from sentence_transformers import SentenceTransformer
from db.atlas_client import get_collection

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed(text: str) -> list:
    return get_model().encode(text).tolist()


def store_rule(rule: dict) -> str:
    col = get_collection("dna")
    rule["embedding"] = embed(f"{rule.get('rule_name', '')} {rule.get('description', '')}")
    result = col.insert_one(rule)
    return str(result.inserted_id)


def search_similar_rules(query: str, limit: int = 5) -> list:
    col = get_collection("dna")
    query_embedding = embed(query)
    pipeline = [
        {
            "$vectorSearch": {
                "index": "rule_vector_index",
                "path": "embedding",
                "queryVector": query_embedding,
                "numCandidates": 50,
                "limit": limit,
            }
        },
        {
            "$project": {
                "rule_name": 1,
                "description": 1,
                "code_snippet": 1,
                "module": 1,
                "category": 1,
                "quirk": 1,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]
    try:
        return list(col.aggregate(pipeline))
    except Exception:
        # Fallback if vector index not yet created — return all rules
        return list(col.find({}, {"embedding": 0, "_id": 0}).limit(limit))


def get_all_rules(session_id: str) -> list:
    return list(
        get_collection("dna").find(
            {"session_id": session_id}, {"embedding": 0}
        )
    )
