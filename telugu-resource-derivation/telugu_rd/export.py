"""Module 10b: Reference & publishing outputs (Glossary, Verse-by-Verse Table, TEI-XML, CoNLL-U, JSON, CSV ZIP bundle, SQLite DB)."""

from __future__ import annotations

import csv
import io
import json
import sqlite3
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from xml.sax.saxutils import escape as xml_escape

from .lexicons import GLOSSARY_SEEDS
from .models import Document


# ---------------------------------------------------------------------------
# 1. Glossary / Dictionary Skeleton with Citations
# ---------------------------------------------------------------------------

def build_glossary(doc: Document, lexical_res: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Build scholarly glossary entries with headword, transliteration, POS, etymology, forms, gloss, and citations."""
    glossary = []
    for entry in lexical_res.get("lemma_list", []):
        lem = entry["lemma"]
        meaning = GLOSSARY_SEEDS.get(lem, "")
        if not meaning:
            # Try matching a form or stem in seed lexicon
            for af in entry["attested_forms"]:
                if af["form"] in GLOSSARY_SEEDS:
                    meaning = GLOSSARY_SEEDS[af["form"]]
                    break
        if not meaning:
            meaning = "[Scholarly gloss to be entered]"

        glossary.append({
            "headword": lem,
            "iso15919": entry["iso15919"],
            "pos": entry["pos"],
            "etymology": entry["etymology"],
            "frequency": entry["total_count"],
            "attested_forms": ", ".join(f"{f['form']} ({f['count']})" for f in entry["attested_forms"][:8]),
            "meaning": meaning,
            "citations": ", ".join(entry["citations"][:8]),
        })
    return glossary


# ---------------------------------------------------------------------------
# 2. Verse-by-Verse Scholarly Publishing Table
# ---------------------------------------------------------------------------

def build_verse_table(
    doc: Document,
    prosody_res: Dict[str, Any],
    semantics_res: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Build verse-by-verse table with original, transliteration, sandhi-splits, meter, rasa, and translation slot."""
    pros_map = {vs["address"]: vs for vs in prosody_res.get("verse_scans", [])}
    rasa_map = {vr["address"]: vr for vr in semantics_res.get("navarasa", {}).get("per_verse", [])}
    canto_titles = {c.canto_num: c.title for c in doc.cantos}

    rows = []
    for v in doc.verses:
        vp = pros_map.get(v.address, {})
        vr = rasa_map.get(v.address, {})

        split_lines = []
        for ln in v.lines:
            pieces = []
            for tok in ln.tokens:
                if tok.sandhi_split:
                    pieces.append(" + ".join(tok.sandhi_split))
                elif tok.compound_split:
                    pieces.append("-".join(tok.compound_split))
                else:
                    pieces.append(tok.normalized)
            split_lines.append(" | ".join(pieces))

        rows.append({
            "address": v.address,
            "canto": canto_titles.get(v.canto_num, f"Canto {v.canto_num}"),
            "declared_meter": v.declared_meter,
            "detected_meter": vp.get("detected_meter", "Unclassified"),
            "telugu_meter": vp.get("telugu_meter", ""),
            "meter_confidence": vp.get("confidence", 0.0),
            "yati_status": vp.get("yati_summary", {}).get("status", "N/A"),
            "prasa_status": vp.get("prasa_summary", {}).get("status", "N/A"),
            "dominant_rasa": vr.get("dominant_rasa", "Neutral"),
            "original": v.normalized_text,
            "iso15919": "\n".join(ln.iso15919 for ln in v.lines),
            "devanagari": "\n".join(ln.devanagari for ln in v.lines),
            "word_split": "\n".join(split_lines),
            "translation": "[Translation / Vyākhyāna slot]",
        })
    return rows


# ---------------------------------------------------------------------------
# 3. TEI-XML Export (Scholarly TEI P5)
# ---------------------------------------------------------------------------

def export_tei_xml(doc: Document, prosody_res: Dict[str, Any]) -> str:
    """Export annotated Classical Telugu document as valid TEI P5 XML."""
    pros_map = {vs["address"]: vs for vs in prosody_res.get("verse_scans", [])}
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:lang="te">',
        "  <teiHeader>",
        "    <fileDesc>",
        f"      <titleStmt><title>{xml_escape(doc.title)}</title></titleStmt>",
        "      <publicationStmt><p>Derived by CESCT Telugu Resource Derivation Toolkit</p></publicationStmt>",
        "      <sourceDesc><p>Derived from plain text / OCR input</p></sourceDesc>",
        "    </fileDesc>",
        "  </teiHeader>",
        "  <text>",
        "    <body>",
    ]

    for canto in doc.cantos:
        out.append(f'      <div type="{xml_escape(canto.section_type)}" n="{canto.canto_num}">')
        out.append(f"        <head>{xml_escape(canto.title)}</head>")
        for verse in canto.verses:
            vp = pros_map.get(verse.address, {})
            meter = xml_escape(vp.get("detected_meter", "unknown"))
            prasa = xml_escape(vp.get("prasa_summary", {}).get("status", "N/A"))
            out.append(f'        <lg type="verse" xml:id="v{verse.address}" n="{verse.verse_num}" met="{meter}" ana="prasa:{prasa}">')
            for ln in verse.lines:
                out.append(f'          <l xml:id="l{ln.address}" n="{ln.line_num}" real="{xml_escape(ln.weight_pattern)}">')
                w_tags = []
                for tok in ln.tokens:
                    w_tags.append(
                        f'<w xml:id="w{tok.address}" lemma="{xml_escape(tok.lemma)}" '
                        f'pos="{xml_escape(tok.pos)}" ana="#{xml_escape(tok.etymology)}">'
                        f"{xml_escape(tok.normalized)}</w>"
                    )
                out.append("            " + " ".join(w_tags))
                out.append("          </l>")
            out.append("        </lg>")
        out.append("      </div>")

    out.extend(["    </body>", "  </text>", "</TEI>"])
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 4. CoNLL-U Export (Universal Dependencies 10-column format)
# ---------------------------------------------------------------------------

