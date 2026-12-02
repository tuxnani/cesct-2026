"""Classical Telugu Chandas (ఛందస్సు) scansion & meter ID powered by the 381-meter Chandamu KB."""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

from utils.paths import resource_path

VIRAMA = "\u0C4D"
SUNNA = "\u0C02"
VISARGA = "\u0C03"
ARASUNNA = "\u0C01"
COMBINING_CANDRABINDU = "\u0C00"

SHORT_INDEP = {"అ", "ఇ", "ఉ", "ఋ", "ఌ", "ఎ", "ఒ"}
LONG_INDEP = {"ఆ", "ఈ", "ఊ", "ౠ", "ౡ", "ఏ", "ఐ", "ఓ", "ఔ"}
INDEP_VOWELS = SHORT_INDEP | LONG_INDEP

SHORT_MATRAS = {"ి", "ు", "ృ", "ె", "ొ", "\u0C62"}
LONG_MATRAS = {"ా", "ీ", "ూ", "ౄ", "ే", "ై", "ో", "ౌ", "\u0C63"}
ALL_MATRAS = SHORT_MATRAS | LONG_MATRAS

CONSONANTS = set("కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరఱలళఴవశషసహౘౙౚ")

# Core popular meters shown first in UI dropdown (all 381 meters are searchable & auto-detected!)
METER_OPTIONS_TE: List[str] = [
    "స్వయంచాలక గుర్తింపు",
    "ఉత్పలమాల",
    "చంపకమాల",
    "శార్దూలం",
    "మత్తేభం",
    "కందం",
    "తేటగీతి",
    "ఆటవెలది",
    "సీసం-పూర్వభాగము",
    "ద్విపద",
    "మంజరీ ద్విపద",
    "మహాక్కర",
    "మధ్యాక్కర",
    "మధురాక్కర",
    "తరువోజ",
    "ఉత్సాహము",
    "ముత్యాలసరము",
    "హంసగతి రగడ",
    "స్రగ్ధర",
    "మత్తకోకిల",
    "మాలిని",
    "వసంతతిలకము",
    "భుజంగప్రయాతము",
]

# Aliases mapping UI short names to KB canonical names
_METER_NAME_ALIASES: Dict[str, str] = {
    "శార్దూలం": "శార్దూలవిక్రీడితము",
    "శార్దూలవిక్రీడితము": "శార్దూలం",
    "మత్తేభం": "మత్తేభవిక్రీడితము",
    "మత్తేభవిక్రీడితము": "మత్తేభం",
    "చంపకమాల": "చంపకమాల (సరసీ)",
    "చంపకమాల (సరసీ)": "చంపకమాల",
    "కందము": "కందం",
    "సీసము": "సీసం-పూర్వభాగము",
}

VRITTA_SPECS: Dict[str, Dict[str, Any]] = {
    "ఉత్పలమాల": {
        "formula": "భ-ర-న-భ-భ-ర-వ",
        "pattern": "UIIUIUIIIUIIUIIUIUIU",
        "syllables": 20,
        "yati_pos": 10,
        "description": "వృత్త పద్యము — 4 పాదములు, పాదమునకు 20 అక్షరములు, గణములు: భ-ర-న-భ-భ-ర-వ, యతి: 10వ అక్షరము, ప్రాస నియమము కలదు.",
    },
    "చంపకమాల": {
        "formula": "న-జ-భ-జ-జ-జ-ర",
        "pattern": "IIIIUIUIIIUIIUIIUIUIU",
        "syllables": 21,
        "yati_pos": 11,
        "description": "వృత్త పద్యము — 4 పాదములు, పాదమునకు 21 అక్షరములు, గణములు: న-జ-భ-జ-జ-జ-ర, యతి: 11వ అక్షరము, ప్రాస నియమము కలదు.",
    },
    "శార్దూలం": {
        "formula": "మ-స-జ-స-త-త-గ",
        "pattern": "UUUIIUIUIIIUUUIUUIU",
        "syllables": 19,
        "yati_pos": 13,
        "description": "వృత్త పద్యము — 4 పాదములు, పాదమునకు 19 అక్షరములు, గణములు: మ-స-జ-స-త-త-గ, యతి: 13వ అక్షరము, ప్రాస నియమము కలదు.",
    },
    "మత్తేభం": {
        "formula": "స-భ-ర-న-మ-య-వ",
        "pattern": "IIUUIIUIUIIIUUUIUUIU",
        "syllables": 20,
        "yati_pos": 14,
        "description": "వృత్త పద్యము — 4 పాదములు, పాదమునకు 20 అక్షరములు, గణములు: స-భ-ర-న-మ-య-వ, యతి: 14వ అక్షరము, ప్రాస నియమము కలదు.",
    },
}

