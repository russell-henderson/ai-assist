import ollama
import json
import logging
from core.prompt_templates import COMMAND_PARSE_PROMPT

class NLPParser:
    def __init__(self, config):
        self.model = config["model"]
        self.confidence_threshold = config["confidence_threshold"]

    def parse_command(self, command_text: str):
        prompt = COMMAND_PARSE_PROMPT + f"{command_text}\n"
        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )

        try:
            parsed = json.loads(response["message"]["content"])
            logging.info(f"Parsed intent: {parsed}")

            steps = parsed.get("steps", [])
            if not steps:
                return [{"action": "error", "params": {}, "confidence": 0}]

            # Filter steps below confidence threshold
            valid_steps = [
                step for step in steps
                if step.get("confidence", 0) >= self.confidence_threshold
            ]

            if not valid_steps:
                return [{"action": "clarify", "params": {}, "confidence": 0}]

            return valid_steps

        except json.JSONDecodeError:
            logging.error("Model returned invalid JSON.")
            return [{"action": "error", "params": {}, "confidence": 0}]
