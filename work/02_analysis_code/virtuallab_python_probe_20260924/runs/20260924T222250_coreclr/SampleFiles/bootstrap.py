"""Lightweight environment check for TUT.0131.

This module only checks whether the Python packages needed by the use case
are available in the currently selected interpreter. It does not install
anything automatically.
"""

from __future__ import annotations

import importlib
import subprocess
import sys
from configparser import ConfigParser
from pathlib import Path
from typing import Iterable

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / 'config.ini'
config = ConfigParser()
config.read(str(CONFIG_PATH))
vl_path = config.get('paths', 'virtuallab', fallback='(unknown)')

REQUIRED_PACKAGES = (
    ("pythonnet", "pythonnet"),
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
)


def _print_status(name: str, available: bool) -> None:
    state = "present" if available else "missing"
    print(f"[bootstrap] {name}: {state}")


def _get_pip_version() -> str:
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except Exception:
        return "pip version unavailable"


def check_python_packages(packages: Iterable[tuple[str, str]] = REQUIRED_PACKAGES) -> None:
    """Import each required package and print a simple status line.

    Raises:
        ImportError: if one or more packages are missing or fail to import.
    """
    missing: list[str] = []
    print(f"[bootstrap] checking Python packages ({_get_pip_version()})")
    for display_name, module_name in packages:
        try:
            importlib.import_module(module_name)
            available = True
        except Exception:
            available = False
        _print_status(display_name, available)
        if not available:
            missing.append(display_name)

    if missing:
        raise ImportError(
            "Missing Python packages: " + ", ".join(missing) + ". Install them in the active interpreter and run again."
        )


def check_environment() -> None:
    """Run all lightweight bootstrap checks before the VLF import."""
    print(f'[bootstrap] VirtualLab path: {vl_path}')
    print(f'[bootstrap] Python: {sys.version.split()[0]} ({sys.executable})')
    check_python_packages()
    print('[bootstrap] dependency check finished, starting the simulation')