UPAJATI_DESCRIPTIONS: Dict[str, str] = {
    "కందం": "జాతి పద్యము — 4 పాదములు; బేసి పాదములలో 3 చతుర్మాత్రా గణములు (12 మాత్రలు), సరి పాదములలో 5 చతుర్మాత్రా గణములు (20 మాత్రలు); ప్రాస నియమము కలదు.",
    "తేటగీతి": "ఉపజాతి పద్యము — 4 పాదములు; ప్రతి పాదమునకు 1 సూర్య + 2 ఇంద్ర + 2 సూర్య గణములు; యతి: 4వ గణము మొదటి అక్షరము (లేదా ప్రాసయతి).",
    "ఆటవెలది": "ఉపజాతి పద్యము — 4 పాదములు; 1, 3 పాదములలో 3 సూర్య + 2 ఇంద్ర గణములు; 2, 4 పాదములలో 5 సూర్య గణములు; యతి: 4వ గణము మొదటి అక్షరము.",
    "మహాక్కర": "అక్కర (జాతి) — 4 పాదములు; ప్రతి పాదమునకు 1 సూర్య + 5 ఇంద్ర + 1 చంద్ర గణములు; యతి 5వ గణము.",
    "మధ్యాక్కర": "అక్కర (జాతి) — 4 పాదములు; ప్రతి పాదమునకు 2 ఇంద్ర + 1 సూర్య + 2 ఇంద్ర + 1 సూర్య గణములు; యతి 4వ గణము.",
    "ద్విపద": "జాతి పద్యము — 2 పాదములు; ప్రతి పాదమునకు 3 ఇంద్ర + 1 సూర్య గణములు; యతి 3వ గణము; ప్రాస నియమము కలదు.",
    "సీసం-పూర్వభాగము": "ఉపజాతి పద్యము — 4 పెద్ద పాదములు (లేదా 8 అర్ధపాదములు); ప్రతి పాదమునకు 6 ఇంద్ర + 2 సూర్య గణములు.",
}

_VOWEL_NORM = {
    "అ": "అ", "ఆ": "ఆ", "ా": "ఆ", "ఇ": "ఇ", "ి": "ఇ", "ఈ": "ఈ", "ీ": "ఈ",
    "ఉ": "ఉ", "ు": "ఉ", "ఊ": "ఊ", "ూ": "ఊ", "ఋ": "ఋ", "ృ": "ఋ", "ౠ": "ౠ", "ౄ": "ౠ",
    "ఎ": "ఎ", "ె": "ఎ", "ఏ": "ఏ", "ే": "ఏ", "ఐ": "ఐ", "ై": "ఐ",
    "ఒ": "ఒ", "ొ": "ఒ", "ఓ": "ఓ", "ో": "ఓ", "ఔ": "ఔ", "ౌ": "ఔ",
}

