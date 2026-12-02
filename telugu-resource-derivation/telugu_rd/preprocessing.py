"""Module 1: Preprocessing outputs (normalization, structural index, transliteration, variant spelling, akṣara & weight segmentation)."""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from typing import Any, Dict, List, Tuple

from .lexicons import (
    ALL_MATRAS,
    ARASUNNA,
    COMBINING_CANDRABINDU,
    CONS_TO_ISO,
    CONSONANTS,
    DECLARED_METER_TAGS,
    INDEP_VOWELS,
    ISO_TO_HK_MAP,
    ISO_TO_IAST_MAP,
    ISO_TO_ITRANS_MAP,
    ISO_TO_ROMAN_MAP,
    LONG_INDEP_VOWELS,
    LONG_MATRAS,
    MATRA_TO_ISO,
    SECTION_KEYWORDS,
    SUNNA,
    TELUGU_DIGITS,
    TELUGU_TO_DEVA,
    TELUGU_TO_KANNADA_SPECIAL,
    VIRAMA,
    VISARGA,
    VOWEL_TO_ISO,
)
from .models import Akshara, Canto, Document, Line, Token, Verse

# Regex helpers
_ZW_REGEX = re.compile(r"[\u200B\uFEFF\u00AD]")
_STRAY_ZWJ = re.compile(r"(?<![\u0C4D])\u200D|\u200C(?![\u0C00-\u0C7F])")
_INLINE_VERSE_NUM = re.compile(r"(?:\|\|\s*[\d౦-౯]+\s*\|\||\([\d౦-౯]+\)|\[[\d౦-౯]+\])")
_STRAY_PUNCT = re.compile(r"[|।॥~_`^*#@=<>{}\[\]\\]+")
_MULTI_SPACE = re.compile(r"[ \t]+")
_TOKEN_STRIP = re.compile(r"^[\s,.;:!?\"'()\-–—‘’“”|।॥\d౦-౯]+|[\s,.;:!?\"'()\-–—‘’“”|।॥\d౦-౯]+$")

# Matches verse header like "ఉ. 1.", "ఆ.వె. 10.", "కం.", "శా. 4"
_METER_HEADER_RE = re.compile(
    r"^\s*([అ-హఀ-౿]{1,12}(?:\.[అ-హఀ-౿]{1,6})?)\.?\s*([\d౦-౯]+)?\.?\s*(.*)$"
)
_NUM_ONLY_HEADER_RE = re.compile(r"^\s*([\d౦-౯]+)\s*[.):\-]?\s*$")


# ---------------------------------------------------------------------------
# Transliteration Engines
# ---------------------------------------------------------------------------

def telugu_to_iso15919(text: str) -> str:
    """Convert Telugu Unicode text to scholarly ISO 15919 transliteration."""
    out: List[str] = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch in VOWEL_TO_ISO:
            out.append(VOWEL_TO_ISO[ch])
        elif ch in CONS_TO_ISO:
            out.append(CONS_TO_ISO[ch])
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                i += 1  # suppress inherent 'a'
            elif nxt in MATRA_TO_ISO:
                out.append(MATRA_TO_ISO[nxt])
                i += 1
            else:
                out.append("a")
        elif ch in MATRA_TO_ISO:
            out.append(MATRA_TO_ISO[ch])
        elif ch == SUNNA:
            out.append("ṁ")
        elif ch in (ARASUNNA, COMBINING_CANDRABINDU):
            out.append("m̐")
        elif ch == VISARGA:
            out.append("ḥ")
        elif ch == VIRAMA:
            pass
        elif "౦" <= ch <= "౯":
            out.append(ch.translate(TELUGU_DIGITS))
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def telugu_to_iast(text: str) -> str:
    """Convert Telugu text to IAST transliteration."""
    iso = telugu_to_iso15919(text)
    for src, dst in ISO_TO_IAST_MAP.items():
        iso = iso.replace(src, dst)
    return iso


def telugu_to_roman(text: str) -> str:
    """Convert Telugu text to readable ASCII Roman transliteration."""
    iso = telugu_to_iso15919(text)
    for src, dst in ISO_TO_ROMAN_MAP.items():
        iso = iso.replace(src, dst)
    return iso


