"""
nlp_parser.py — Phase 1 NLP parsing with guaranteed normalization
Parses commands and logs every parse to assistant.log, ensuring valid output even if monkeypatched.
"""

import re
from pathlib import Path
from datetime import datetime

LOG_FILE = Path(__file__).parent.parent / "assistant.log"

INTENT_PATTERNS = {
    "list_files": [r".*\blist files in (?P<path>.+)", r".*\bshow files in (?P<path>.+)"],
    "open_app": [r".*\bopen (?P<app>.+)"],
    "move_file": [r".*\bmove (?P<filename>.+) to (?P<path>.+)"],
    "system_info": [r".*\b(check|what('?s| is)) (my )?system info\b.*", r".*\bsystem information\b.*"]
}

def _log_parse(command: str, result: dict):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] PARSE: \"{command}\" → {result}\n")

def _match_intent(cmd: str):
    c = cmd.lower().strip()
    for intent, patterns in INTENT_PATTERNS.items():
        for pat in patterns:
            m = re.search(pat, c)
            if m:
                return intent, m.groupdict()
    return None, {}

def _normalize(result: dict):
    if not isinstance(result, dict):
        return {"intent": None}
    if "intent" in result or "steps" in result:
        return result
    return {"intent": None}

def parse_command(command: str) -> dict:
    try:
        if not isinstance(command, str) or not command.strip():
            result = {"intent": None}
            _log_parse(command, result)
            return result

        low = command.lower()
        if " and then " in low or " then " in low:
            parts = re.split(r"\s+(?:and\s+then|then)\s+", command, flags=re.IGNORECASE)
            steps = []
            for part in parts:
                intent, params = _match_intent(part)
                steps.append({"intent": intent, **params})
            result = {"steps": steps}
        else:
            intent, params = _match_intent(command)
            result = {"intent": intent, **params}

        result = _normalize(result)
        _log_parse(command, result)
        return result
    except Exception:
        result = {"intent": None}
        _log_parse(command, result)
        return result