_TOKEN_CLEAN_RE = re.compile(r"^[\s,.;:!?\"'()\-–—‘’“”|।॥\d౦-౯]+|[\s,.;:!?\"'()\-–—‘’“”|।॥\d౦-౯]+$")
_METER_TAG_PREFIX = re.compile(r"^\s*(?:ఉ|చ|శా|మ|కం|ఆ\.వె|తే\.గీ|సీ|ద్వి|వ)\.\s*[\d౦-౯]*\.?\s*")

# Priority boost for most canonical Telugu meters when ties occur
_POPULAR_METER_BOOST = {
    "ఉత్పలమాల": 0.04, "చంపకమాల": 0.04, "శార్దూలవిక్రీడితము": 0.04, "శార్దూలం": 0.04,
    "మత్తేభవిక్రీడితము": 0.04, "మత్తేభం": 0.04, "కందం": 0.04, "ఆటవెలది": 0.04,
    "తేటగీతి": 0.04, "సీసం-పూర్వభాగము": 0.03, "సీసం2-పూర్వభాగము": 0.03, "ద్విపద": 0.03,
    "మహాక్కర": 0.03, "మధ్యాక్కర": 0.03, "మధురాక్కర": 0.03, "తరువోజ": 0.03,
    "ఉత్సాహము": 0.03, "ముత్యాలసరము": 0.03, "స్రగ్ధర": 0.03, "మత్తకోకిల": 0.03,
}


@lru_cache(maxsize=1)
def load_chandassu_kb() -> Dict[str, Any]:
    """Load the permanent 381-meter Chandassu Knowledge Base (works in dev & frozen .exe)."""
    kb_path = resource_path("nlp", "chandassu_kb.json")
    if kb_path.exists():
        return json.loads(kb_path.read_text(encoding="utf-8"))
    return {
        "ganas": {
            "akshara": {"IUU": "య", "UUU": "మ", "UUI": "త", "UIU": "ర", "IUI": "జ", "UII": "భ", "III": "న", "IIU": "స", "I": "ల", "U": "గ", "IU": "వ", "UI": "హ", "UU": "గగ", "II": "లల"},
            "surya": {"III": "న", "UI": "హ"},
            "indra": {"IIII": "నల", "IIIU": "నగ", "IIUI": "సల", "UII": "భ", "UIU": "ర", "UUI": "త"},
            "chandra": {"UIII": "భల", "UIIU": "భగురు", "UIUI": "రల", "UIUU": "రగురు", "UUII": "తల", "UUIU": "తగ", "UUUI": "మలఘు", "IIIII": "నలల", "IIIIU": "నవ", "IIIUI": "నహ", "IIIUU": "నగగ", "IIUII": "సలల", "IIUIU": "సవ", "IIUUI": "సహ"},
            "sub_ganas": {"L5": {"IIIII": "నలల"}, "LS": {"III": "న"}},
            "matra": {"4": [{"pattern": "UU", "name": "గగ"}, {"pattern": "UII", "name": "భ"}, {"pattern": "IUI", "name": "జ"}, {"pattern": "IIU", "name": "స"}, {"pattern": "IIII", "name": "నల"}]},
        },
        "yati_prasa_rules": {
            "yati_vowel_groups": [["అ", "ఆ", "ఐ", "ఔ"], ["ఇ", "ఈ", "ఋ", "ౠ", "ఎ", "ఏ"], ["ఉ", "ఊ", "ఒ", "ఓ"]],
            "yati_consonant_groups": [["క", "ఖ", "గ", "ఘ"], ["చ", "ఛ", "జ", "ఝ", "శ", "ష", "స"], ["ట", "ఠ", "డ", "ఢ"], ["త", "థ", "ద", "ధ"], ["ప", "ఫ", "బ", "భ", "వ"], ["య", "హ"], ["ర", "ఱ"], ["ల", "ళ"], ["న", "ణ"]],
            "prasa_equivalence_groups": [["ఱ", "ర"], ["న", "ణ"], ["స", "ష", "శ"], ["ల", "ళ"]],
        },
        "meters": [],
    }