def export_conllu(doc: Document, prosody_res: Dict[str, Any]) -> str:
    """Export document in standard CoNLL-U format."""
    pros_map = {vs["address"]: vs for vs in prosody_res.get("verse_scans", [])}
    blocks: List[str] = []

    for v in doc.verses:
        meter = pros_map.get(v.address, {}).get("detected_meter", "Unknown")
        for ln in v.lines:
            lines_out = [
                f"# sent_id = {ln.address}",
                f"# text = {ln.normalized}",
                f"# translit = {ln.iso15919}",
                f"# meter = {meter}",
            ]
            for idx, tok in enumerate(ln.tokens, start=1):
                feats = "|".join(f"{k}={val}" for k, val in sorted(tok.morph_features.items())) or "_"
                misc_parts = [
                    f"Addr={tok.address}",
                    f"Translit={tok.iso15919}",
                    f"Etym={tok.etymology}",
                ]
                if tok.sandhi_split:
                    misc_parts.append(f"Sandhi={'+'.join(tok.sandhi_split)}")
                cols = [
                    str(idx),
                    tok.normalized,
                    tok.lemma or tok.normalized,
                    tok.pos,
                    "_",
                    feats,
                    str(tok.head),
                    tok.deprel or "dep",
                    "_",
                    "|".join(misc_parts),
                ]
                lines_out.append("\t".join(cols))
            blocks.append("\n".join(lines_out))

    return "\n\n".join(blocks) + "\n"


# ---------------------------------------------------------------------------
# 5. CSV ZIP Bundle Export
# ---------------------------------------------------------------------------

