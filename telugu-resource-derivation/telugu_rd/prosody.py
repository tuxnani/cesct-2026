"""Module 7: Classical Telugu Prosody & Poetics (Chandassu meter ID, gaṇa scansion, yati-maitri & prāsa checks, anuprāsa/antyaprāsa, per-canto meter stats, pāda profiles)."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .models import Akshara, Document, Line, Verse


@lru_cache(maxsize=1)
def load_chandassu_kb() -> Dict[str, Any]:
    """Load the permanent 381-meter Classical Telugu Chandassu Knowledge Base."""
    kb_path = Path(__file__).resolve().parent / "data" / "chandassu_kb.json"
    if kb_path.exists():
        return json.loads(kb_path.read_text(encoding="utf-8"))
    return {"ganas": {}, "yati_prasa_rules": {}, "meters": []}

# ---------------------------------------------------------------------------
# 1. Gaṇa Tables (Tri-syllabic Akṣara Gaṇas, Sūrya, Indra, Caturmātrā)
# ---------------------------------------------------------------------------

TRISYLLABLE_GANAS: Dict[str, Tuple[str, str]] = {
    "IUU": ("ya", "య"),
    "UUU": ("ma", "మ"),
    "UUI": ("ta", "త"),
    "UIU": ("ra", "ర"),
    "IUI": ("ja", "జ"),
    "UII": ("bha", "భ"),
    "III": ("na", "న"),
    "IIU": ("sa", "స"),
}

REMAINDER_GANAS: Dict[str, Tuple[str, str]] = {
    "I": ("la", "ల"),
    "U": ("ga", "గ"),
    "IU": ("va/laga", "వ"),
    "UI": ("ha/gala", "హ"),
    "UU": ("gaga", "గగ"),
    "II": ("lala", "లల"),
}

SURYA_GANAS: Dict[str, str] = {
    "III": "న (na)",
    "UI": "హ/గల (ha)",
}

INDRA_GANAS: Dict[str, str] = {
    "IIII": "నల (nala)",
    "IIIU": "నగ (naga)",
    "IIUI": "సల (sala)",
    "UII": "భ (bha)",
    "UIU": "ర (ra)",
    "UUI": "త (ta)",
}

CATURMATRA_GANAS: Dict[str, str] = {
    "UU": "గగ (gaga)",
    "UII": "భ (bha)",
    "IUI": "జ (ja)",
    "IIU": "స (sa)",
    "IIII": "నల (nala)",
}

# ---------------------------------------------------------------------------
# 2. Vṛtta Meter Definitions (Exact Canonical Weight Patterns + Yati Pos)
# ---------------------------------------------------------------------------

VRITTA_DEFINITIONS: Dict[str, Dict[str, Any]] = {
    "Utpalamāla": {
        "telugu_name": "ఉత్పలమాల",
        "gana_formula": "భ-ర-న-భ-భ-ర-వ",
        "pattern": "UIIUIUIIIUIIUIIUIUIU",
        "syllables": 20,
        "yati_pos": 10,  # 1-based akṣara index
        "requires_prasa": True,
    },
    "Campakamāla": {
        "telugu_name": "చంపకమాల",
        "gana_formula": "న-జ-భ-జ-జ-జ-ర",
        "pattern": "IIIIUIUIIIUIIUIIUIUIU",
        "syllables": 21,
        "yati_pos": 11,
        "requires_prasa": True,
    },
    "Śārdūlavikrīḍita": {
        "telugu_name": "శార్దూలవిక్రీడితము",
        "gana_formula": "మ-స-జ-స-త-త-గ",
        "pattern": "UUUIIUIUIIIUUUIUUIU",
        "syllables": 19,
        "yati_pos": 13,
        "requires_prasa": True,
    },
    "Mattēbhavikrīḍita": {
        "telugu_name": "మత్తేభవిక్రీడితము",
        "gana_formula": "స-భ-ర-న-మ-య-వ",
        "pattern": "IIUUIIUIUIIIUUUIUUIU",
        "syllables": 20,
        "yati_pos": 14,
        "requires_prasa": True,
    },
    "Sragdharā": {
        "telugu_name": "స్రగ్ధర",
        "gana_formula": "మ-ర-భ-న-య-య-య",
        "pattern": "UUUUIUUIIIIIIUUIUUIUU",
        "syllables": 21,
        "yati_pos": 8,
        "requires_prasa": True,
    },
    "Mattakōkila": {
        "telugu_name": "మత్తకోకిల",
        "gana_formula": "ర-స-జ-జ-భ-ర",
        "pattern": "UIUIIUIUIIUIUIIUIU",
        "syllables": 18,
        "yati_pos": 11,
        "requires_prasa": True,
    },
    "Tarala": {
        "telugu_name": "తరళము",
        "gana_formula": "న-భ-ర-స-జ-జ-గ",
        "pattern": "IIIUIIUIUIIUIUIIUIU",
        "syllables": 19,
        "yati_pos": 12,
        "requires_prasa": True,
    },
    "Mālinī": {
        "telugu_name": "మాలిని",
        "gana_formula": "న-న-మ-య-య",
        "pattern": "IIIIIIUUUIUUIUU",
        "syllables": 15,
        "yati_pos": 9,
        "requires_prasa": True,
    },
    "Vasantatilaka": {
        "telugu_name": "వసంతతిలకము",
        "gana_formula": "త-భ-జ-జ-గ-గ",
        "pattern": "UUIUIIIUIIUIUU",
        "syllables": 14,
        "yati_pos": 8,
        "requires_prasa": True,
    },
    "Bhujaṅgaprayāta": {
        "telugu_name": "భుజంగప్రయాతము",
        "gana_formula": "య-య-య-య",
        "pattern": "IUUIUUIUUIUU",
        "syllables": 12,
        "yati_pos": 8,
        "requires_prasa": True,
    },
}

# ---------------------------------------------------------------------------
# 3. Classical Telugu Yati-Maitri Equivalence Groups
# ---------------------------------------------------------------------------

_VOWEL_NORM_MAP: Dict[str, str] = {
    "అ": "అ", "ఆ": "ఆ", "ా": "ఆ",
    "ఇ": "ఇ", "ి": "ఇ", "ఈ": "ఈ", "ీ": "ఈ",
    "ఉ": "ఉ", "ు": "ఉ", "ఊ": "ఊ", "ూ": "ఊ",
    "ఋ": "ఋ", "ృ": "ఋ", "ౠ": "ౠ", "ౄ": "ౠ",
    "ఎ": "ఎ", "ె": "ఎ", "ఏ": "ఏ", "ే": "ఏ",
    "ఐ": "ఐ", "ై": "ఐ",
    "ఒ": "ఒ", "ొ": "ఒ", "ఓ": "ఓ", "ో": "ఓ",
    "ఔ": "ఔ", "ౌ": "ఔ",
}

YATI_VOWEL_GROUPS = [
    {"అ", "ఆ", "ఐ", "ఔ"},
    {"ఇ", "ఈ", "ఎ", "ఏ", "ఋ", "ౠ"},
    {"ఉ", "ఊ", "ఒ", "ఓ"},
]

YATI_CONS_GROUPS = [
    {"క", "ఖ", "గ", "ఘ"},
    {"చ", "ఛ", "జ", "ఝ", "శ", "ష", "స"},
    {"ట", "ఠ", "డ", "ఢ"},
    {"త", "థ", "ద", "ధ"},
    {"ప", "ఫ", "బ", "భ", "వ"},
    {"న", "ణ"},
    {"ర", "ల", "ఱ", "ళ", "డ"},
    {"మ"},
    {"య", "హ"},
    {"వ", "బ"},
]

PRASA_EQUIV_GROUPS = [
    {"ఱ", "ర"}, {"న", "ణ"}, {"స", "ష", "శ"}, {"ల", "ళ", "డ", "ర"},
    {"ప", "వ"}, {"గ", "ఙ"}, {"జ", "ఞ"}, {"డ", "ణ"}, {"ద", "న"}, {"బ", "మ"},
]

CANDRA_GANAS: Dict[str, str] = {
    "UIII": "భల", "UIIU": "భగురు", "UIUI": "రల", "UIUU": "రగురు",
    "UUII": "తల", "UUIU": "తగ", "UUUI": "మలఘు", "IIIII": "నలల",
    "IIIIU": "నవ", "IIIUI": "నహ", "IIIUU": "నగగ", "IIUII": "సలల",
    "IIUIU": "సవ", "IIUUI": "సహ",
}


def _scan_extended_chandassu_kb(lines: List[Line]) -> Optional[Tuple[str, str, str, float, Optional[List[Any]], int, bool]]:
    """Match a verse against all 381 meters in `data/chandassu_kb.json` (Akkaras, Ragaḍas, Daṇḍakams, 308 Vṛttas)."""
    kb = load_chandassu_kb()
    meters = kb.get("meters", [])
    if not meters or not lines:
        return None

    ganas_kb = kb.get("ganas", {})
    n_lines = len(lines)
    weights_list = [ln.weight_pattern for ln in lines]
    matras_list = [ln.matra_count for ln in lines]
    avg_syl = sum(len(w) for w in weights_list) / n_lines

    def _slot_dict(slot: Any) -> Dict[str, str]:
        if isinstance(slot, int):
            return {e["pattern"]: e["name"] for e in ganas_kb.get("matra", {}).get(str(slot), [])}
        if slot == "S":
            return ganas_kb.get("surya", SURYA_GANAS)
        if slot == "I":
            return ganas_kb.get("indra", INDRA_GANAS)
        if slot == "C":
            return ganas_kb.get("chandra", CANDRA_GANAS)
        if slot == "U":
            return {"U": "గ"}
        if slot == "L":
            return {"I": "ల"}
        return ganas_kb.get("sub_ganas", {}).get(str(slot), {})

    def _dp_match(w_str: str, slots: List[Any]) -> Optional[List[Tuple[str, str, str]]]:
        n, m_len = len(w_str), len(slots)
        sdicts = [_slot_dict(s) for s in slots]
        memo: Dict[Tuple[int, int], Optional[List[Tuple[str, str, str]]]] = {}

        def solve(pos: int, idx: int) -> Optional[List[Tuple[str, str, str]]]:
            if idx == m_len:
                return [] if pos == n else None
            key = (pos, idx)
            if key in memo:
                return memo[key]
            gm = sdicts[idx]
            if not gm:
                memo[key] = None
                return None
            mx, mn = max(len(k) for k in gm), min(len(k) for k in gm)
            for l in range(mx, mn - 1, -1):
                if pos + l <= n:
                    sub = w_str[pos : pos + l]
                    cands = [sub]
                    if idx == m_len - 1 and pos + l == n and sub.endswith("I"):
                        cands.append(sub[:-1] + "U")
                    for cs in cands:
                        if cs in gm:
                            rest = solve(pos + l, idx + 1)
                            if rest is not None:
                                res = [(str(slots[idx]), gm[cs], sub)] + rest
                                memo[key] = res
                                return res
            memo[key] = None
            return None

        return solve(0, 0)

    best: Optional[Tuple[float, str, str, str, Optional[List[Any]], int, bool]] = None
    for m in meters:
        rt = m.get("rule_type")
        m_lines = m.get("lines", 4)
        if rt == "name" and m.get("canonical_patterns"):
            pats = m["canonical_patterns"]
            if m.get("subtype_code") == 13 and max(len(w) for w in weights_list) < 27:
                continue
            if len(pats) == 1 and abs(avg_syl - len(pats[0])) > 3.0:
                continue
            sc = sum(_vritta_match_score(w, pats[i % len(pats)]) for i, w in enumerate(weights_list)) / n_lines
            if sc >= 0.78:
                y_arr = m.get("yati") or []
                y_pos = int(y_arr[0][0]) if (y_arr and y_arr[0]) else 0
                if best is None or sc > best[0]:
                    best = (sc, m["name"], m["name"], m.get("padyam_subtype", "Vṛtta"), None, y_pos, bool(m.get("prasa")))
        elif rt in ("type", "weight", "subType") and m.get("rules"):
            if m_lines > 0 and n_lines != m_lines and not (m_lines == 2 and n_lines % 2 == 0):
                continue
            rules = m["rules"]
            parts = []
            hits = 0.0
            for i, (w_str, mat) in enumerate(zip(weights_list, matras_list)):
                sl = rules[i % len(rules)]
                if rt == "weight" and abs(mat - sum(sl)) > 3:
                    parts.append(None)
                    continue
                p = _dp_match(w_str, sl)
                parts.append(p)
                if p is not None:
                    hits += 1.0
            sc = hits / n_lines
            if sc >= 0.75:
                y_arr = m.get("yati") or []
                y_pos = -int(y_arr[0][0]) if (y_arr and y_arr[0]) else 0
                if best is None or sc > best[0]:
                    best = (sc, m["name"], m["name"], m.get("padyam_subtype", "Jāti"), parts, y_pos, bool(m.get("prasa")))

    if best is None:
        return None
    sc, name, tel, cat, parts, y_spec, req_p = best
    return (name, tel, cat, round(sc, 3), parts, y_spec, req_p)


def _check_yati_pair(ak1: Akshara, ak2: Akshara) -> Tuple[bool, str]:
    """Check Classical Telugu yati-maitri between two akṣaras."""
    v1 = _VOWEL_NORM_MAP.get(ak1.vowel, ak1.vowel)
    v2 = _VOWEL_NORM_MAP.get(ak2.vowel, ak2.vowel)
    c1 = ak1.base_consonant
    c2 = ak2.base_consonant

    # Vowel-only akṣaras or cross-vowel maitri (also య/హ with అ/ఆ)
    vowel_match = False
    for grp in YATI_VOWEL_GROUPS:
        if v1 in grp and v2 in grp:
            vowel_match = True
            break

    # Special rule: అ/ఆ/ఐ/ఔ have maitri with య/హ
    if (not c1 and v1 in {"అ", "ఆ", "ఐ", "ఔ"} and c2 in {"య", "హ"}) or (
        not c2 and v2 in {"అ", "ఆ", "ఐ", "ఔ"} and c1 in {"య", "హ"}
    ):
        return True, f"Svara-Yati ({ak1.text} ↔ {ak2.text})"

    # If both start with vowels (no consonant)
    if not c1 and not c2:
        if vowel_match:
            return True, f"Svara-Yati ({ak1.text} ↔ {ak2.text})"
        return False, f"Vowel mismatch ({ak1.text} vs {ak2.text})"

    # Consonant maitri + vowel harmony
    cons_match = False
    if c1 and c2:
        if c1 == c2:
            cons_match = True
        else:
            for grp in YATI_CONS_GROUPS:
                if c1 in grp and c2 in grp:
                    cons_match = True
                    break

    if cons_match and vowel_match:
        return True, f"Vyañjana+Svara Yati ({ak1.text} ↔ {ak2.text})"
    if cons_match:
        return True, f"Vyañjana Yati ({ak1.text} ↔ {ak2.text})"
    if vowel_match and (not c1 or not c2):
        return True, f"Svara Yati ({ak1.text} ↔ {ak2.text})"

    return False, f"Mismatch ({ak1.text} vs {ak2.text})"


# ---------------------------------------------------------------------------
# 4. Scansion & DP Partitioners for Vṛttas, Kanda, Upajātis, Dvipada
# ---------------------------------------------------------------------------

def scan_trisyllabic_ganas(weight_pattern: str) -> List[Dict[str, str]]:
    """Break a line's weight pattern into standard 3-syllable akṣara gaṇas."""
    ganas = []
    i = 0
    n = len(weight_pattern)
    while i < n:
        chunk = weight_pattern[i : i + 3]
        if len(chunk) == 3 and chunk in TRISYLLABLE_GANAS:
            iso, tel = TRISYLLABLE_GANAS[chunk]
            ganas.append({"name": iso, "telugu": tel, "weights": chunk})
        elif chunk in REMAINDER_GANAS:
            iso, tel = REMAINDER_GANAS[chunk]
            ganas.append({"name": iso, "telugu": tel, "weights": chunk})
        else:
            ganas.append({"name": chunk, "telugu": chunk, "weights": chunk})
        i += 3
    return ganas