def get_all_meter_catalog() -> List[Dict[str, Any]]:
    """Return all 381 meters from the Chandassu Knowledge Base."""
    return load_chandassu_kb().get("meters", [])


@dataclass
class AksharaUnit:
    text: str
    weight: str
    matras: int
    base_consonant: str
    vowel: str
    reason_te: str


@dataclass
class PoemWordCoord:
    stanza_num: int
    line_num: int
    word_in_line: int
    global_index: int
    word: str


def tokenize_poem_with_coords(raw_text: str) -> Tuple[List[str], List[PoemWordCoord]]:
    """Strip punctuation & verse tags while preserving stanza, line (పాదం), and word coordinates."""
    text = unicodedata.normalize("NFC", raw_text).replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\|\|\s*[\d౦-౯]+\s*\|\|", "", text)
    text = re.sub(r"[|।॥~_`^*#]+", " ", text)

    clean_lines: List[str] = []
    coords: List[PoemWordCoord] = []
    stanza_num = 1
    global_idx = 0
    line_num = 0

    for raw_ln in text.split("\n"):
        stripped = raw_ln.strip()
        if not stripped:
            if clean_lines:
                stanza_num += 1
            continue
        stripped = _METER_TAG_PREFIX.sub("", stripped).strip()
        if not stripped or re.fullmatch(r"[\d౦-౯.\-()]+", stripped):
            continue

        words_in_ln: List[str] = []
        w_idx = 0
        for raw_w in stripped.split():
            cw = _TOKEN_CLEAN_RE.sub("", raw_w)
            if not cw:
                continue
            w_idx += 1
            global_idx += 1
            words_in_ln.append(cw)
            coords.append(PoemWordCoord(stanza_num, line_num + 1, w_idx, global_idx, cw))
        if words_in_ln:
            line_num += 1
            clean_lines.append(" ".join(words_in_ln))

    return clean_lines, coords


def segment_aksharas(line_text: str) -> List[AksharaUnit]:
    """Segment a Telugu poetic line into akṣaras with Laghu ('I') / Guru ('U') prosodic weights."""
    text = unicodedata.normalize("NFC", line_text)
    raw_units: List[Dict[str, Any]] = []
    n = len(text)
    i = 0

    while i < n:
        ch = text[i]
        if ch not in INDEP_VOWELS and ch not in CONSONANTS:
            i += 1
            continue

        start = i
        cons_list: List[str] = []
        vowel = ""
        is_long = False
        has_sunna = False
        has_visarga = False
        is_pollu = False

        if ch in INDEP_VOWELS:
            vowel = ch
            is_long = ch in LONG_INDEP
            i += 1
        elif ch in CONSONANTS:
            cons_list.append(ch)
            i += 1
            while i < n and text[i] == VIRAMA:
                if i + 1 < n and text[i + 1] in CONSONANTS:
                    cons_list.append(text[i + 1])
                    i += 2
                else:
                    is_pollu = True
                    i += 1
                    break
            if not is_pollu:
                if i < n and text[i] in ALL_MATRAS:
                    vowel = text[i]
                    is_long = vowel in LONG_MATRAS
                    i += 1
                else:
                    vowel = "అ"

        while i < n and text[i] in (SUNNA, VISARGA, ARASUNNA, COMBINING_CANDRABINDU):
            if text[i] == SUNNA:
                has_sunna = True
            elif text[i] == VISARGA:
                has_visarga = True
            i += 1

        seg = text[start:i]
        if is_pollu and raw_units:
            raw_units[-1]["text"] += seg
            raw_units[-1]["has_pollu"] = True
            continue

        raw_units.append({
            "text": seg,
            "base_c": cons_list[0] if cons_list else "",
            "vowel": vowel,
            "is_long": is_long,
            "is_conjunct": len(cons_list) > 1,
            "has_sunna": has_sunna,
            "has_visarga": has_visarga,
            "has_pollu": is_pollu,
        })

    out: List[AksharaUnit] = []
    for idx, u in enumerate(raw_units):
        reasons: List[str] = []
        if u["is_long"]:
            reasons.append("దీర్ఘ అచ్చు")
        if u["has_sunna"]:
            reasons.append("పూర్ణానుస్వారం (ం)")
        if u["has_visarga"]:
            reasons.append("విసర్గ (ః)")
        if u["has_pollu"]:
            reasons.append("పొల్లు హల్లు")
        if idx + 1 < len(raw_units) and raw_units[idx + 1]["is_conjunct"]:
            reasons.append("సంయుక్తాక్షర పూర్వం")

        if reasons:
            out.append(AksharaUnit(u["text"], "U", 2, u["base_c"], u["vowel"], "గురువు: " + ", ".join(reasons)))
        else:
            out.append(AksharaUnit(u["text"], "I", 1, u["base_c"], u["vowel"], "లఘువు (హ్రస్వ అచ్చు)"))
    return out