def telugu_to_itrans(text: str) -> str:
    """Convert Telugu text to ITRANS ASCII transliteration."""
    iso = telugu_to_iso15919(text)
    for src, dst in ISO_TO_ITRANS_MAP.items():
        iso = iso.replace(src, dst)
    return iso


def telugu_to_hk(text: str) -> str:
    """Convert Telugu text to Harvard-Kyoto ASCII transliteration."""
    iso = telugu_to_iso15919(text)
    for src, dst in ISO_TO_HK_MAP.items():
        iso = iso.replace(src, dst)
    return iso


def telugu_to_devanagari(text: str) -> str:
    """Transliterate Telugu script to Devanagari script."""
    return "".join(TELUGU_TO_DEVA.get(ch, ch) for ch in text)


def telugu_to_kannada(text: str) -> str:
    """Transliterate Telugu script to Kannada script via Unicode cognate block."""
    out: List[str] = []
    for ch in text:
        if ch in TELUGU_TO_KANNADA_SPECIAL:
            out.append(TELUGU_TO_KANNADA_SPECIAL[ch])
        elif 0x0C00 <= ord(ch) <= 0x0C7F:
            mapped = ord(ch) + 0x80
            # Guard unassigned Kannada codepoints
            if mapped in (0x0C84, 0x0C8D, 0x0C91, 0x0CA9, 0x0CB4, 0x0CBA, 0x0CBB, 0x0CC5, 0x0CC9, 0x0CCE, 0x0CCF):
                out.append(ch)
            else:
                out.append(chr(mapped))
        else:
            out.append(ch)
    return "".join(out)


# ---------------------------------------------------------------------------
# Syllable (Akṣara) & Laghu / Guru Segmentation
# ---------------------------------------------------------------------------