def _dicts_to_csv_bytes(rows: List[Dict[str, Any]]) -> bytes:
    buf = io.StringIO()
    if not rows:
        return b""
    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for r in rows:
        flat = {}
        for k in fieldnames:
            val = r.get(k, "")
            if isinstance(val, (list, dict)):
                flat[k] = json.dumps(val, ensure_ascii=False)
            else:
                flat[k] = val
        writer.writerow(flat)
    # UTF-8 with BOM so Excel renders Telugu Unicode script cleanly!
    return buf.getvalue().encode("utf-8-sig")


def export_csv_zip_bytes(result: Dict[str, Any]) -> bytes:
    """Create an in-memory ZIP archive containing CSV tables for all major derived resources."""
    mem = io.BytesIO()
    tables: Dict[str, List[Dict[str, Any]]] = {
        "01_variant_spellings.csv": result["preprocessing"]["variant_spelling_table"],
        "01b_sandhi_viccheda_padaccheda.csv": result["preprocessing"].get("sandhi_viccheda", {}).get("splits_table", []),
        "02_per_canto_statistics.csv": result["statistics"]["per_canto"],
        "03_word_frequency_surface.csv": result["lexical"]["frequency_list"],
        "03b_word_frequency_padaccheda.csv": result["lexical"].get("padaccheda_frequency_list", []),
        "04_index_verborum.csv": result["lexical"]["index_verborum"],
        "04b_index_verborum_padaccheda.csv": result["lexical"].get("padaccheda_index_verborum", []),
        "05_reverse_index.csv": result["lexical"]["reverse_index"],
        "06_hapax_rare_words.csv": result["lexical"]["hapax_rare"],
        "07_collocation_scores.csv": result["collocations"]["collocation_scores"],
        "08_sandhi_splits.csv": result["morphology"]["sandhi_splits"],
        "09_compound_decompositions.csv": result["morphology"]["compound_decompositions"],
        "10_etymology_vocabulary.csv": result["etymology"]["classified_vocabulary"],
        "11_archaic_forms.csv": result["etymology"]["archaic_forms"],
        "12_prosody_timeline.csv": result["prosody"]["meter_timeline"],
        "13_named_entities.csv": result["semantics"]["named_entities"],
        "14_alankara_candidates.csv": result["semantics"]["alankara_candidates"],
        "15_glossary.csv": result["reference"]["glossary"],
        "16_verse_by_verse_table.csv": result["reference"]["verse_table"],
    }

    with zipfile.ZipFile(mem, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename, rows in tables.items():
            zf.writestr(filename, _dicts_to_csv_bytes(rows))

    return mem.getvalue()


# ---------------------------------------------------------------------------
# 6. SQLite Relational Database Export
# ---------------------------------------------------------------------------

def export_sqlite_file(doc: Document, result: Dict[str, Any], db_path: str | Path) -> Path:
    """Write complete derived resources into a queryable SQLite database."""
    path = Path(db_path)
    if path.exists():
        path.unlink()

    conn = sqlite3.connect(str(path))
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE cantos (
            canto_num INTEGER PRIMARY KEY,
            title TEXT,
            section_type TEXT,
            verse_count INTEGER,
            token_count INTEGER
        );
        CREATE TABLE verses (
            address TEXT PRIMARY KEY,
            canto_num INTEGER,
            verse_num INTEGER,
            declared_meter TEXT,
            detected_meter TEXT,
            telugu_meter TEXT,
            confidence REAL,
            yati_status TEXT,
            prasa_status TEXT,
            dominant_rasa TEXT,
            original_text TEXT,
            iso15919 TEXT,
            devanagari TEXT,
            word_split TEXT,
            translation TEXT
        );
        CREATE TABLE tokens (
            global_index INTEGER PRIMARY KEY,
            address TEXT,
            canto_num INTEGER,
            verse_num INTEGER,
            line_num INTEGER,
            word_num INTEGER,
            normalized TEXT,
            modernized TEXT,
            iso15919 TEXT,
            iast TEXT,
            roman TEXT,
            devanagari TEXT,
            kannada TEXT,
            lemma TEXT,
            pos TEXT,
            etymology TEXT,
            sandhi_split TEXT,
            compound_split TEXT,
            head INTEGER,
            deprel TEXT
        );
        CREATE TABLE glossary (
            headword TEXT PRIMARY KEY,
            iso15919 TEXT,
            pos TEXT,
            etymology TEXT,
            frequency INTEGER,
            attested_forms TEXT,
            meaning TEXT,
            citations TEXT
        );
        CREATE TABLE collocations (
            bigram TEXT PRIMARY KEY,
            w1 TEXT,
            w2 TEXT,
            count INTEGER,
            pmi REAL,
            llr REAL,
            t_score REAL,
            dice REAL
        );
        CREATE TABLE entities (
            canonical_name TEXT PRIMARY KEY,
            entity_type TEXT,
            count INTEGER,
            aliases_json TEXT,
            addresses_json TEXT
        );
        CREATE TABLE inverted_index (
            term TEXT,
            address TEXT
        );
        CREATE INDEX idx_tokens_norm ON tokens(normalized);
        CREATE INDEX idx_tokens_lemma ON tokens(lemma);
        CREATE INDEX idx_inv_term ON inverted_index(term);
        """
    )

    for c in doc.cantos:
        cur.execute(
            "INSERT INTO cantos VALUES (?, ?, ?, ?, ?)",
            (c.canto_num, c.title, c.section_type, len(c.verses), len(c.tokens)),
        )

    for vrow in result["reference"]["verse_table"]:
        parts = vrow["address"].split(".")
        c_num = int(parts[0]) if len(parts) > 0 else 1
        v_num = int(parts[1]) if len(parts) > 1 else 1
        cur.execute(
            "INSERT INTO verses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                vrow["address"], c_num, v_num, vrow["declared_meter"],
                vrow["detected_meter"], vrow["telugu_meter"], vrow["meter_confidence"],
                vrow["yati_status"], vrow["prasa_status"], vrow["dominant_rasa"],
                vrow["original"], vrow["iso15919"], vrow["devanagari"],
                vrow["word_split"], vrow["translation"],
            ),
        )

    cur.executemany(
        "INSERT INTO tokens VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                t.global_index, t.address, t.canto_num, t.verse_num, t.line_num, t.word_num,
                t.normalized, t.modernized, t.iso15919, t.iast, t.roman,
                t.devanagari, t.kannada, t.lemma, t.pos, t.etymology,
                " + ".join(t.sandhi_split) if t.sandhi_split else "",
                " + ".join(t.compound_split) if t.compound_split else "",
                t.head, t.deprel,
            )
            for t in doc.tokens
        ],
    )

    for g in result["reference"]["glossary"]:
        cur.execute(
            "INSERT OR REPLACE INTO glossary VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                g["headword"], g["iso15919"], g["pos"], g["etymology"],
                g["frequency"], g["attested_forms"], g["meaning"], g["citations"],
            ),
        )

    for col in result["collocations"]["collocation_scores"]:
        cur.execute(
            "INSERT OR REPLACE INTO collocations VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                col["bigram"], col["w1"], col["w2"], col["count"],
                col["pmi"], col["llr"], col["t_score"], col["dice"],
            ),
        )

    for ent in result["semantics"]["named_entities"]:
        cur.execute(
            "INSERT OR REPLACE INTO entities VALUES (?, ?, ?, ?, ?)",
            (
                ent["canonical_name"], ent["entity_type"], ent["count"],
                json.dumps(ent["aliases"], ensure_ascii=False),
                json.dumps(ent["addresses"], ensure_ascii=False),
            ),
        )

    cur.executemany(
        "INSERT INTO inverted_index VALUES (?, ?)",
        [(t.normalized, t.address) for t in doc.tokens],
    )

    conn.commit()
    conn.close()
    return path


def export_sqlite_bytes(doc: Document, result: Dict[str, Any]) -> bytes:
    """Return SQLite database file as raw bytes for HTTP download."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        export_sqlite_file(doc, result, tmp_path)
        return tmp_path.read_bytes()
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