def _partition_sequence(
    weights: str,
    slot_types: List[str],
    allow_final_guru: bool = True,
) -> Optional[List[Tuple[str, str, str]]]:
    """Exact DP partition of `weights` into a sequence of gaṇa types ('S'=Sūrya, 'I'=Indra, 'C'=Caturmātrā).

    Returns list of (slot_type, gana_label, matched_weights) or None.
    """
    n = len(weights)
    m = len(slot_types)
    memo: Dict[Tuple[int, int], Optional[List[Tuple[str, str, str]]]] = {}

    def _dict_for(st: str) -> Dict[str, str]:
        if st == "S":
            return SURYA_GANAS
        if st == "I":
            return INDRA_GANAS
        return CATURMATRA_GANAS

    def solve(pos: int, slot_idx: int) -> Optional[List[Tuple[str, str, str]]]:
        if slot_idx == m:
            return [] if pos == n else None
        key = (pos, slot_idx)
        if key in memo:
            return memo[key]

        st = slot_types[slot_idx]
        gdict = _dict_for(st)
        is_last_slot = slot_idx == m - 1

        for length in (4, 3, 2):
            if pos + length <= n:
                sub = weights[pos : pos + length]
                cand_subs = [sub]
                if is_last_slot and allow_final_guru and pos + length == n and sub.endswith("I"):
                    cand_subs.append(sub[:-1] + "U")
                for csub in cand_subs:
                    if csub in gdict:
                        rest = solve(pos + length, slot_idx + 1)
                        if rest is not None:
                            res = [(st, gdict[csub], sub)] + rest
                            memo[key] = res
                            return res

        memo[key] = None
        return None

    return solve(0, 0)


