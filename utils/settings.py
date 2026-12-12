"""Tiny JSON settings store.

* config/app_config.json  - read-only defaults that ship with the app (checked into git)
* <user profile>/WildThumper/settings.json - the user's own changes, written by Save

`Settings.get("greeting")` returns the user's value if present, otherwise the default.
Keep this class free of any Qt imports so it is easy to unit-test."""
from __future__ import annotations
import json
import os
from pathlib import Path

from utils.paths import CONFIG_DIR


def _user_file() -> Path:
    base = os.environ.get("APPDATA") or os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "WildThumper" / "settings.json"


class Settings:
    def __init__(self, user_file: Path | None = None):
        self.app = self._read(CONFIG_DIR / "app_config.json")
        self.user_file = Path(user_file) if user_file else _user_file()
        self.user = self._read(self.user_file)

    @staticmethod
    def _read(path: Path) -> dict:
        try:
            value = json.loads(Path(path).read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError):
            return {}

    def get(self, key, default=None):
        if key in self.user:
            return self.user[key]
        return self.app.get("defaults", {}).get(key, default)

    def set(self, key, value):
        self.user[key] = value

    def save(self):
        self.user_file.parent.mkdir(parents=True, exist_ok=True)
        temp = self.user_file.with_suffix(".tmp")
        temp.write_text(json.dumps(self.user, indent=2), encoding="utf-8")
        temp.replace(self.user_file)
