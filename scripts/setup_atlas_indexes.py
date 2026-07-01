"""
Run this ONCE after creating your MongoDB Atlas cluster to set up
the Vector Search index and Time-Series collection.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from db.atlas_client import get_client, get_db
from pymongo import ASCENDING


def setup():
    db = get_db()

    # ── 1. Time-Series collection for confidence scores ──────────────────
    existing = db.list_collection_names()
    if config.COLLECTIONS["confidence"] not in existing:
        db.create_collection(
            config.COLLECTIONS["confidence"],
            timeseries={
                "timeField": "timestamp",
                "metaField": "metadata",
                "granularity": "seconds",
            },
        )
        print(f"Created time-series collection: {config.COLLECTIONS['confidence']}")
    else:
        print(f"Collection already exists: {config.COLLECTIONS['confidence']}")

    # ── 2. Regular indexes ───────────────────────────────────────────────
    db[config.COLLECTIONS["dna"]].create_index([("session_id", ASCENDING), ("rule_id", ASCENDING)])
    db[config.COLLECTIONS["shadow_runs"]].create_index([("session_id", ASCENDING), ("match", ASCENDING)])
    db[config.COLLECTIONS["memory"]].create_index([("session_id", ASCENDING), ("agent", ASCENDING)])
    db[config.COLLECTIONS["audit"]].create_index([("session_id", ASCENDING), ("agent", ASCENDING)])
    print("Regular indexes created.")

    # ── 3. Vector Search Index (Atlas UI or API) ─────────────────────────
    print("\n>>> MANUAL STEP REQUIRED <<<")
    print("Create a Vector Search index in Atlas UI:")
    print(f"  Collection : {config.DB_NAME}.{config.COLLECTIONS['dna']}")
    print("  Index name : rule_vector_index")
    print("  Field      : embedding")
    print("  Dimensions : 384  (all-MiniLM-L6-v2)")
    print("  Similarity : cosine")
    print("\nJSON definition:")
    print("""{
  "fields": [{
    "type": "vector",
    "path": "embedding",
    "numDimensions": 384,
    "similarity": "cosine"
  }]
}""")
    print("\nSetup complete!")


if __name__ == "__main__":
    setup()
