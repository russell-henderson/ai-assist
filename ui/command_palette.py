import sys
import requests
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QLineEdit, QPushButton, QTextEdit, 
    QComboBox, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal

class CommandPalette(QMainWindow):
    command_submitted = pyqtSignal(str)

    def __init__(self, config=None):
        super().__init__()
        self.config = config or {}
        self.setWindowTitle("AI-Assist Command Palette")
        self.resize(600, 400)
        self.setup_ui()
        self.apply_dark_theme()
        self.fetch_models()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Top bar for model selection
        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Model:"))
        self.model_dropdown = QComboBox()
        self.model_dropdown.currentTextChanged.connect(self.on_model_changed)
        top_layout.addWidget(self.model_dropdown, 1)
        layout.addLayout(top_layout)

        # Output log
        self.output_log = QTextEdit()
        self.output_log.setReadOnly(True)
        self.output_log.setPlaceholderText("Results will appear here...")
        layout.addWidget(self.output_log, 1)

        # Input area
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Enter a command (e.g., 'open notepad')")
        self.input_field.returnPressed.connect(self.submit_command)
        input_layout.addWidget(self.input_field, 1)

        self.submit_btn = QPushButton("Submit")
        self.submit_btn.clicked.connect(self.submit_command)
        input_layout.addWidget(self.submit_btn)
        layout.addLayout(input_layout)

    def apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e1e2e;
                color: #cdd6f4;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 14px;
            }
            QTextEdit {
                background-color: #181825;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 10px;
            }
            QLineEdit {
                background-color: #181825;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 10px;
            }
            QPushButton {
                background-color: #89b4fa;
                color: #11111b;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #b4befe;
            }
            QComboBox {
                background-color: #181825;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 5px;
            }
        """)

    def fetch_models(self):
        try:
            response = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    self.model_dropdown.addItem(model.get("name"))
                
                # Select the model from config if it exists
                current_model = self.config.get("model")
                index = self.model_dropdown.findText(current_model)
                if index >= 0:
                    self.model_dropdown.setCurrentIndex(index)
        except Exception as e:
            self.model_dropdown.addItem("Error fetching models")

    def on_model_changed(self, text):
        if text and self.config:
            self.config["model"] = text
            self.display_output(f"Model set to: {text}")

    def submit_command(self):
        text = self.input_field.text().strip()
        if text:
            self.display_output(f"> {text}")
            self.input_field.clear()
            self.command_submitted.emit(text)

    def display_output(self, result):
        if isinstance(result, list):
            for r in result:
                self.output_log.append(str(r))
        else:
            self.output_log.append(str(result))
        self.output_log.append("-" * 40)
        
        # Scroll to bottom
        scrollbar = self.output_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def get_input(self):
        # This was for the CLI loop, we don't need it in GUI
        pass
