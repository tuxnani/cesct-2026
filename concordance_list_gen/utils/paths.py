"""Frozen-safe resource and writable SQLite database path helpers."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def get_base_dir() -> Path:
    """Return PyInstaller _MEIPASS temp folder when frozen, else project root."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


def resource_path(*parts: str) -> Path:
    """Resolve a bundled read-only asset path (works in dev and PyInstaller --onefile)."""
    return get_base_dir().joinpath(*parts)


def get_writable_db_path() -> Path:
    """Return a writable path for lexicon.db.

    In development mode, uses `<project>/db/lexicon.db` directly.
    When frozen as a single-file Windows `.exe`, copies the bundled pre-populated
    `db/lexicon.db` on first run into `%APPDATA%/CESCT_Telugu_Concordance/lexicon.db`
    so user-confirmed Sandhi rules and word overrides persist across launches.
    """
    bundled_db = resource_path("db", "lexicon.db")
    if not getattr(sys, "frozen", False):
        bundled_db.parent.mkdir(parents=True, exist_ok=True)
        return bundled_db

    appdata = os.environ.get("APPDATA") or str(Path.home())
    user_dir = Path(appdata) / "CESCT_Telugu_Concordance"
    user_dir.mkdir(parents=True, exist_ok=True)
    user_db = user_dir / "lexicon.db"

    if not user_db.exists() and bundled_db.exists():
        shutil.copy2(bundled_db, user_db)
    return user_db