def _vritta_match_score(weight_pattern: str, target_pattern: str) -> float:
    """Compute similarity (0..1) of a line's weights to a target Vṛtta pattern."""
    if not weight_pattern or not target_pattern:
        return 0.0
    len_diff = abs(len(weight_pattern) - len(target_pattern))
    if len_diff > 3:
        return 0.0
    min_len = min(len(weight_pattern), len(target_pattern))
    matches = 0
    for idx in range(min_len):
        w_ch = weight_pattern[idx]
        t_ch = target_pattern[idx]
        # Allow pāda-final laghu to count as guru (pādānta guru license)
        if w_ch == t_ch or (idx == len(target_pattern) - 1 and t_ch == "U"):
            matches += 1
    return matches / max(len(weight_pattern), len(target_pattern))


def _classify_verse_meter(verse: Verse) -> Dict[str, Any]:
    """Identify Chandassu meter, gaṇa scansion, yati-maitri, and prāsa for a verse."""
    lines = verse.lines
    n_lines = len(lines)

    # Check explicit prose / vacanamu
    if verse.declared_meter == "Vacanamu (Prose)" or (n_lines == 1 and len(lines[0].aksharas) > 28):
        return {
            "address": verse.address,
            "canto_num": verse.canto_num,
            "declared_meter": verse.declared_meter or "Vacanamu (Prose)",
            "detected_meter": "Vacanamu (Prose)",
            "telugu_meter": "వచనము / గద్యము",
            "category": "Gadyam (Prose)",
            "confidence": 1.0,
            "yati_summary": {"status": "N/A", "passed": 0, "failed": 0, "details": []},
            "prasa_summary": {"status": "N/A", "consonants": [], "detail": "Prose passage"},
            "lines": [
                {
                    "address": ln.address,
                    "text": ln.normalized,
                    "akshara_count": len(ln.aksharas),
                    "matra_count": ln.matra_count,
                    "weights": ln.weight_pattern,
                    "ganas": [f"{g['telugu']}({g['weights']})" for g in scan_trisyllabic_ganas(ln.weight_pattern)],
                    "yati_ok": None,
                    "yati_detail": "N/A",
                }
                for ln in lines
            ],
        }

    # --- A. Test Vṛttas ---
    best_vritta = ""
    best_vritta_score = 0.0
    for m_name, m_def in VRITTA_DEFINITIONS.items():
        scores = [_vritta_match_score(ln.weight_pattern, m_def["pattern"]) for ln in lines]
        avg_s = sum(scores) / max(1, len(scores))
        if avg_s > best_vritta_score:
            best_vritta_score = avg_s
            best_vritta = m_name

    # --- B. Test Upajātis & Jātis via exact DP partitioning ---
    candidates: List[Tuple[str, str, str, float, Optional[List[Any]], int, bool]] = []
    # Tuple: (meter_name, telugu_name, category, score, per_line_ganas, yati_gana_idx_or_syl, requires_prasa)

    if best_vritta and best_vritta_score >= 0.72:
        vdef = VRITTA_DEFINITIONS[best_vritta]
        candidates.append((
            best_vritta, vdef["telugu_name"], "Vṛtta (వృత్తము)",
            best_vritta_score, None, vdef["yati_pos"], True,
        ))

    # Kanda (4 pādas: 3, 5, 3, 5 caturmātrā gaṇas -> 12, 20, 12, 20 mātrās)
    if n_lines == 4:
        k_parts = []
        k_hits = 0
        for idx, ln in enumerate(lines):
            slots = ["C"] * (3 if idx % 2 == 0 else 5)
            part = _partition_sequence(ln.weight_pattern, slots)
            k_parts.append(part)
            if part is not None:
                k_hits += 1
            else:
                # Near-match by mātrā count (OCR tolerance ±2 mātrās)
                target_m = 12 if idx % 2 == 0 else 20
                if abs(ln.matra_count - target_m) <= 2:
                    k_hits += 0.65
        k_score = k_hits / 4.0
        if k_score >= 0.65:
            candidates.append(("Kanda", "కందము", "Jāti (జాతి)", min(0.99, k_score), k_parts, -4, True))

        # Āṭaveladi (odd: S S S I I; even: S S S S S)
        a_parts = []
        a_hits = 0.0
        for idx, ln in enumerate(lines):
            slots = ["S", "S", "S", "I", "I"] if idx % 2 == 0 else ["S", "S", "S", "S", "S"]
            part = _partition_sequence(ln.weight_pattern, slots)
            a_parts.append(part)
            if part is not None:
                a_hits += 1.0
        a_score = a_hits / 4.0
        if a_score >= 0.5:
            candidates.append(("Āṭaveladi", "ఆటవెలది", "Upajāti (ఉపజాతి)", min(0.99, a_score), a_parts, -4, False))

        # Tēṭagīti (each pāda: S I I S S)
        t_parts = []
        t_hits = 0.0
        for ln in lines:
            part = _partition_sequence(ln.weight_pattern, ["S", "I", "I", "S", "S"])
            t_parts.append(part)
            if part is not None:
                t_hits += 1.0
        t_score = t_hits / 4.0
        if t_score >= 0.5:
            candidates.append(("Tēṭagīti", "తేటగీతి", "Upajāti (ఉపజాతి)", min(0.99, t_score), t_parts, -4, False))

    # Sīsamu (4 long pādas of 6 Indra + 2 Sūrya, OR 8 half-lines: odd=4 Indra, even=2 Indra + 2 Sūrya)
    if n_lines in (4, 8):
        s_parts = []
        s_hits = 0.0
        if n_lines == 8:
            for idx, ln in enumerate(lines):
                slots = ["I", "I", "I", "I"] if idx % 2 == 0 else ["I", "I", "S", "S"]
                part = _partition_sequence(ln.weight_pattern, slots)
                s_parts.append(part)
                if part is not None:
                    s_hits += 1.0
            s_score = s_hits / 8.0
        else:
            for ln in lines:
                part = _partition_sequence(ln.weight_pattern, ["I", "I", "I", "I", "I", "I", "S", "S"])
                s_parts.append(part)
                if part is not None:
                    s_hits += 1.0
            s_score = s_hits / 4.0
        if s_score >= 0.5:
            candidates.append(("Sīsamu", "సీసము", "Upajāti (ఉపజాతి)", min(0.99, s_score), s_parts, -3, False))

    # Dvipada (2 or 4 pādas: each = 3 Indra + 1 Sūrya)
    if n_lines in (2, 4):
        d_parts = []
        d_hits = 0.0
        for ln in lines:
            part = _partition_sequence(ln.weight_pattern, ["I", "I", "I", "S"])
            d_parts.append(part)
            if part is not None:
                d_hits += 1.0
        d_score = d_hits / n_lines
        if d_score >= 0.5:
            # Slight tie-break boost when 2 lines or declared Dvipada
            boost = 0.02 if (n_lines == 2 or verse.declared_meter == "Dvipada") else 0.0
            candidates.append(("Dvipada", "ద్విపద", "Jāti (జాతి)", min(0.99, d_score + boost), d_parts, -3, True))

    # Also consult the full 381-meter Chandamu KB (Akkaras, Ragaḍas, Daṇḍakams, 308 Vṛttas)
    # whenever core candidates are absent or below 0.85 confidence!
    best_core = max((c[3] for c in candidates), default=0.0)
    if best_core < 0.85:
        kb_hit = _scan_extended_chandassu_kb(lines)
        if kb_hit is not None:
            candidates.append(kb_hit)

    # Tie-break using declared meter if present and score is close
    if candidates:
        candidates.sort(
            key=lambda c: (
                c[3] + (0.08 if verse.declared_meter and c[0] == verse.declared_meter else 0.0),
                c[3],
            ),
            reverse=True,
        )
        chosen = candidates[0]
        meter_name, tel_name, cat, conf, dp_parts, yati_spec, req_prasa = chosen
    elif verse.declared_meter:
        meter_name = verse.declared_meter
        tel_name = VRITTA_DEFINITIONS.get(meter_name, {}).get("telugu_name", meter_name)
        cat = "Declared / Irregular"
        conf = round(best_vritta_score, 3) if best_vritta == meter_name else 0.5
        dp_parts = None
        yati_spec = VRITTA_DEFINITIONS.get(meter_name, {}).get("yati_pos", 0)
        req_prasa = meter_name not in ("Āṭaveladi", "Tēṭagīti", "Sīsamu")
    else:
        meter_name = "Unclassified / Free Verse"
        tel_name = "అనిర్దిష్ట ఛందస్సు"
        cat = "Other"
        conf = round(best_vritta_score, 3)
        dp_parts = None
        yati_spec = 0
        req_prasa = False

    # --- C. Line-by-line Gaṇa formatting & Yati-Maitri check ---
    line_reports = []
    yati_passed = 0
    yati_failed = 0
    yati_details = []

    for idx, ln in enumerate(lines):
        # Format gaṇas
        if dp_parts and idx < len(dp_parts) and dp_parts[idx] is not None:
            gana_strs = [f"{g_label}({g_w})" for _, g_label, g_w in dp_parts[idx]]
        else:
            gana_strs = [f"{g['telugu']}({g['weights']})" for g in scan_trisyllabic_ganas(ln.weight_pattern)]

        # Determine yati target syllable (0-based index)
        yati_idx: Optional[int] = None
        if yati_spec > 0:
            # Vṛtta fixed 1-based akṣara position
            yati_idx = yati_spec - 1
        elif yati_spec < 0 and dp_parts and idx < len(dp_parts) and dp_parts[idx] is not None:
            # Upajāti/Jāti gaṇa-based yati (e.g. -4 means 1st syllable of 4th gaṇa)
            target_g = abs(yati_spec) - 1
            if meter_name == "Kanda":
                # Kanda yati is only on even pādas (index 1, 3) at 4th gaṇa
                if idx % 2 == 1 and target_g < len(dp_parts[idx]):
                    yati_idx = sum(len(g[2]) for g in dp_parts[idx][:target_g])
            elif target_g < len(dp_parts[idx]):
                yati_idx = sum(len(g[2]) for g in dp_parts[idx][:target_g])

        yati_ok: Optional[bool] = None
        yati_detail = "N/A"
        if yati_idx is not None and 0 < yati_idx < len(ln.aksharas):
            ak_first = ln.aksharas[0]
            ak_yati = ln.aksharas[yati_idx]
            ok, msg = _check_yati_pair(ak_first, ak_yati)
            # Check prāsa-yati fallback for Upajātis (2nd syllable matches yati+1 syllable consonant)
            if not ok and not req_prasa and yati_idx + 1 < len(ln.aksharas) and len(ln.aksharas) > 1:
                c_p1 = ln.aksharas[1].base_consonant
                c_p2 = ln.aksharas[yati_idx + 1].base_consonant
                if c_p1 and c_p1 == c_p2:
                    ok = True
                    msg = f"Prāsa-Yati ({ln.aksharas[1].text} ↔ {ln.aksharas[yati_idx + 1].text})"

            yati_ok = ok
            yati_detail = f"Pos {yati_idx + 1}: {msg}"
            if ok:
                yati_passed += 1
            else:
                yati_failed += 1
                yati_details.append(f"Line {ln.line_num}: {yati_detail}")

        line_reports.append({
            "address": ln.address,
            "text": ln.normalized,
            "akshara_count": len(ln.aksharas),
            "matra_count": ln.matra_count,
            "weights": ln.weight_pattern,
            "ganas": gana_strs,
            "yati_pos": (yati_idx + 1) if yati_idx is not None else None,
            "yati_ok": yati_ok,
            "yati_detail": yati_detail,
        })

    # --- D. Prāsa (2nd Akṣara Consonant Match) Check ---
    second_consonants = []
    for ln in lines:
        if len(ln.aksharas) >= 2:
            c2 = ln.aksharas[1].base_consonant or ln.aksharas[1].text
            second_consonants.append(c2)

    if not req_prasa:
        prasa_status = "N/A (Upajāti)"
        prasa_detail = f"2nd-akṣara consonants: {', '.join(second_consonants)}"
    elif len(second_consonants) >= 2:
        # Normalize ర/ఱ equivalence check (note classical strictness)
        unique_c = set(second_consonants)
        if len(unique_c) == 1:
            prasa_status = "PASS"
            prasa_detail = f"Uniform prāsa-akṣara: '{second_consonants[0]}'"
        elif any(unique_c.issubset(g) for g in PRASA_EQUIV_GROUPS):
            prasa_status = "PASS"
            prasa_detail = f"Prāsa-maitri equivalence: {', '.join(second_consonants)}"
        else:
            top_c, top_cnt = Counter(second_consonants).most_common(1)[0]
            prasa_status = "VIOLATION"
            prasa_detail = f"Mismatch across pādas: {', '.join(second_consonants)} (dominant: '{top_c}')"
    else:
        prasa_status = "N/A"
        prasa_detail = "Insufficient lines for prāsa check"

    yati_status = (
        "N/A"
        if (yati_passed + yati_failed) == 0
        else ("PASS" if yati_failed == 0 else "VIOLATION")
    )

    return {
        "address": verse.address,
        "canto_num": verse.canto_num,
        "declared_meter": verse.declared_meter,
        "detected_meter": meter_name,
        "telugu_meter": tel_name,
        "category": cat,
        "confidence": round(conf, 3),
        "yati_summary": {
            "status": yati_status,
            "passed": yati_passed,
            "failed": yati_failed,
            "details": yati_details,
        },
        "prasa_summary": {
            "status": prasa_status,
            "consonants": second_consonants,
            "detail": prasa_detail,
        },
        "lines": line_reports,
    }


