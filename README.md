# AI‑Assist Desktop Assistant (Phase 2 MVP)

A privacy-first, local AI desktop assistant powered by Ollama. It features a modern PyQt6 graphical interface, natural language intent parsing, path-based permission controls, and newly added web capabilities.

---

## 🚀 Project Overview

**AI‑Assist** lets users interact with their system using natural language commands. Everything runs locally by default (via Ollama) ensuring privacy and speed. It supports:
- File system navigation and application launching
- Path-based Access Control Lists (ACL)
- **New!** Intelligent Web Search (via DuckDuckGo)
- **New!** Webpage Summarization

---

## 🧩 Features

- **Modern PyQt6 GUI**
  A sleek, dark-themed command palette with real-time output logging and dynamic model selection.

- **Intelligent Web Search & Summarization**
  Issue commands like "search the web for X" or "summarize https://..." to get live information. Large webpages are intelligently truncated to keep smaller local models fast and responsive.

- **NLP Command Parsing**  
  Parses natural text into structured JSON intents. Includes a regex-based fallback if Ollama is unavailable so the app never crashes.

- **ACL-based Path Permissions**  
  Uses an ACL defined in `config.json` to enforce allow/deny controls at the path level, with robust normalization and logging.

---

## 🛠️ Installation & Setup

1. **Clone repository**
2. **Create Python virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configuration**
   Copy `config.example.json` to `config.json` and configure your paths and model. `config.json` is ignored by Git to protect sensitive system paths.
5. **Start Ollama**
   Ensure your Ollama server is running locally (e.g. `ollama serve`).
6. **Run the App**
   ```bash
   python main.py
   ```

---

## 🧠 Example Commands

| Command | Description |
|---|---|
| `list files in C:/Users/Public` | Lists files in that folder |
| `open notepad` | Launches Notepad on Windows |
| `what's my system info` | Shows basic system info |
| `search the web for latest space news` | Retrieves top web search results |
| `summarize https://example.com` | Extracts and summarizes the webpage |

---

## 🧪 Automated Tests

This project uses `pytest` for automated testing.
```bash
pytest -v
```

Tests verify:
- Intent recognition and multi‑command parsing
- ACL enforcement
- Graceful handling of malformed NLP output
- End-to-end command flows

---

## 🧱 Licensing

MIT License — see LICENSE file for details.