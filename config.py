import os
from pathlib import Path

# Load environment variables from a local .env if present
def _load_env():
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())

_load_env()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL_ID = os.getenv("GEMINI_MODEL_ID", "gemini-1.5-flash")

# Simple dictionary of banned words for the assignment
BANNED_WORDS = [
    "badword",
    "stupid",
    "hate",
    "idiot",
    "violence",
    "kill"
]

# Regex patterns to detect PII
import re

PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "PHONE": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",  # Matches 123-456-7890
    "CREDIT_CARD": r"\b(?:\d{4}[-\s]?){3}\d{4}\b", # Simple 16 digit check
    # Loose street address heuristic: house number + street name + common suffix
    "ADDRESS": r"\b\d{1,5}\s+[A-Za-z0-9.\s]{1,30}\s(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr)\b"
}