def segment_aksharas(text: str) -> List[Akshara]:
    """Segment Telugu text into orthographic syllables (akṣaras) and assign laghu (I) / guru (U).

    Follows Classical Telugu chandassu rules across word boundaries within a line:
    - Long vowel (dīrgha / ai / au) -> Guru (U)
    - Pūrṇānusvāra (ం) or Visarga (ః) -> Guru (U)
    - Preceding a conjunct (samyuktākṣara / dvitva) -> Guru (U)
    - Preceding a trailing pollu / halant consonant (C + ్) -> Guru (U)
    - Arasunna (ఁ / ఀ) does NOT lengthen a short syllable.
    """
    raw_units: List[Dict[str, Any]] = []
    n = len(text)
    i = 0

    while i < n:
        ch = text[i]

        # Skip spaces / punctuation but keep track of nothing breaking line-level prosody
        if ch not in INDEP_VOWELS and ch not in CONSONANTS:
            i += 1
            continue

        start = i
        consonants_in_onset: List[str] = []
        vowel = ""
        is_long = False
        has_sunna = False
        has_visarga = False
        has_arasunna = False
        is_trailing_pollu = False

        if ch in INDEP_VOWELS:
            vowel = ch
            is_long = ch in LONG_INDEP_VOWELS
            i += 1
        elif ch in CONSONANTS:
            consonants_in_onset.append(ch)
            i += 1
            # Consume consonant clusters (C + virama + C ...)
            while i < n and text[i] == VIRAMA:
                if i + 1 < n and text[i + 1] in CONSONANTS:
                    consonants_in_onset.append(text[i + 1])
                    i += 2
                else:
                    # Bare halant / pollu consonant (e.g. న్ at word end)
                    is_trailing_pollu = True
                    i += 1
                    break

            if not is_trailing_pollu:
                if i < n and text[i] in ALL_MATRAS:
                    vowel = text[i]
                    is_long = vowel in LONG_MATRAS
                    i += 1
                else:
                    vowel = "అ"  # inherent short 'a'

        # Consume trailing modifiers (sunna, visarga, arasunna)
        while i < n and text[i] in (SUNNA, VISARGA, ARASUNNA, COMBINING_CANDRABINDU):
            if text[i] == SUNNA:
                has_sunna = True
            elif text[i] == VISARGA:
                has_visarga = True
            else:
                has_arasunna = True
            i += 1

        seg_text = text[start:i]

        if is_trailing_pollu and raw_units:
            # Attach pollu consonant to previous akṣara (making it Guru!)
            prev = raw_units[-1]
            prev["text"] += seg_text
            prev["has_pollu"] = True
            continue

        is_conjunct = len(consonants_in_onset) > 1
        is_dvitva = (
            len(consonants_in_onset) == 2
            and consonants_in_onset[0] == consonants_in_onset[1]
        ) or (
            len(consonants_in_onset) >= 2
            and len(set(consonants_in_onset)) == 1
        )
        base_c = consonants_in_onset[0] if consonants_in_onset else ""

        raw_units.append({
            "text": seg_text,
            "base_consonant": base_c,
            "vowel": vowel,
            "is_long": is_long,
            "is_conjunct": is_conjunct,
            "is_dvitva": is_dvitva,
            "has_sunna": has_sunna,
            "has_visarga": has_visarga,
            "has_arasunna": has_arasunna,
            "has_pollu": is_trailing_pollu,
        })

    # Second pass: assign laghu/guru considering following conjuncts
    aksharas: List[Akshara] = []
    for idx, u in enumerate(raw_units):
        reasons: List[str] = []
        if u["is_long"]:
            reasons.append("dīrgha vowel")
        if u["has_sunna"]:
            reasons.append("pūrṇānusvāra (ం)")
        if u["has_visarga"]:
            reasons.append("visarga (ః)")
        if u["has_pollu"]:
            reasons.append("pollu / halant")
        if idx + 1 < len(raw_units) and raw_units[idx + 1]["is_conjunct"]:
            reasons.append("before conjunct")

        if reasons:
            weight = "U"
            matras = 2
            reason = ", ".join(reasons)
        else:
            weight = "I"
            matras = 1
            reason = "hrasva (short)"

        aksharas.append(
            Akshara(
                text=u["text"],
                weight=weight,
                matras=matras,
                base_consonant=u["base_consonant"],
                vowel=u["vowel"],
                is_conjunct=u["is_conjunct"],
                is_dvitva=u["is_dvitva"],
                has_sunna=u["has_sunna"],
                has_visarga=u["has_visarga"],
                has_arasunna=u["has_arasunna"],
                reason=reason,
            )
        )

    return aksharas


# ---------------------------------------------------------------------------
# Variant Spelling Normalization (Archaic vs. Modern Classical Orthography)
# ---------------------------------------------------------------------------

def modernize_spelling(word: str) -> Tuple[str, List[str]]:
    """Return (modernized_word, list_of_orthographic_variant_categories)."""
    categories: List[str] = []
    mod = word

    if "ఱ" in mod:
        categories.append("śakaṭarēpha (ఱ → ర)")
        mod = mod.replace("ఱ", "ర")
    if COMBINING_CANDRABINDU in mod or ARASUNNA in mod:
        categories.append("arasunna (ఀ/ఁ)")
        mod = mod.replace(COMBINING_CANDRABINDU, "").replace(ARASUNNA, "")
    if any(ch in mod for ch in ("ఋ", "ౠ", "ృ", "ౄ")):
        categories.append("vocalic ṛ/ṝ (ఋ/ృ)")
    if "ౘ" in mod or "ౙ" in mod:
        categories.append("archaic affricate (ౘ/ౙ → చ/జ)")
        mod = mod.replace("ౘ", "చ").replace("ౙ", "జ")
    if "ఌ" in mod or "ౡ" in mod:
        categories.append("archaic vocalic ḷ (ఌ/ౡ)")
    if mod.endswith("ంబు") and len(mod) > 4:
        categories.append("classical nominal -ంబు → -ము")
        mod = mod[:-3] + "ము"
    elif mod.endswith("మ్ము") and len(mod) > 4:
        categories.append("classical geminate -మ్ము → -ము")
        mod = mod[:-4] + "ము"
    elif mod.endswith("న్") and len(mod) > 3:
        categories.append("druta-prakṛtika (-న్ → -ను)")
        mod = mod[:-1] + "ు"

    return mod, categories