def _detect_alliteration_and_rhyme(doc: Document) -> Dict[str, Any]:
    """Detect Anuprāsa (alliteration), Antyaprāsa (end-rhyme), and rhyme patterns per verse."""
    anuprasa_hits = []
    rhyme_patterns = []

    for v in doc.verses:
        # 1. Anuprāsa per line (consonant density or repeated akṣara bigrams)
        for ln in v.lines:
            cons = [a.base_consonant for a in ln.aksharas if a.base_consonant]
            if len(cons) >= 6:
                c_counts = Counter(cons)
                top_c, top_n = c_counts.most_common(1)[0]
                if top_n >= 4 and (top_n / len(cons)) >= 0.25:
                    anuprasa_hits.append({
                        "address": ln.address,
                        "type": "Vṛttyanuprāsa (Consonant Alliteration)",
                        "sound": top_c,
                        "count": top_n,
                        "line": ln.normalized,
                    })

            # Chēkānuprāsa / Word-pair repetition within line (e.g. కరములు కరములు)
            words = [t.normalized for t in ln.tokens]
            for i in range(len(words) - 1):
                if words[i] == words[i + 1]:
                    anuprasa_hits.append({
                        "address": ln.address,
                        "type": "Chēkānuprāsa / Lāṭānuprāsa (Word Repetition)",
                        "sound": words[i],
                        "count": 2,
                        "line": ln.normalized,
                    })

        # 2. Antyaprāsa (end-rhyme scheme across lines of verse)
        if len(v.lines) >= 2:
            endings = []
            for ln in v.lines:
                if len(ln.aksharas) >= 2:
                    endings.append(ln.aksharas[-1].text)
                elif ln.aksharas:
                    endings.append(ln.aksharas[-1].text)
                else:
                    endings.append("")

            # Build rhyme scheme letters (A, B, C, D)
            label_map: Dict[str, str] = {}
            scheme = []
            next_ch = ord("A")
            for end in endings:
                # Match on final akṣara or final vowel+consonant
                key = end[-2:] if len(end) >= 2 else end
                if key not in label_map:
                    label_map[key] = chr(next_ch)
                    next_ch += 1
                scheme.append(label_map[key])

            scheme_str = "".join(scheme)
            has_antyaprasa = len(set(scheme)) < len(scheme)
            if has_antyaprasa:
                rhyme_patterns.append({
                    "address": v.address,
                    "scheme": scheme_str,
                    "endings": endings,
                    "type": "Antyaprāsa (End Rhyme)",
                })

    return {
        "anuprasa": anuprasa_hits[:80],
        "antyaprasa": rhyme_patterns[:80],
    }


