"""Where things live. Import these instead of building paths by hand, so the app
works no matter which folder it is started from."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI_DIR = ROOT / "UI"
ASSETS_DIR = ROOT / "assets"
CONFIG_DIR = ROOT / "config"


def ui_file(name: str) -> str:
    """Absolute path of a Designer file, e.g. ui_file("home_page.ui")."""
    return str(UI_DIR / name)


def asset(name: str) -> str:
    """Absolute path of a file in assets/, e.g. asset("app_icon.svg")."""
    return str(ASSETS_DIR / name)
