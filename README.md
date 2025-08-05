# AI‑Assist Desktop Assistant (Phase 1)

A non‑verbal, text‑based desktop AI assistant built on Ollama-based local LLM (`mistral:7b`), focused on secure core functionality with modular architecture.

---

## 🚀 Project Overview

**AI‑Assist** is a fully local, privacy‑first desktop AI assistant that lets users interact with their system using natural language commands via text input. It supports file system navigation, application launching, and path-based permission controls—all with structured logging.

---

## 🧩 Phase 1 Features

- **NLP Command Parsing**  
  Parses natural text into structured `intent` and parameters (e.g. `"list_files"`, `"move_file"`, `"system_info"`). Supports multi‑step commands.

- **ACL-based Path Permissions**  
  Uses an ACL defined in `config.json` to enforce allow/deny controls at the path level, with robust normalization and logging.

- **Structured Logging**  
  All parsing actions and permission checks are recorded to `assistant.log` with timestamps for traceability.

- **System Interaction Layer**  
  Includes basic file and application actions (e.g. `list_files`, `open_app`, `move_file`, `get_system_info`).

---

## 🧪 Running Automated Tests

This project uses `pytest` for automated testing of Phase 1 functionality:

```bash
pytest -v
Tests verify:

Intent recognition

Multi‑command parsing

ACL enforcement

Graceful handling of malformed NLP output

End-to-end command flow through parser → ACL → execution

🛠️ Installation & Setup
Clone repository

Create Python virtual environment and install dependencies (if any)

Ensure config.json exists and includes allow_paths and deny_paths

Start the Ollama model server with mistral:7b

Run:

bash
Copy
Edit
python main.py
Issue commands via CLI interface.

🧠 Example Commands
Command	Description
list files in C:/Users/Public	Lists files in that folder
open notepad	Launches Notepad on Windows
move notes.txt to Documents	Moves the file to Documents
check system info	Shows basic system info
open Notepad and then list files ...	Multi-step command parsing

📁 Project Structure
lua
Copy
Edit
ai‑assist/
├── core/
│   ├─ nlp_parser.py
│   ├─ permissions.py
│   └─ system_interaction.py
├── cmd_palette.py
├── main.py
├── config.json
├── assistant.log
└── tests/
    └─ test_parser.py
📝 Contribution & Next Phase
We’ve successfully completed Phase 1 tests and logging. Upcoming Phase 2 will bring:

Vision commands (analyze_image, summarize_screenshot)

Structured logging enhancements with severity levels

Config validation and richer UI widgets

Contributions welcome! Please open an issue or pull request.

🧱 Licensing
MIT License — see LICENSE file for details.