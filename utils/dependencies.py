"""Startup dependency check; deliberately uses only the standard library."""
import importlib
import os
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Distribution names do not always match import names. Probe the modules
# actually needed by the application, including Qt native bindings.
PROBES = {
    'pyqt6': ('PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets', 'PyQt6.uic'),
    'pygame': ('pygame', 'pygame.joystick'),
    'pyserial': ('serial', 'serial.tools.list_ports'),
}


def check_requirements(path=ROOT / 'requirements.txt', importer=None):
    """Return (package, reason) for failed imports in the unpinned manifest."""
    importer = importer or importlib.import_module
    failures = []
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        package = line.split('#', 1)[0].strip()
        if not package:
            continue
        # The project's requirements.txt contains bare distribution names.
        # Add probes here when introducing additional dependencies.
        for module in PROBES.get(package.lower(), (package,)):
            try:
                importer(module)
            except Exception as exc:
                failures.append((package, f'{module}: {type(exc).__name__}: {exc}'))
                break
    return failures


def install_command(path=ROOT / 'requirements.txt'):
    args = [sys.executable, '-m', 'pip', 'install', '-r', str(Path(path).resolve())]
    return subprocess.list2cmdline(args) if os.name == 'nt' else shlex.join(args)


def preflight():
    os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
    try:
        failures = check_requirements()
    except OSError as exc:
        print(f'Cannot read requirements.txt: {exc}', file=sys.stderr)
        return False
    if not failures:
        return True
    print('\nWild Thumper Control Station v0.5 — dependencies required', file=sys.stderr)
    for package, reason in failures:
        print(f'  {package}: {reason}', file=sys.stderr)
    print('\nInstall the requirements using the same Python interpreter:', file=sys.stderr)
    print(f'  {install_command()}', file=sys.stderr)
    if Path('/etc/arch-release').exists() or Path('/etc/manjaro-release').exists():
        print('\nArch/Manjaro system Python: prefer system packages:', file=sys.stderr)
        print('  sudo pacman -S python-pyqt6 python-pygame python-pyserial', file=sys.stderr)
    print('\nThen run main.py again. No packages were installed automatically.', file=sys.stderr)
    return False