def analyze_prosody(doc: Document) -> Dict[str, Any]:
    """Run Module 7: Complete Classical Telugu Chandassu & Poetics analysis."""
    verse_scans = [_classify_verse_meter(v) for v in doc.verses]

    meter_counts: Counter = Counter()
    canto_meters: Dict[int, Counter] = defaultdict(Counter)
    yati_pass_total = 0
    yati_fail_total = 0
    prasa_pass_total = 0
    prasa_fail_total = 0
    pada_lengths: Counter = Counter()
    caesura_positions: Counter = Counter()

    timeline = []
    for vs in verse_scans:
        m = vs["detected_meter"]
        meter_counts[m] += 1
        canto_meters[vs["canto_num"]][m] += 1
        yati_pass_total += vs["yati_summary"]["passed"]
        yati_fail_total += vs["yati_summary"]["failed"]
        if vs["prasa_summary"]["status"] == "PASS":
            prasa_pass_total += 1
        elif vs["prasa_summary"]["status"] == "VIOLATION":
            prasa_fail_total += 1

        for ln in vs["lines"]:
            pada_lengths[ln["akshara_count"]] += 1
            if ln.get("yati_pos"):
                caesura_positions[ln["yati_pos"]] += 1

        timeline.append({
            "address": vs["address"],
            "canto_num": vs["canto_num"],
            "meter": m,
            "telugu_meter": vs["telugu_meter"],
            "confidence": vs["confidence"],
            "yati_status": vs["yati_summary"]["status"],
            "prasa_status": vs["prasa_summary"]["status"],
        })

    per_canto_stats = []
    for canto in doc.cantos:
        cm = canto_meters[canto.canto_num]
        total_v = sum(cm.values()) or 1
        dominant = cm.most_common(1)[0][0] if cm else "None"
        per_canto_stats.append({
            "canto_num": canto.canto_num,
            "title": canto.title,
            "verse_count": sum(cm.values()),
            "dominant_meter": dominant,
            "meters": [
                {"meter": k, "count": v, "pct": round(100.0 * v / total_v, 1)}
                for k, v in cm.most_common()
            ],
        })

    poetics = _detect_alliteration_and_rhyme(doc)

    return {
        "summary": {
            "total_verses": len(verse_scans),
            "unique_meters": len(meter_counts),
            "kb_total_meters": len(load_chandassu_kb().get("meters", [])),
            "dominant_meter": meter_counts.most_common(1)[0][0] if meter_counts else "None",
            "yati_passed": yati_pass_total,
            "yati_violations": yati_fail_total,
            "yati_compliance_pct": round(
                100.0 * yati_pass_total / max(1, yati_pass_total + yati_fail_total), 1
            ),
            "prasa_passed": prasa_pass_total,
            "prasa_violations": prasa_fail_total,
            "prasa_compliance_pct": round(
                100.0 * prasa_pass_total / max(1, prasa_pass_total + prasa_fail_total), 1
            ),
        },
        "meter_distribution": [
            {
                "meter": k,
                "count": v,
                "pct": round(100.0 * v / max(1, len(verse_scans)), 1),
            }
            for k, v in meter_counts.most_common()
        ],
        "per_canto_meters": per_canto_stats,
        "meter_timeline": timeline,
        "pada_length_profile": sorted(pada_lengths.items()),
        "caesura_profile": sorted(caesura_positions.items()),
        "anuprasa": poetics["anuprasa"],
        "antyaprasa": poetics["antyaprasa"],
        "verse_scans": verse_scans,
    }
