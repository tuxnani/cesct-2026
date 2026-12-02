# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller single-file Windows spec for Telugu Concordance & Chandas App."""

from pathlib import Path

project_root = Path(SPECPATH)

datas = [
    (str(project_root / "assets" / "fonts" / "NotoSansTelugu-Regular.ttf"), "assets/fonts"),
    (str(project_root / "assets" / "fonts" / "NotoSerifTelugu-Regular.ttf"), "assets/fonts"),
    (str(project_root / "db" / "lexicon.db"), "db"),
    (str(project_root / "nlp" / "chandassu_kb.json"), "nlp"),
    (str(project_root / "nlp" / "lexicon_kb.json"), "nlp"),
]

hiddenimports = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "openpyxl",
    "pandas",
    "sqlite3",
    "requests",
]

excludes = [
    "tkinter",
    "matplotlib",
    "scipy",
    "torch",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineCore",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.Qt3DCore",
]

a = Analysis(
    [str(project_root / "main.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="TeluguConcordance",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # --windowed (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