# ---------------------------------------------------------------------------
# Normalization & Structural Indexing
# ---------------------------------------------------------------------------

def clean_raw_ocr_text(raw_text: str) -> Tuple[str, Dict[str, int]]:
    """Normalize Unicode (NFC), handle ZWJ/ZWNJ, remove stray OCR punctuation."""
    log: Dict[str, int] = {
        "nfc_changed": 0,
        "zw_removed": 0,
        "inline_verse_nums_removed": 0,
        "stray_punct_removed": 0,
        "blank_lines_collapsed": 0,
    }

    nfc = unicodedata.normalize("NFC", raw_text)
    if nfc != raw_text:
        log["nfc_changed"] = 1

    # Standardize line endings
    text = nfc.replace("\r\n", "\n").replace("\r", "\n")

    # Remove zero-width spaces/BOM and stray ZWJ/ZWNJ
    text, c1 = _ZW_REGEX.subn("", text)
    text, c2 = _STRAY_ZWJ.subn("", text)
    log["zw_removed"] = c1 + c2

    # Remove inline verse numbers like || 16 || or (12)
    text, c3 = _INLINE_VERSE_NUM.subn("", text)
    log["inline_verse_nums_removed"] = c3

    # Remove stray OCR punctuation artifacts
    text, c4 = _STRAY_PUNCT.subn(" ", text)
    log["stray_punct_removed"] = c4

    # Collapse spaces per line
    cleaned_lines = []
    prev_blank = False
    for line in text.split("\n"):
        line = _MULTI_SPACE.sub(" ", line).strip()
        if not line:
            if not prev_blank:
                cleaned_lines.append("")
                prev_blank = True
            else:
                log["blank_lines_collapsed"] += 1
        else:
            cleaned_lines.append(line)
            prev_blank = False

    return "\n".join(cleaned_lines).strip(), log


# Only major chapter/canto structural divisions trigger a new Canto boundary;
# verse-level tags (వచనము, శ్లోకము, గద్యము) are handled by _parse_meter_header.
_CANTO_SECTION_TYPES = {
    "asvasamu", "parvamu", "kanda", "satakamu", "adhyayamu", "sargamu",
    "sandarbhamu", "skandhamu", "khandamu", "prakaranamu", "ullasamu",
    "sopanamu", "astakamu", "dasakamu", "pithika", "avatarika",
    "patalamu", "sandhi_canto",
}


def _detect_section_heading(line: str) -> Tuple[bool, str]:
    """Detect if a line is a canto/chapter heading (āśvāsamu, parvamu, kāṇḍa, etc.)."""
    stripped = line.strip()
    if not stripped or len(stripped) > 100:
        return False, ""
    # Do not mistake long prose sentences mentioning ఆశ్వాసముల for headings
    if len(stripped.split()) > 9:
        return False, ""
    for sec_type, keywords in SECTION_KEYWORDS:
        if sec_type not in _CANTO_SECTION_TYPES:
            continue
        for kw in keywords:
            if kw in stripped:
                # Ensure it's a heading-like phrase (usually has ordinal/dash/few words)
                if not stripped.endswith("తిమి.") and not stripped.endswith("చిరి."):
                    return True, sec_type
    return False, ""


def _parse_meter_header(line: str) -> Tuple[bool, str, str, str]:
    """Check if a line starts with a Telugu verse meter tag like 'ఉ. 1.' or 'ఆ.వె. 10.'

    Returns (is_header, canonical_meter_name, source_verse_num, remainder_text).
    """
    m = _METER_HEADER_RE.match(line)
    if not m:
        return False, "", "", line
    tag, vnum, rest = m.group(1), m.group(2) or "", m.group(3).strip()
    if tag in DECLARED_METER_TAGS:
        # Must either have a period after tag, or a verse number, or stand alone on its line
        has_dot = line.lstrip().startswith(tag + ".")
        if has_dot or vnum or not rest:
            return True, DECLARED_METER_TAGS[tag], vnum.translate(TELUGU_DIGITS), rest
    return False, "", "", line


