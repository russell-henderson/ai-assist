"""
nlp_parser.py — Phase 1 NLP parsing with Ollama Integration
Parses commands and logs every parse to assistant.log.
"""

import re
import json
import requests
from pathlib import Path
from datetime import datetime

LOG_FILE = Path(__file__).parent.parent / "assistant.log"

INTENT_PATTERNS = {
    "list_files": [r".*\blist files in (?P<path>.+)", r".*\bshow files in (?P<path>.+)"],
    "open_app": [r".*\bopen (?P<app>.+)"],
    "move_file": [r".*\bmove (?P<filename>.+) to (?P<path>.+)"],
    "system_info": [r".*\b(check|what('?s| is)) (my )?system info\b.*", r".*\bsystem information\b.*"],
    "web_search": [r".*\bsearch the web for (?P<query>.+)", r".*\blook up (?P<query>.+) on the web"],
    "summarize_webpage": [r".*\bsummarize (?P<url>https?://[^\s]+)"]
}

class NLPParser:
    def __init__(self, config):
        self.config = config

    def _log_parse(self, command: str, result: dict):
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] PARSE: \"{command}\" → {result}\n")

    def _match_intent_regex(self, cmd: str):
        c = cmd.lower().strip()
        for intent, patterns in INTENT_PATTERNS.items():
            for pat in patterns:
                m = re.search(pat, c)
                if m:
                    return intent, m.groupdict()
        return None, {}

    def parse_command(self, command: str) -> dict:
        try:
            if not isinstance(command, str) or not command.strip():
                return self._finalize_result(command, {"action": None})

            # Try Ollama first
            model = self.config.get("model", "mistral:7b")
            ollama_result = self._query_ollama(command, model)
            if ollama_result and ollama_result.get("steps"):
                return self._finalize_result(command, ollama_result)
                
            # Fallback to Regex
            low = command.lower()
            if " and then " in low or " then " in low:
                parts = re.split(r"\s+(?:and\s+then|then)\s+", command, flags=re.IGNORECASE)
                steps = []
                for part in parts:
                    intent, params = self._match_intent_regex(part)
                    steps.append({"action": intent, "params": params, "intent": intent, **params})
                return self._finalize_result(command, {"steps": steps})
            else:
                intent, params = self._match_intent_regex(command)
                return self._finalize_result(command, {"steps": [{"action": intent, "params": params, "intent": intent, **params}]})

        except Exception as e:
            self._log_parse(command, {"error": str(e)})
            return {"steps": [{"action": None}]}

    def _query_ollama(self, command: str, model: str):
        prompt = f"""
        You are a command parser. Convert the user command into a JSON object with a "steps" array.
        Each step must have an "action" (one of: list_files, open_app, move_file, system_info, web_search, summarize_webpage) and "params".
        If action is web_search, params should have "query". If summarize_webpage, params should have "url".
        User command: "{command}"
        
        Output only JSON. Example:
        {{"steps": [{{"action": "open_app", "params": {{"app": "notepad"}}}}]}}
        """
        try:
            response = requests.post(
                "http://127.0.0.1:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False, "format": "json"},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                result = json.loads(data.get("response", "{}"))
                # Map things properly for legacy support in tests
                if "steps" in result:
                    for step in result["steps"]:
                        step["intent"] = step.get("action")
                        for k, v in step.get("params", {}).items():
                            step[k] = v
                elif "action" in result:
                    # single step
                    step = result
                    step["intent"] = step.get("action")
                    for k, v in step.get("params", {}).items():
                        step[k] = v
                    result = {"steps": [step]}
                return result
        except Exception:
            pass
        return None

    def _finalize_result(self, command, result):
        self._log_parse(command, result)
        return result
