from pymongo import MongoClient
from pymongo.server_api import ServerApi
import config

_client = None

def get_client():
    global _client
    if _client is None:
        _client = MongoClient(config.MONGODB_URI, server_api=ServerApi("1"))
    return _client

def get_db():
    return get_client()[config.DB_NAME]

def get_collection(name: str):
    return get_db()[config.COLLECTIONS[name]]

def ping():
    try:
        get_client().admin.command("ping")
        return True
    except Exception:
        return False