def _get_slot_dict(slot: Any, ganas_kb: Dict[str, Any]) -> Dict[str, str]:
    """Resolve a gaṇa slot ('S','I','C','U','L','L5','LS' or integer mātrā weight 2..7) to {pattern: name}."""
    if isinstance(slot, int):
        entries = ganas_kb.get("matra", {}).get(str(slot), [])
        return {e["pattern"]: e["name"] for e in entries}
    if slot == "S":
        return ganas_kb.get("surya", {})
    if slot == "I":
        return ganas_kb.get("indra", {})
    if slot == "C":
        return ganas_kb.get("chandra", {})
    if slot == "U":
        return {"U": "గ"}
    if slot == "L":
        return {"I": "ల"}
    if slot in ("L5", "LS"):
        return ganas_kb.get("sub_ganas", {}).get(slot, {})
    return {}


def _partition_ganas(weights: str, slots: List[Any], ganas_kb: Dict[str, Any]) -> Optional[List[Tuple[str, str]]]:
    """Exact DP partition into Sūrya, Indra, Candra, Mātrā (2..7), or Sub-category gaṇas."""
    n, m = len(weights), len(slots)
    memo: Dict[Tuple[int, int], Optional[List[Tuple[str, str]]]] = {}
    slot_dicts = [_get_slot_dict(s, ganas_kb) for s in slots]

    def solve(pos: int, idx: int) -> Optional[List[Tuple[str, str]]]:
        if idx == m:
            return [] if pos == n else None
        key = (pos, idx)
        if key in memo:
            return memo[key]
        gm = slot_dicts[idx]
        if not gm:
            memo[key] = None
            return None
        is_last = idx == m - 1
        max_len = max(len(k) for k in gm)
        min_len = min(len(k) for k in gm)
        for length in range(max_len, min_len - 1, -1):
            if pos + length <= n:
                sub = weights[pos : pos + length]
                cands = [sub]
                if is_last and pos + length == n and sub.endswith("I"):
                    cands.append(sub[:-1] + "U")
                for cs in cands:
                    if cs in gm:
                        rest = solve(pos + length, idx + 1)
                        if rest is not None:
                            res = [(gm[cs], sub)] + rest
                            memo[key] = res
                            return res
        memo[key] = None
        return None

    return solve(0, 0)


def _vritta_score(weights: str, target: str) -> float:
    if not weights or not target or abs(len(weights) - len(target)) > 3:
        return 0.0
    hits = 0
    for i in range(min(len(weights), len(target))):
        if weights[i] == target[i] or (i == len(target) - 1 and target[i] == "U"):
            hits += 1
    return hits / max(len(weights), len(target))


