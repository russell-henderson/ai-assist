"""
permissions.py — Phase 1 ACL checking & structured logging
Ensures correct path normalization even with Windows drive/case variations.
"""

import os
from pathlib import Path
from datetime import datetime

LOG_FILE = Path(__file__).parent.parent / "assistant.log"

def _log_acl(path: str, allowed: bool):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] ACL: path=\"{path}\" allowed={allowed}\n")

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
    acl = config.get("acl", {})
    allows = acl.get("allow_paths", [])
    denies = acl.get("deny_paths", [])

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
