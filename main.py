import json
import logging
import sys
import requests
from core.nlp_parser import NLPParser
from core.system_interaction import SystemInteraction
from core.permissions import Permissions
from core.web_interaction import WebInteraction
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
        print("⚠️ Ollama server is not running. Starting in fallback (regex) mode.")
        return False
    except requests.exceptions.Timeout:
        print("⚠️ Ollama server timed out. Starting in fallback mode.")
        return False
    return False

def check_model_installed(model_name):
    try:
        response = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
        if response.status_code == 200:
            tags = response.json().get("models", [])
            for tag in tags:
                if tag.get("name") == model_name:
                    return True
            print(f"⚠️ Model '{model_name}' is not installed. Fallback mode enabled.")
    except Exception as e:
        pass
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
is_ollama_running = check_ollama_server()
if is_ollama_running:
    check_model_installed(config.get("model", "mistral:7b"))

# ----------------------
# Initialize modules
# ----------------------
parser = NLPParser(config)
system = SystemInteraction()
permissions = Permissions(config)
web = WebInteraction(config)

# ----------------------
# Main loop / Dispatcher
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

        elif action == "open_app":
            app = params.get("app", "")
            if permissions.check_app(app):
                results.append(system.launch_app(app))
            else:
                results.append({"error": "Access denied"})

        elif action == "system_info":
            results.append(system.system_info())
            
        elif action == "web_search":
            query = params.get("query", "")
            if query:
                results.append(web.search_web(query))
            else:
                results.append({"error": "No search query provided."})
                
        elif action == "summarize_webpage":
            url = params.get("url", "")
            if url:
                results.append(web.summarize_webpage(url))
            else:
                results.append({"error": "No URL provided."})

        elif action == "clarify":
            results.append({"message": "Please clarify your request."})
            
        elif action is None:
            results.append({"error": "I didn't understand that command. Please try again."})

        else:
            results.append({"error": f"Unknown command: {action}"})
    
    return results

if __name__ == "__main__":
    print("✅ Pre-flight checks passed. Starting GUI...")
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    ui = CommandPalette(config)
    
    def on_command_submitted(user_input):
        try:
            parsed = parser.parse_command(user_input)
            steps = parsed.get("steps", [])
            if not steps and "action" in parsed:
                steps = [parsed]
            
            if not steps:
                ui.display_output({"error": "Failed to parse command."})
                return
                
            result = dispatcher(steps)
            ui.display_output(result)
        except Exception as e:
            ui.display_output({"error": str(e)})
            
    ui.command_submitted.connect(on_command_submitted)
    ui.show()
    sys.exit(app.exec())