def preprocess_document(raw_text: str, title: str = "Classical Telugu Text") -> Document:
    """Run full preprocessing pipeline on raw OCR / plain Telugu text."""
    cleaned_text, ocr_log = clean_raw_ocr_text(raw_text)

    cantos: List[Canto] = []
    current_canto = Canto(canto_num=1, title="ప్రథమ విభాగము (Section 1)", section_type="section")
    canto_started_explicitly = False

    verses: List[Verse] = []
    all_lines: List[Line] = []
    all_tokens: List[Token] = []

    current_verse_lines: List[str] = []
    current_meter_tag = ""
    current_source_num = ""
    verse_counter_in_canto = 0
    global_tok_idx = 0

    variant_tracker: Dict[Tuple[str, str], Dict[str, Any]] = {}

    def flush_verse() -> None:
        nonlocal current_verse_lines, current_meter_tag, current_source_num
        nonlocal verse_counter_in_canto, global_tok_idx

        if not current_verse_lines:
            return

        verse_counter_in_canto += 1
        c_num = current_canto.canto_num
        v_num = verse_counter_in_canto
        v_addr = f"{c_num}.{v_num}"
        verse = Verse(
            address=v_addr,
            canto_num=c_num,
            verse_num=v_num,
            declared_meter=current_meter_tag,
            source_number=current_source_num,
        )

        for l_idx, raw_ln in enumerate(current_verse_lines, start=1):
            # Remove stray leading/trailing numbers inside verse lines
            norm_ln = re.sub(r"^\s*[\d౦-౯]+[.)]?\s*", "", raw_ln).strip()
            norm_ln = re.sub(r"\s*[\d౦-౯]+\s*$", "", norm_ln).strip()
            if not norm_ln:
                continue

            l_addr = f"{c_num}.{v_num}.{l_idx}"
            line_aksharas = segment_aksharas(norm_ln)
            line_obj = Line(
                address=l_addr,
                canto_num=c_num,
                verse_num=v_num,
                line_num=l_idx,
                raw=raw_ln,
                normalized=norm_ln,
                iso15919=telugu_to_iso15919(norm_ln),
                devanagari=telugu_to_devanagari(norm_ln),
                kannada=telugu_to_kannada(norm_ln),
                aksharas=line_aksharas,
            )

            w_idx = 0
            for raw_word in norm_ln.split():
                clean_w = _TOKEN_STRIP.sub("", raw_word)
                if not clean_w:
                    continue
                w_idx += 1
                global_tok_idx += 1
                t_addr = f"{c_num}.{v_num}.{l_idx}.{w_idx}"
                modern_w, var_cats = modernize_spelling(clean_w)
                tok_aksharas = segment_aksharas(clean_w)

                tok = Token(
                    address=t_addr,
                    global_index=global_tok_idx,
                    canto_num=c_num,
                    verse_num=v_num,
                    line_num=l_idx,
                    word_num=w_idx,
                    raw=raw_word,
                    normalized=clean_w,
                    modernized=modern_w,
                    iso15919=telugu_to_iso15919(clean_w),
                    iast=telugu_to_iast(clean_w),
                    roman=telugu_to_roman(clean_w),
                    devanagari=telugu_to_devanagari(clean_w),
                    kannada=telugu_to_kannada(clean_w),
                    aksharas=tok_aksharas,
                )
                line_obj.tokens.append(tok)
                all_tokens.append(tok)

                if var_cats:
                    key = (clean_w, modern_w)
                    if key not in variant_tracker:
                        variant_tracker[key] = {
                            "archaic_form": clean_w,
                            "modern_form": modern_w,
                            "iso15919": tok.iso15919,
                            "categories": var_cats,
                            "count": 0,
                            "addresses": [],
                        }
                    variant_tracker[key]["count"] += 1
                    if len(variant_tracker[key]["addresses"]) < 20:
                        variant_tracker[key]["addresses"].append(t_addr)

            if line_obj.tokens:
                verse.lines.append(line_obj)
                all_lines.append(line_obj)

        if verse.lines:
            current_canto.verses.append(verse)
            verses.append(verse)

        current_verse_lines = []
        current_meter_tag = ""
        current_source_num = ""

    for line in cleaned_text.split("\n"):
        stripped = line.strip()
        if not stripped:
            flush_verse()
            continue

        is_sec, sec_type = _detect_section_heading(stripped)
        if is_sec:
            flush_verse()
            if current_canto.verses:
                cantos.append(current_canto)
                next_num = len(cantos) + 1
                current_canto = Canto(canto_num=next_num, title=stripped, section_type=sec_type)
            else:
                current_canto.title = stripped
                current_canto.section_type = sec_type
            canto_started_explicitly = True
            verse_counter_in_canto = 0
            continue

        # Pure numeric verse separator (e.g. "12." on its own line)
        num_m = _NUM_ONLY_HEADER_RE.match(stripped)
        if num_m:
            flush_verse()
            current_source_num = num_m.group(1).translate(TELUGU_DIGITS)
            continue

        is_mhdr, m_name, v_num, remainder = _parse_meter_header(stripped)
        if is_mhdr:
            flush_verse()
            current_meter_tag = m_name
            current_source_num = v_num
            if remainder:
                current_verse_lines.append(remainder)
            continue

        current_verse_lines.append(stripped)

    flush_verse()
    if current_canto.verses or not cantos:
        cantos.append(current_canto)

    # Reconstruct clean normalized text from parsed structure
    norm_blocks: List[str] = []
    for c in cantos:
        if canto_started_explicitly or len(cantos) > 1:
            norm_blocks.append(f"=== {c.title} ===")
        for v in c.verses:
            norm_blocks.append(v.normalized_text)
    final_norm_text = "\n\n".join(norm_blocks)

    variant_list = sorted(variant_tracker.values(), key=lambda x: (-x["count"], x["archaic_form"]))

    return Document(
        title=title,
        raw_text=raw_text,
        normalized_text=final_norm_text,
        cantos=cantos,
        tokens=all_tokens,
        verses=verses,
        lines=all_lines,
        variant_spellings=variant_list,
        ocr_cleanup_log=ocr_log,
    )


