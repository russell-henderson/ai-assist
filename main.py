import json
import logging
import sys
import requests
from core.nlp_parser import NLPParser
from core.system_interaction import SystemInteraction
from core.permissions import Permissions
from ui.command_palette import CommandPalette

# ----------------------
# Pre-flight check functions
# ----------------------
def check_ollama_server():
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
        if response.status_code == 200:
            return True
    except requests.exceptions.ConnectionError:
        print("❌ Ollama server is not running. Start it with:\n   ollama serve")
    except requests.exceptions.Timeout:
        print("❌ Ollama server timed out. Check if it's running.")
    return False

def check_model_installed(model_name):
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
        if response.status_code == 200:
            tags = response.json().get("models", [])
            for tag in tags:
                if tag.get("name") == model_name:
                    return True
            print(f"❌ Model '{model_name}' is not installed. Pull it with:\n   ollama pull {model_name}")
    except Exception as e:
        print(f"❌ Error checking model availability: {e}")
    return False

# ----------------------
# Logging setup
# ----------------------
logging.basicConfig(filename="assistant.log", level=logging.INFO, format="%(asctime)s - %(message)s")

# ----------------------
# Load config
# ----------------------
try:
    with open("config.json", "r") as f:
        config = json.load(f)
except FileNotFoundError:
    print("❌ config.json not found in the current directory.")
    sys.exit(1)

# ----------------------
# Pre-flight checks
# ----------------------
if not check_ollama_server():
    sys.exit(1)

if not check_model_installed(config["model"]):
    sys.exit(1)

# ----------------------
# Initialize modules
# ----------------------
parser = NLPParser(config)
system = SystemInteraction()
permissions = Permissions(config)
ui = CommandPalette()

# ----------------------
# Main loop
# ----------------------
def dispatcher(steps):
    results = []
    for intent in steps:
        action = intent.get("action")
        params = intent.get("params", {})

        if action == "list_files":
            path = params.get("path", "")
            if permissions.check_path(path):
                results.append(system.list_files(path))
            else:
                results.append({"error": "Access denied"})

        elif action == "launch_app":
            app = params.get("app", "")
            if permissions.check_app(app):
                results.append(system.launch_app(app))
            else:
                results.append({"error": "Access denied"})

        elif action == "system_info":
            results.append(system.system_info())

        elif action == "clarify":
            results.append({"message": "Please clarify your request."})

        else:
            results.append({"error": f"Unknown command: {action}"})
    
    return results

if __name__ == "__main__":
    print("✅ Pre-flight checks passed. Assistant is ready.")
    try:
        while True:
            user_input = ui.get_input()
            if user_input.lower() in ["exit", "quit"]:
                print("👋 Exiting assistant...")
                break
            steps = parser.parse_command(user_input)
            result = dispatcher(steps)
            ui.display_output(result)
    except KeyboardInterrupt:
        print("\n👋 Exiting assistant (Ctrl+C pressed)...")
