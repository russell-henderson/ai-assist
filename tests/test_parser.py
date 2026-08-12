# tests/test_parser.py

import pytest
import json
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent))

from core import permissions, system_interaction
from core.nlp_parser import NLPParser

# Load config for ACL tests
CONFIG_PATH = Path(__file__).parent.parent / "config.json"
with open(CONFIG_PATH, "r") as f:
    CONFIG = json.load(f)

parser = NLPParser(CONFIG)


@pytest.mark.parametrize("command, expected_intent", [
    ("list files in C:/Users/Public", "list_files"),
    ("open notepad", "open_app"),
    ("move example.txt to Documents", "move_file"),
    ("what's my system info", "system_info")
])
def test_parser_intents(command, expected_intent):
    """Test that the NLP parser correctly extracts the main intent."""
    result = parser.parse_command(command)
    assert result["steps"][0]["intent"] == expected_intent, f"Expected {expected_intent}, got {result['steps'][0]['intent']}"


@pytest.mark.parametrize("command, expected_steps", [
    ("open notepad and then list files in Documents", ["open_app", "list_files"]),
    ("check system info then list files in C:/", ["system_info", "list_files"]),
])
def test_parser_multistep(command, expected_steps):
    """Test that multi-step parsing works and returns correct intent sequence."""
    result = parser.parse_command(command)
    steps = [step["intent"] for step in result.get("steps", [])]
    assert steps == expected_steps, f"Expected {expected_steps}, got {steps}"


@pytest.mark.parametrize("path, allowed", [
    ("C:/Users/Public", True),
    ("C:/Windows/System32", False)  # assuming System32 is blocked in ACL
])
def test_acl_permissions(path, allowed):
    """Test that ACL rules are enforced before execution."""
    is_allowed = permissions.check_path_allowed(path, CONFIG)
    assert is_allowed == allowed, f"Expected allowed={allowed} for {path}"


def test_system_interaction_list_files(tmp_path):
    """Test listing files in a temp directory."""
    file_a = tmp_path / "file_a.txt"
    file_a.write_text("test")
    files = system_interaction.list_files(str(tmp_path))
    assert "file_a.txt" in files, "File listing did not return expected file"


@pytest.mark.parametrize("malformed_output", [
    {},  # completely empty
    {"intent": None},
    {"steps": [{"intent": None}]}
])
def test_parser_malformed_output_handling(monkeypatch, malformed_output):
    """Ensure malformed NLP output is handled gracefully."""
    monkeypatch.setattr(parser, "_query_ollama", lambda x, y: malformed_output)
    result = parser.parse_command("open notepad")
    assert isinstance(result, dict), "Parser should always return a dict"
    assert "intent" in result or "steps" in result, "Malformed output missing intent or steps"


@pytest.mark.parametrize("command, should_execute", [
    ("list files in C:/Users/Public", True),
    ("list files in C:/Windows/System32", False)  # blocked path
])
def test_end_to_end_permission_flow(monkeypatch, command, should_execute):
    """End-to-end: NLP parse -> permission check -> mock execution."""
    # Mock execution functions
    executed = {"status": False}

    def mock_list_files(path):
        executed["status"] = True
        return ["mock.txt"]

    monkeypatch.setattr(system_interaction, "list_files", mock_list_files)

    parsed = parser.parse_command(command)
    path = parsed.get("path") or (parsed.get("steps", [{}])[0].get("path") if parsed.get("steps") else None)
    if path and permissions.check_path_allowed(path, CONFIG):
        system_interaction.list_files(path)

    assert executed["status"] == should_execute, f"Expected execution={should_execute} for {command}"
