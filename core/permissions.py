"""
permissions.py — Phase 1 ACL checking & structured logging
Ensures correct path normalization even with Windows drive/case variations.
"""

import os
from pathlib import Path
from datetime import datetime

LOG_FILE = Path(__file__).parent.parent / "assistant.log"

def _log_acl(path: str, allowed: bool, action_type="path"):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] ACL: {action_type}=\"{path}\" allowed={allowed}\n")

def _normalize(path: str) -> str:
    try:
        p = Path(path).resolve(strict=False)
    except Exception:
        p = Path(path).absolute()
    return os.path.normcase(os.path.normpath(str(p)))

def check_path_allowed(path: str, config: dict) -> bool:
    if not isinstance(path, str) or not path:
        _log_acl(path, False)
        return False

    target = _normalize(path)
    # Check both root and acl dict for compatibility
    acl = config.get("acl", config)
    allows = acl.get("allow_paths", acl.get("allowed_paths", []))
    denies = acl.get("deny_paths", acl.get("denied_paths", []))

    for d in denies:
        if os.path.commonpath([target, _normalize(d)]) == _normalize(d):
            _log_acl(path, False)
            return False

    for a in allows:
        if os.path.commonpath([target, _normalize(a)]) == _normalize(a):
            _log_acl(path, True)
            return True

    _log_acl(path, False)
    return False

class Permissions:
    def __init__(self, config):
        self.config = config

    def check_path(self, path: str) -> bool:
        return check_path_allowed(path, self.config)
        
    def check_app(self, app: str) -> bool:
        if not app:
            return False
        acl = self.config.get("acl", self.config)
        allowed_apps = acl.get("allowed_apps", [])
        
        # Simple filename matching for demo
        app_name = os.path.basename(app).lower()
        for allowed in allowed_apps:
            if allowed.lower() == app_name or allowed.lower().replace('.exe', '') == app_name.replace('.exe', ''):
                _log_acl(app, True, "app")
                return True
                
        _log_acl(app, False, "app")
        return False
