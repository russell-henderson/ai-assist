"""
system_interaction.py
Phase 1 — System Interaction Layer
Basic file listing, application launch, and system info retrieval.
"""

import os
import platform
import subprocess
from pathlib import Path

class SystemInteraction:
    def __init__(self):
        pass

    def list_files(self, path: str):
        """
        Lists files in a given directory.
        Returns a list of file names (not full paths).
        """
        try:
            p = Path(path)
            if not p.exists() or not p.is_dir():
                return []
            return [f.name for f in p.iterdir() if f.is_file()]
        except Exception:
            return []

    def launch_app(self, app_name: str):
        """
        Opens an application by name.
        """
        try:
            if os.name == "nt":
                subprocess.Popen(["start", app_name], shell=True)
            elif os.name == "posix":
                subprocess.Popen([app_name])
            return True
        except Exception:
            return False

    def move_file(self, filename: str, destination_path: str):
        """
        Moves a file to a destination directory.
        """
        try:
            src = Path(filename)
            dest_dir = Path(destination_path)
            if not src.exists() or not dest_dir.exists():
                return False
            dest = dest_dir / src.name
            src.replace(dest)
            return True
        except Exception:
            return False

    def system_info(self):
        """
        Returns a dict with basic system information.
        """
        return {
            "system": platform.system(),
            "node": platform.node(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor()
        }

# For test backward compatibility if they import directly
def list_files(path: str):
    return SystemInteraction().list_files(path)

def open_app(app_name: str):
    return SystemInteraction().launch_app(app_name)

def move_file(filename: str, destination_path: str):
    return SystemInteraction().move_file(filename, destination_path)

def get_system_info():
    return SystemInteraction().system_info()