def _check_yati_kb(ak1: AksharaUnit, ak2: AksharaUnit, yp_rules: Dict[str, Any]) -> bool:
    """Check Classical Telugu Yati-Maitri using all 18 consonant & 3 vowel Appakavīyam groups from Chandamu."""
    v1 = _VOWEL_NORM.get(ak1.vowel, ak1.vowel)
    v2 = _VOWEL_NORM.get(ak2.vowel, ak2.vowel)
    c1, c2 = ak1.base_consonant, ak2.base_consonant

    v_groups = [set(g) for g in yp_rules.get("yati_vowel_groups", [])]
    c_groups = [set(g) for g in yp_rules.get("yati_consonant_groups", [])]

    v_ok = any(v1 in g and v2 in g for g in v_groups)
    if (not c1 and v1 in {"అ", "ఆ", "ఐ", "ఔ"} and c2 in {"య", "హ"}) or (
        not c2 and v2 in {"అ", "ఆ", "ఐ", "ఔ"} and c1 in {"య", "హ"}
    ):
        return True
    if not c1 and not c2:
        return v_ok
    c_ok = (c1 == c2 and bool(c1)) or any(c1 in g and c2 in g for g in c_groups)
    return c_ok or (v_ok and (not c1 or not c2))


def _prasa_equivalent(c_list: List[str], yp_rules: Dict[str, Any]) -> Tuple[bool, str]:
    """Check dvitīyākṣara prāsa with exact & Chandamu Prāsa-Maitri equivalence groups."""
    if len(set(c_list)) == 1:
        return True, f"ప్రాసాక్షరము: '{c_list[0]}'"
    eq_groups = [set(g) for g in yp_rules.get("prasa_equivalence_groups", [])]
    u_set = set(c_list)
    for g in eq_groups:
        if u_set.issubset(g):
            return True, f"ప్రాసమైత్రి ({', '.join(c_list)})"
    return False, "ద్వితీయాక్షర భేదము: " + ", ".join(c_list)


def _trisyllable_ganas(weights: str, akshara_map: Dict[str, str]) -> List[str]:
    out = []
    for i in range(0, len(weights), 3):
        chunk = weights[i : i + 3]
        name = akshara_map.get(chunk, chunk)
        out.append(f"{name}({chunk})")
    return out


def _display_meter_name(kb_name: str) -> str:
    """Keep canonical short Telugu names for the core 7 meters for consistent UI & tests."""
    if kb_name == "శార్దూలవిక్రీడితము":
        return "శార్దూలం"
    if kb_name == "మత్తేభవిక్రీడితము":
        return "మత్తేభం"
    if kb_name.startswith("చంపకమాల"):
        return "చంపకమాల"
    return kb_name


