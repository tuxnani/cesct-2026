# CESCT-2026 — Classical Telugu Computational Philology Toolkit

Software tools, linguistic knowledge bases, and interactive applications developed for the **Centre of Excellence for Studies in Classical Telugu (CESCT)**.

---

## Projects in This Repository

### 1. [`telugu-resource-derivation/`](telugu-resource-derivation/)
A 10-stage Python library, CLI, and FastAPI Web Workbench that transforms raw Classical Telugu plain/OCR text into comprehensive philological and computational linguistics resources:

- **Preprocessing & Transliteration:** Unicode NFC normalization, OCR cleanup, hierarchical structural indexing (`canto.verse.line.word`), archaic-vs-modern orthographic mapping (`ఱ`, `ఁ`, `ౘ`, `ౙ`), akṣara & laghu/guru segmentation, and multi-script transliteration (**ISO 15919, IAST, Roman, ITRANS, Harvard-Kyoto, Devanagari, Kannada**).
- **Pre-Concordance Sandhi Vicchēda (*Padacchēda*):** Phoneme-level Viterbi DP splitter handling multi-hop Sanskrit and Telugu sandhi (Savarṇadīrgha, Guṇa, Vṛddhi, Yaṇādēśa, Visarga, Hal, Ukāra, Druta-prakṛtika, Saralādēśa) prior to indexing and KWIC generation.
- **Statistics, Lexicography & Collocations:** Zipf's & Heaps' law fits, hapax/dis legomena, KWIC concordances, *Index Verborum*, n-grams, PMI/LLR collocations, and *makuṭam* / refrain detection.
- **Morphology, Etymology & Syntax:** Vibhakti/kāraka tagging, verbal inflection inventory, samāsa decomposition, SOV dependency parsing, and Tatsama/Tadbhava/Dēśya/Anyadēśya stratification.
- **Prosody (*Chandassu*):** 381-meter Classical Telugu Chandassu Knowledge Base (Vṛtta, Jāti, Upajāti, Akkara, Ragaḍa, Dvipada, Ṣaṭpada, Sīsamu) with gaṇa parsing, yati-maitri, and dvitīyākṣara prāsa verification.
- **Stylometry, Semantics & Exports:** Burrows' Delta authorship comparison, NER + alias clustering (51 clusters), character co-occurrence network, LDA topics, subword embeddings, Navarasa & Alaṅkāra detection, and TEI-XML / CoNLL-U / CSV / SQLite / JSON exports.

```bash
cd telugu-resource-derivation
pip install -r requirements.txt
python app.py
# Run tests:
python -m unittest discover -s tests -v
```

---

### 2. [`concordance_list_gen/`](concordance_list_gen/)
A standalone **100% Telugu-UI** Windows desktop application built with **PySide6 (Qt6)** for verse-by-verse morphological, grammatical, and prosodic (*Chandassu*) analysis and interactive 10-column concordance generation:

- **Embedded Telugu Fonts:** Bundles `NotoSansTelugu-Regular.ttf` and `NotoSerifTelugu-Regular.ttf` for accurate Complex Text Layout (HarfBuzz shaping of *vattulu* and *guṇintālu*) on any Windows machine.
- **Chandassu & Sandhi Analysis:** Auto-detects 381 classical meters, displays syllable-level laghu/guru breakdown, performs phoneme-level Sandhi Vicchēda, and lets scholars interactively edit and save custom word/sandhi overrides into local SQLite (`db/lexicon.db`).
- **Export & Packaging:** Exports formatted `.xlsx` and UTF-8-BOM `.csv` concordance tables and includes `build.spec` + `build.bat` (PyInstaller `--onefile --windowed`) for packaging into a single Windows `.exe`.

```bash
cd concordance_list_gen
pip install -r requirements.txt
python main.py
# Run tests:
python -m unittest discover -s tests -v
# Build standalone Windows .exe:
build.bat
```