def summarize_preprocessing(doc: Document) -> Dict[str, Any]:
    """Build serializable summary for Section 1 (Preprocessing outputs)."""
    return {
        "title": doc.title,
        "ocr_cleanup_log": doc.ocr_cleanup_log,
        "normalized_text": doc.normalized_text,
        "transliteration_layers": {
            "iso15919": "\n\n".join(
                "\n".join(ln.iso15919 for ln in v.lines) for v in doc.verses
            ),
            "iast": "\n\n".join(
                "\n".join(telugu_to_iast(ln.normalized) for ln in v.lines) for v in doc.verses
            ),
            "roman": "\n\n".join(
                "\n".join(telugu_to_roman(ln.normalized) for ln in v.lines) for v in doc.verses
            ),
            "itrans": "\n\n".join(
                "\n".join(telugu_to_itrans(ln.normalized) for ln in v.lines) for v in doc.verses
            ),
            "hk": "\n\n".join(
                "\n".join(telugu_to_hk(ln.normalized) for ln in v.lines) for v in doc.verses
            ),
            "devanagari": "\n\n".join(
                "\n".join(ln.devanagari for ln in v.lines) for v in doc.verses
            ),
            "kannada": "\n\n".join(
                "\n".join(ln.kannada for ln in v.lines) for v in doc.verses
            ),
        },
        "structural_index": {
            "cantos": [c.to_dict() for c in doc.cantos],
            "sample_tokens": [t.to_dict() for t in doc.tokens[:200]],
            "total_indexed_tokens": len(doc.tokens),
        },
        "variant_spelling_table": doc.variant_spellings,
        "sandhi_viccheda": doc.sandhi_summary,
        "syllable_segmentation": [
            {
                "address": ln.address,
                "text": ln.normalized,
                "akshara_count": len(ln.aksharas),
                "matra_count": ln.matra_count,
                "weight_pattern": ln.weight_pattern,
                "aksharas": [
                    {"text": a.text, "weight": a.weight, "matras": a.matras, "reason": a.reason}
                    for a in ln.aksharas
                ],
            }
            for ln in doc.lines[:120]
        ],
    }
