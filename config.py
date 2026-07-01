import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "")
DB_NAME = os.getenv("DB_NAME", "phoenixai")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = "claude-sonnet-4-6"

COLLECTIONS = {
    "dna":           "business_rules_dna",
    "shadow_runs":   "shadow_runs",
    "confidence":    "confidence_timeseries",
    "memory":        "agent_memory",
    "audit":         "agent_audit_log",
    "generated_code":"generated_code",
}

CONFIDENCE_THRESHOLD = 0.999
