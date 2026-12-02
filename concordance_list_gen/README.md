# ప్రాచీన తెలుగు పదసూచిక & ఛందోవిశ్లేషణ వేదిక (`concordance_list_gen`)

Standalone Windows desktop application (100% Telugu UI, built with **PySide6 / Qt6**) for morphological, grammatical, Sandhi/Samāsa, and prosodic (*ఛందస్సు*) analysis of Classical Telugu poetry, generating an interactive 10-column Concordance Table (*అకారాది పదసూచిక*).

## Features

- **100% Telugu Interface with Embedded Noto Fonts**: Bundles `NotoSerifTelugu-Regular.ttf` (poetry display) and `NotoSansTelugu-Regular.ttf` (UI & tables) loaded dynamically at runtime via `QFontDatabase.addApplicationFont()` and `sys._MEIPASS`, ensuring crisp rendering of Telugu conjuncts (*వత్తులు*) and diacritics (*గుణింతాలు*) via Qt6/HarfBuzz on any Windows PC.
- **Chandas (`ఛందస్సు`) Scansion & Meter Detection**: Supports auto-detection and manual selection for *ఉత్పలమాల*, *చంపకమాల*, *శార్దూలం*, *మత్తేభం*, *కందం*, *తేటగీతి*, and *ఆటవెలది*, complete with a color-coded *లఘువు (`I`) / గురువు (`U`)* scansion bar and *యతి / ప్రాస* checks.
- **Hybrid Sandhi Vicchēda + Human-in-the-Loop Override**: Phoneme-level Viterbi Sandhi engine (`సవర్ణదీర్ఘ`, `గుణ`, `వృద్ధి`, `యణాదేశ`, `విసర్గ`, `హల్`, `ఉత్వ`, `ఇత్వ`, `సరళాదేశ`, `ద్రుతప్రకృతిక`, `ఆమ్రేడిత`) paired with a right-side Word Editor & modal dialog (`పద సవరణ & సంధి వివరాలు`). Confirmed overrides persist in SQLite (`lexicon.db`) and automatically apply to future poems. Includes an optional OpenAI-compatible API hook with full offline fallback.
- **10-Column Interactive Concordance Table**: Searchable, sortable, and filterable by POS, Vibhakti, or Etymology, with root-grouping toggle and exports to **Excel (`.xlsx`)** and **CSV (UTF-8 with BOM)**.
- **Single-File Windows Executable (`.exe`)**: Packaged via `build.spec` and `build.bat` (PyInstaller `--onefile --windowed`).

## Running from Source

```powershell
cd concordance_list_gen
python db\init_db.py
python main.py
```

## Building the Standalone `.exe`

```powershell
cd concordance_list_gen
.\build.bat
```
Output executable: `dist\TeluguConcordance.exe`.
