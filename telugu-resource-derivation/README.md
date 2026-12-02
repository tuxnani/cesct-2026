# Classical Telugu Resource Derivation Toolkit (`telugu-resource-derivation`)

Developed for the **Centre of Excellence for Studies in Classical Telugu (CESCT)**.

Given plain text (typically raw OCR output of Classical Telugu literary works), this Python toolkit and interactive web workbench derives **10 comprehensive layers of linguistic, prosodic, philological, stylometric, semantic, and publishing resources**.

---

## Derived Resource Categories

1. **Preprocessing Outputs**: Unicode NFC normalization, ZWJ/ZWNJ & OCR artifact cleanup, structural indexing (`canto.verse.line.word` e.g. `2.14.3.5`), 5-layer transliteration (`ISO 15919`, `IAST`, `Roman`, `Devanagari`, `Kannada`), archaic-vs-modern variant spelling table (`ఱ`, `ఀ/ఁ`, `ఋ/ౠ`, `-ంబు`, `-న్`), and Telugu `akṣara` + `laghu (I) / guru (U)` weight segmentation.
2. **Basic Statistics**: Canto/verse/line/token/type/character/akṣara counts, TTR, STTR, Guiraud's R, hapax & dis legomena, length distributions, letter/syllable/`dvitva`/`samyuktākṣara` frequency tables, Zipf's law fit, Heaps' law vocabulary growth curve, and per-canto comparisons.
3. **Lexical Resources**: Word frequency list (raw, per 1,000, cumulative coverage), interactive KWIC concordance, Classical Telugu alphabetical `Index Verborum`, reverse index (for rhyme/suffix study), lemma dictionary skeleton, hapax/rare-word list, first/last attestation positions, and word dispersion (`Juilland's D`, `Gries' DP`, and dispersion barcode plot).
4. **Collocation & Usage**: Bigrams/trigrams/4-grams, recurring formulaic phrases (`nityavākyas`), collocation scores (`PMI`, `Log-Likelihood G²`, `t-score`, `Dice`), co-occurrence matrix & word association graph, left/right neighbor profiles, repeated line/refrain (`makuṭam`) detection, and auto-extracted usage examples.
5. **Morphology & Syntax**: Inflection tables per lemma (`vibhakti`/case, number, person, tense), Classical Telugu & Sanskrit **sandhi splitting** (Savarṇadīrgha, Guṇa, Yaṇādēśa, Ukāra/Druta, Saralādēśa, Āmrēḍita), **samāsa** compound decomposition, POS tagging & verb form inventory, suffix/postposition & `kāraka` usage list, and rule-based SOV dependency parsing.
6. **Etymology & Register**: Word origin classification (`Tatsama`, `Tadbhava`, `Dēśya`, `Anyadēśya`), Sanskrit-to-native ratio per canto, loanword list tracked by source language & historical period, and archaic Classical Telugu form inventory.
7. **Prosody & Poetics (Chandassu)**: Automated Chandassu meter identification across Vṛttas (*Utpalamāla, Campakamāla, Śārdūlavikrīḍita, Mattēbhavikrīḍita, Sragdharā, Mattakōkila, Tarala, Mālinī, Vasantatilaka, Bhujaṅgaprayāta*), Jātis (*Kanda, Dvipada*), and Upajātis (*Āṭaveladi, Tēṭagīti, Sīsamu*); gaṇa scansion; `yati-maitri` & `prāsa` verification with violation flags; `anuprāsa` & `antyaprāsa` rhyme detection; per-canto meter stats and pāda/caesura profiles.
8. **Stylometry & Comparison**: Function-word & MFW profiles, Burrows' Delta distance matrix & agglomerative clustering, heuristic Classical Telugu poetic tradition affinity, Keyness (`Log-Likelihood G²` & `Chi-Square χ²`), pairwise Jaccard/Dice overlap, and intertextual phrase & Sanskrit/ISO-stem parallel alignment.
9. **Semantic & Thematic Resources**: Named-entity recognition with alias/epithet clustering, character co-occurrence network graph, LDA topic models per canto, subword (fastText-style) + PPMI-SVD word embeddings & nearest neighbors, semantic fields, experimental Navarasa tagging, and figure-of-speech (`Upamā`, `Rūpaka`, `Utprēkṣā`, `Yamaka`) candidates.
10. **Reference, Search & Publishing Exports**: Scholarly glossary with citations, verse-by-verse edition table with editable translation slots, multi-modal search (exact, wildcard, regex, fuzzy Levenshtein, meter, rhyme, prāsa), interactive visualizations (word cloud, Zipf/Heaps curves, dispersion plot, meter timeline, co-occurrence networks), and one-click exports to **TEI-XML**, **CoNLL-U**, **JSON**, **CSV ZIP bundle**, **SQLite DB**, and **Inverted Index**.

---

## Quick Start

### 1. Launch the Interactive Web Workbench
```bash
cd telugu-resource-derivation
python app.py
```
Then open `http://127.0.0.1:8050` in your browser (it launches automatically unless `--no-browser` is passed).

### 2. Run from the Command Line (Batch Mode)
```bash
python cli.py samples/classical_anthology.txt -o out_anthology
```
With a second text for stylometry, keyness, and intertextual comparison:
```bash
python cli.py samples/classical_anthology.txt -c samples/comparison_satakam.txt -o out_compared --kwic ధర్మ
```

### 3. Use as a Python Library
```python
from pathlib import Path
from telugu_rd import analyze_text

raw = Path("samples/classical_anthology.txt").read_text(encoding="utf-8")
session = analyze_text(raw, title="Classical Anthology")

print(session.result["statistics"]["overview"])
print(session.result["prosody"]["summary"])
print(session.kwic("సుమతీ"))
```

### 4. Run Automated Tests
```bash
python -m unittest discover -s tests -v
```