def analyze_poem_chandas(raw_text: str, selected_meter: str = "స్వయంచాలక గుర్తింపు") -> Dict[str, Any]:
    """Scan a Classical Telugu poem against ALL 381 meters in the Chandamu Knowledge Base."""
    kb = load_chandassu_kb()
    ganas_kb = kb["ganas"]
    yp_rules = kb["yati_prasa_rules"]
    all_meters = kb.get("meters", [])

    lines, _ = tokenize_poem_with_coords(raw_text)
    if not lines:
        return {
            "meter": "గుర్తించబడలేదు",
            "confidence": 0.0,
            "formula": "",
            "prasa_status": "వర్తించదు",
            "prasa_detail": "",
            "yati_summary": "వర్తించదు",
            "lines": [],
        }

    line_aks = [segment_aksharas(ln) for ln in lines]
    line_weights = ["".join(a.weight for a in aks) for aks in line_aks]
    line_matras = [sum(a.matras for a in aks) for aks in line_aks]
    avg_syl = sum(len(w) for w in line_weights) / len(line_weights)
    n_lines = len(lines)

    # Filter target meters if user explicitly chose one
    target_names = set()
    if selected_meter and selected_meter != "స్వయంచాలక గుర్తింపు":
        target_names.add(selected_meter)
        if selected_meter in _METER_NAME_ALIASES:
            target_names.add(_METER_NAME_ALIASES[selected_meter])

    best_cand: Optional[Tuple[float, float, Dict[str, Any], Optional[List[Any]]]] = None

    for m in all_meters:
        if target_names:
            base_m_name = m["name"].split("(")[0].strip()
            m_aliases = set(m.get("aliases") or [])
            if (
                m["name"] not in target_names
                and base_m_name not in target_names
                and m.get("alias") not in target_names
                and not (m_aliases & target_names)
            ):
                continue

        rtype = m["rule_type"]
        m_lines = m.get("lines", 4)
        # Fast line-count compatibility filter (allow single-line or partial-stanza testing for Vṛttas)
        if not target_names:
            if rtype == "name" and m.get("subtype_code") == 13:
                # Daṇḍakamu requires long line (>= 27 syl)
                if max(len(w) for w in line_weights) < 27:
                    continue
            elif rtype in ("type", "weight", "subType"):
                if m_lines > 0 and n_lines != m_lines and not (m_lines == 2 and n_lines % 2 == 0):
                    continue

        score = 0.0
        dp_parts: Optional[List[Any]] = None

        if rtype == "name" and m.get("canonical_patterns"):
            pats = m["canonical_patterns"]
            # Fast syllable-length pre-filter
            if not target_names and len(pats) == 1 and abs(avg_syl - len(pats[0])) > 3.0:
                continue
            sc_list = []
            for idx, w in enumerate(line_weights):
                pat = pats[idx % len(pats)]
                sc_list.append(_vritta_score(w, pat))
            score = sum(sc_list) / len(sc_list)
        elif rtype in ("type", "weight", "subType") and m.get("rules"):
            rules = m["rules"]
            dp_parts = []
            hits = 0.0
            for idx, (w, mat) in enumerate(zip(line_weights, line_matras)):
                slots = rules[idx % len(rules)]
                # Fast mātrā range check for weight rules
                if rtype == "weight":
                    exp_m = sum(slots)
                    if abs(mat - exp_m) > 3:
                        dp_parts.append(None)
                        continue
                part = _partition_ganas(w, slots, ganas_kb)
                dp_parts.append(part)
                if part is not None:
                    hits += 1.0
                elif rtype == "weight" and abs(mat - sum(slots)) <= 2:
                    hits += 0.65
            score = hits / n_lines

        if score < 0.60 and not target_names:
            continue

        boost = _POPULAR_METER_BOOST.get(m["name"], 0.0) + (0.015 if m.get("frequent") else 0.0)
        if n_lines == m_lines:
            boost += 0.02
        rank_score = score + boost

        if best_cand is None or rank_score > best_cand[0]:
            best_cand = (rank_score, min(1.0, score), m, dp_parts)

    if best_cand is not None:
        _, conf, chosen_m, dp_parts = best_cand
        meter_name = _display_meter_name(chosen_m["name"])
        formula = (
            "-".join(chosen_m["rules"][0])
            if chosen_m["rule_type"] == "name" and chosen_m["rules"]
            else (chosen_m.get("rule_text") or chosen_m["padyam_subtype"])
        )
        req_prasa = bool(chosen_m.get("prasa"))
        prasa_yati_ok = bool(chosen_m.get("prasa_yati"))
        yati_mode = chosen_m.get("yati_mode", "char")
        yati_arr = chosen_m.get("yati", [])
        subtype_te = chosen_m.get("padyam_subtype", "")
    else:
        meter_name = selected_meter if (selected_meter and selected_meter != "స్వయంచాలక గుర్తింపు") else "అనిర్దిష్ట ఛందస్సు / ప్రబంధ పాదము"
        conf = 0.5
        dp_parts = None
        formula = ""
        req_prasa = False
        prasa_yati_ok = False
        yati_mode = "char"
        yati_arr = []
        subtype_te = ""

    # Line-by-line gaṇas & Yati audit
    akshara_map = ganas_kb.get("akshara", {})
    line_reports = []
    y_pass, y_fail = 0, 0
    for idx, (ln_text, aks, w_str) in enumerate(zip(lines, line_aks, line_weights)):
        if dp_parts and idx < len(dp_parts) and dp_parts[idx]:
            ganas = [f"{g}({gw})" for g, gw in dp_parts[idx]]
        else:
            ganas = _trisyllable_ganas(w_str, akshara_map)

        # Resolve yati positions for this line
        y_positions: List[int] = []
        if yati_arr:
            raw_y = yati_arr[idx] if idx < len(yati_arr) else (yati_arr[0] if len(yati_arr) == 1 else [])
            for yp_val in raw_y:
                if yati_mode == "char":
                    y_positions.append(int(yp_val) - 1)
                elif dp_parts and idx < len(dp_parts) and dp_parts[idx]:
                    g_idx = int(yp_val) - 1
                    if 0 <= g_idx < len(dp_parts[idx]):
                        y_positions.append(sum(len(g[1]) for g in dp_parts[idx][:g_idx]))

        y_msgs = []
        for y_idx in y_positions:
            if 0 < y_idx < len(aks):
                ok = _check_yati_kb(aks[0], aks[y_idx], yp_rules)
                if not ok and prasa_yati_ok and y_idx + 1 < len(aks) and len(aks) > 1:
                    p_ok, _ = _prasa_equivalent([aks[1].base_consonant or aks[1].text, aks[y_idx + 1].base_consonant or aks[y_idx + 1].text], yp_rules)
                    if p_ok:
                        ok = True
                if ok:
                    y_pass += 1
                    y_msgs.append(f"సరిపోయినది ({aks[0].text} ↔ {aks[y_idx].text}, {y_idx + 1}వ అక్షరం)")
                else:
                    y_fail += 1
                    y_msgs.append(f"యతి భంగము ({aks[0].text} ≠ {aks[y_idx].text}, {y_idx + 1}వ అక్షరం)")

        line_reports.append({
            "line_num": idx + 1,
            "text": ln_text,
            "aksharas": [
                {"text": a.text, "weight": a.weight, "matras": a.matras, "reason": a.reason_te}
                for a in aks
            ],
            "akshara_count": len(aks),
            "matra_count": sum(a.matras for a in aks),
            "weight_pattern": w_str,
            "ganas": ganas,
            "yati_status": " ; ".join(y_msgs) if y_msgs else "వర్తించదు",
        })

    # Prāsa audit using Chandamu's 26 equivalence groups
    c2_list = [aks[1].base_consonant or aks[1].text for aks in line_aks if len(aks) >= 2]
    if not req_prasa:
        prasa_status = "ఉపజాతి (ప్రాస ఐచ్ఛికం)"
        prasa_detail = "ద్వితీయాక్షరములు: " + ", ".join(c2_list)
    elif len(c2_list) >= 2:
        p_ok, p_det = _prasa_equivalent(c2_list, yp_rules)
        prasa_status = "సరిపోయినది" if p_ok else "ప్రాస భంగము"
        prasa_detail = p_det
    else:
        prasa_status = "వర్తించదు"
        prasa_detail = ""

    yati_summary = (
        "వర్తించదు"
        if (y_pass + y_fail) == 0
        else (f"సరిపోయినది ({y_pass}/{y_pass + y_fail})" if y_fail == 0 else f"యతి భంగములు: {y_fail}/{y_pass + y_fail}")
    )

    return {
        "meter": meter_name,
        "subtype": subtype_te,
        "confidence": round(conf, 2),
        "formula": formula,
        "prasa_status": prasa_status,
        "prasa_detail": prasa_detail,
        "yati_summary": yati_summary,
        "lines": line_reports,
        "kb_meter_count": len(all_meters),
    }
