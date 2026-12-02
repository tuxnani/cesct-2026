"""Module 5: Morphology and syntax (inflection tables, Telugu/Sanskrit sandhi splitting, samāsa decomposition, POS tagging, verb inventory, kāraka, SOV dependency parsing)."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

from .lexicons import (
    AMBIGUOUS_ALIASES,
    COMMON_VERB_STEMS,
    ENTITY_ALIASES,
    FUNCTION_WORD_CLASSES,
    FUNCTION_WORDS,
    POSTPOSITION_RELATORS,
    SAMASA_HEADS,
    SAMASA_PREFIXES,
    UPAMA_MARKERS,
    VERB_SUFFIXES,
    VIBHAKTI_SUFFIXES,
    VOCATIVE_PARTICLES,
)
from .models import Document, Line, Token

# Flatten known proper noun stems for POS tagging, excluding ambiguous common nouns
_NON_PROPN_COMMON_WORDS = set(AMBIGUOUS_ALIASES.keys()) | {
    "స్వర్గ", "నరక", "అగ్ని", "వాయు", "పవన", "సూర్య", "చంద్ర", "అనల", "రవి", "శశి",
    "ఇందు", "సోమ", "తరణి", "నల", "భూలోక", "పాతాళ", "వెన్నదొంగ", "సుందరుడు",
}
_PROPN_STEMS = set()
for _ent_data in ENTITY_ALIASES.values():
    for _al in _ent_data["aliases"]:  # type: ignore[index]
        if _al not in _NON_PROPN_COMMON_WORDS:
            _PROPN_STEMS.add(_al)

# Precompute verb stem bases (exact stems + final-matra-stripped stems) for safe disambiguation
_VERB_STEM_BASES = set(COMMON_VERB_STEMS)
for _vs in COMMON_VERB_STEMS:
    if len(_vs) >= 3 and _vs[-1] in ("ు", "ి", "ె", "ా"):
        _VERB_STEM_BASES.add(_vs[:-1])
    if len(_vs) >= 4 and _vs.endswith(("చు", "యు", "వు", "ను", "డు", "గు", "కు")):
        _VERB_STEM_BASES.add(_vs[:-2])

# Suffixes in VERB_SUFFIXES that also occur as common nominal endings (-ుడు, -మును, -దము, -డు, -రు, etc.)
# and therefore require a confirmed verb stem match before tagging as VERB.
_AMBIGUOUS_VERB_SUFFIXES = {
    "డు", "దు", "రు", "ని", "న్", "ి", "క", "గల",
    "ుడు", "ును", "ునే", "ుము", "దము", "ెగ", "అక",
}

_PRONOUN_ALL = (
    FUNCTION_WORD_CLASSES["pronoun_1st"]
    | FUNCTION_WORD_CLASSES["pronoun_2nd"]
    | FUNCTION_WORD_CLASSES["pronoun_3rd"]
    | FUNCTION_WORD_CLASSES["reflexive"]
    | FUNCTION_WORD_CLASSES["interrogative"]
)
_GENITIVE_PRONOUNS = {"నా", "నీ", "తన", "మా", "మీ", "వారి", "వీరి", "వాని", "దాని", "దీని", "తమ"}
_SCONJ_WORDS = {"అని", "అనగా", "అయినను", "ఐనను", "అయినచో", "అయ్యెనేని", "కానిచో"}
_ADV_WORDS = {
    "ఎప్పుడు", "అప్పుడు", "ఇప్పుడు", "ఎపుడు", "అపుడు", "ఇపుడు",
    "ఇట్లు", "అట్లు", "ఎట్లు", "అక్కడ", "ఇక్కడ", "ఎక్కడ",
    "మఱల", "మరల", "ఇక", "ఇంక", "ఇంకా", "అంతట", "ఇంతట",
}

# Known high-precision Telugu & Sanskrit sandhi patterns for rule-based splitting
_SARALA_MAP = {"గ": "క", "జ": "చ", "డ": "ట", "ద": "త", "బ": "ప"}

_KNOWN_SANDHI_SPLITS: Dict[str, Tuple[List[str], str]] = {
    "విశ్వదాభిరామ": (["విశ్వద", "అభిరామ"], "Savarṇadīrgha Sandhi (అ + అ → ఆ)"),
    "అనగననగ": (["అనగన్", "అనగ"], "Āmrēḍita / Druta Sandhi"),
    "నెప్పుడు": (["న్", "ఎప్పుడు"], "Druta-prakṛtika / Ukāra Sandhi"),
    "నొక్కపోలిక": (["న్", "ఒక్కపోలిక"], "Druta-prakṛtika Sandhi"),
    "నొక్కటే": (["న్", "ఒక్కటే"], "Druta-prakṛtika Sandhi"),
    "మతిశయిల్లుచు": (["మ్", "అతిశయిల్లుచు"], "Druta / Akāra Sandhi"),
    "పుట్టనేమి": (["పుట్టన్", "ఏమి"], "Druta / Ukāra Sandhi"),
    "గిట్టనేమి": (["గిట్టన్", "ఏమి"], "Druta / Ukāra Sandhi"),
    "నాకేమని": (["నాకు", "ఏమని"], "Ukāra Sandhi (ఉ + ఏ → ఏ)"),
    "పురుషోత్తమ": (["పురుష", "ఉత్తమ"], "Guṇa Sandhi (అ + ఉ → ఓ)"),
    "మహానంద": (["మహా", "ఆనంద"], "Savarṇadīrgha Sandhi (ఆ + ఆ → ఆ)"),
    "దేవేంద్ర": (["దేవ", "ఇంద్ర"], "Guṇa Sandhi (అ + ఇ → ఏ)"),
    "మహేశ్వర": (["మహా", "ఈశ్వర"], "Guṇa Sandhi (ఆ + ఈ → ఏ)"),
    "పరమేశ్వర": (["పరమ", "ఈశ్వర"], "Guṇa Sandhi (అ + ఈ → ఏ)"),
    "కాళహస్తీశ్వర": (["కాళహస్తి", "ఈశ్వర"], "Savarṇadīrgha Sandhi (ఇ + ఈ → ఈ)"),
    "గజానన": (["గజ", "ఆనన"], "Savarṇadīrgha Sandhi (అ + ఆ → ఆ)"),
    "రామాలయము": (["రామ", "ఆలయము"], "Savarṇadīrgha Sandhi (అ + ఆ → ఆ)"),
    "సూర్యోదయము": (["సూర్య", "ఉదయము"], "Guṇa Sandhi (అ + ఉ → ఓ)"),
    "అత్యంత": (["అతి", "అంత"], "Yaṇādēśa Sandhi (ఇ + అ → య)"),
    "ప్రత్యక్ష": (["ప్రతి", "అక్ష"], "Yaṇādēśa Sandhi (ఇ + అ → య)"),
    "యట్లన్నన్": (["ఎట్లు", "అన్నన్"], "Ukāra Sandhi"),
    "యెట్లన్నన్": (["ఎట్లు", "అన్నన్"], "Ukāra Sandhi"),
    "తప్పులెన్నువారు": (["తప్పులు", "ఎన్నువారు"], "Ukāra Sandhi (ఉ + ఎ → ఎ)"),
    "తీపెఱుగునా": (["తీపు", "ఎఱుగునా"], "Ukāra Sandhi (ఉ + ఎ → ఎ)"),
    "కధికార": (["కు", "అధికార"], "Ukāra Sandhi (ఉ + అ → అ)"),
    "నారూఢిగ": (["న్", "ఆరూఢిగ"], "Druta-prakṛtika Sandhi"),
    "నోరూరగ": (["నోరు", "ఊరగ"], "Ukāra Sandhi (ఉ + ఊ → ఊ)"),
    "నౌరా": (["న్", "ఔరా"], "Druta-prakṛtika Sandhi"),
    "నెల్లరున్": (["న్", "ఎల్లరున్"], "Druta-prakṛtika Sandhi"),
    "నెపుడు": (["న్", "ఎపుడు"], "Druta-prakṛtika Sandhi"),
    "శ్రీకైవల్యపదంబు": (["శ్రీ", "కైవల్య", "పదంబు"], "Sanskrit Samāsa"),
}

_GUNA_BOUNDARY_HEADS = ("ఇంద్ర", "ఈశ్వర", "ఈశ", "ఉత్తమ", "ఉదయ", "ఉప", "ఉద్భవ", "ఉత్సాహ", "ఊర్మి")
_DIRGHA_BOUNDARY_HEADS = ("ఆనంద", "ఆలయ", "అమృత", "అభిరామ", "అధిపతి", "ఆత్మ", "ఆకార", "ఆరంభ", "అంత", "ఆళి", "అక్ష")


def split_sandhi(word: str) -> Tuple[Optional[List[str]], str, float]:
    """Attempt Classical Telugu / Sanskrit sandhi splitting on a word.

    Returns (components_or_None, rule_name, confidence).
    """
    if len(word) < 4:
        return None, "", 0.0

    # 1. Known high-confidence patterns (exact or prefix match)
    for k, (parts, rule) in _KNOWN_SANDHI_SPLITS.items():
        if word == k:
            return parts, rule, 0.95
        if word.startswith(k) and len(word) > len(k) + 1:
            return parts + [word[len(k):]], rule, 0.85

    # 2. Āmrēḍita (reduplication e.g. X + X)
    half = len(word) // 2
    if len(word) >= 6 and word[:half] == word[half : 2 * half]:
        return [word[:half], word[half:]], "Āmrēḍita Sandhi (Reduplication)", 0.9

    # 3. Guṇa sandhi: look for 'ే' (a + i/ī) or 'ో' (a + u/ū) before known Sanskrit heads
    for idx, ch in enumerate(word):
        if idx < 2 or idx > len(word) - 3:
            continue
        if ch == "ో":
            rem = word[idx + 1 :]
            for head in ("త్తమ", "దయ", "ద్భవ", "పమ", "పల", "త్సాహ", "త్కృష్ట"):
                if rem.startswith(head):
                    p1 = word[:idx]
                    p2 = "ఉ" + rem
                    return [p1, p2], "Guṇa Sandhi (అ/ఆ + ఉ → ఓ)", 0.85
        elif ch == "ే":
            rem = word[idx + 1 :]
            for head in ("ంద్ర", "శ్వర", "శుడు", "శ్వరుడు"):
                if rem.startswith(head):
                    p1 = word[:idx]
                    p2 = ("ఇ" if head == "ంద్ర" else "ఈ") + rem
                    return [p1, p2], "Guṇa Sandhi (అ/ఆ + ఇ/ఈ → ఏ)", 0.85

    # 4. Savarṇadīrgha sandhi: 'ా' + known stem tail
    for idx, ch in enumerate(word):
        if idx < 2 or idx > len(word) - 3:
            continue
        if ch == "ా":
            rem = word[idx + 1 :]
            for tail, vowel in [
                ("నంద", "ఆ"), ("లయ", "ఆ"), ("మృత", "అ"), ("భిరామ", "అ"),
                ("ధిపతి", "అ"), ("రంభ", "ఆ"), ("ంత", "అ"), ("ళి", "ఆ"),
                ("క్ష", "అ"), ("త్మ", "ఆ"), ("కార", "ఆ"), ("లంకార", "అ"),
            ]:
                if rem.startswith(tail):
                    return [word[:idx], vowel + rem], "Savarṇadīrgha Sandhi (అ/ఆ + అ/ఆ → ఆ)", 0.82

    # 5. Yaṇādēśa sandhi: C + ్య / ్వ
    if "త్యం" in word or "త్యు" in word or "త్య" in word:
        pos = word.find("త్య")
        if pos >= 1 and len(word) - pos >= 3:
            return [word[:pos] + "తి", "అ" + word[pos + 2 :]], "Yaṇādēśa Sandhi (ఇ + అ → య)", 0.72

    # 6. Telugu Ukāra / Ikāra sandhi with enclitic -ఏమి / -అని / -అను / -అందు / -ఎల్ల
    for encl, v_hint in [
        ("నేమి", "ఏమి"), ("నెల్ల", "ఎల్ల"), ("నందు", "అందు"),
        ("మని", "అని"), ("నని", "అని"), ("లెల్ల", "ఎల్ల"),
        ("లందు", "అందు"), ("వెల్ల", "ఎల్ల"),
    ]:
        if word.endswith(encl) and len(word) > len(encl) + 1:
            stem = word[: -len(encl)] + ("లు" if encl.startswith("ల") else "ను" if encl.startswith("న") else "ము")
            return [stem, v_hint], "Ukāra / Druta Sandhi (Telugu)", 0.78

    # 7. Saralādēśa / Gasadadava voicing at start of verbal forms
    if word[0] in _SARALA_MAP and len(word) >= 4:
        unvoiced = _SARALA_MAP[word[0]] + word[1:]
        for vstem in COMMON_VERB_STEMS:
            if unvoiced.startswith(vstem[:3]):
                return [unvoiced], f"Saralādēśa / Gasadadava ({_SARALA_MAP[word[0]]} → {word[0]})", 0.75

    return None, "", 0.0


def decompose_compound(word: str) -> Tuple[Optional[List[str]], str]:
    """Identify and decompose Classical Telugu / Sanskrit compounds (samāsa)."""
    if len(word) < 5:
        return None, ""

    # Check known compound heads (suffix match)
    for head, stype in SAMASA_HEADS:
        if word.endswith(head) and len(word) > len(head) + 1:
            mod = word[: -len(head)]
            if len(mod) >= 2:
                return [mod, head], stype

    # Check known compound prefixes
    for pref, stype in SAMASA_PREFIXES:
        if word.startswith(pref) and len(word) > len(pref) + 2:
            rest = word[len(pref) :]
            # Avoid false splitting short words or suffixes
            if len(rest) >= 3 and not rest.startswith("్"):
                return [pref, rest], stype

    # Long prabandha-style compound heuristic (>= 12 chars)
    if len(word) >= 12:
        # Look for internal head roots
        for head, stype in SAMASA_HEADS:
            h_stem = head[:3]
            idx = word.find(h_stem, 3)
            if idx != -1 and idx < len(word) - 3:
                return [word[:idx], word[idx:]], f"Prabandha {stype}"

    return None, ""


def _analyze_token_morphology(tok: Token) -> Dict[str, Any]:
    """Analyze POS, lemma, vibhakti/case, number, person, tense, and kāraka for a token."""
    w = tok.normalized
    mod = tok.modernized

    features: Dict[str, str] = {}
    lemma = mod
    pos = "NOUN"
    verb_cat = ""
    vibhakti = ""
    karaka = ""
    suffix_used = ""

    # 1. Function words & markers
    if w in UPAMA_MARKERS:
        pos = "ADP"
        features["Role"] = "SimileMarker"
        lemma = w
    elif w in POSTPOSITION_RELATORS:
        pos = "ADP"
        features["Role"] = "Postposition"
        lemma = mod
    elif w in _SCONJ_WORDS:
        pos = "SCONJ"
        lemma = mod
    elif w in FUNCTION_WORD_CLASSES["conjunction"] or w in {"మరియు", "మఱియు", "కాని", "కానీ", "గాన", "కావున"}:
        pos = "CCONJ"
        lemma = mod
    elif w in _ADV_WORDS:
        pos = "ADV"
        lemma = mod
    elif w in _PRONOUN_ALL:
        pos = "PRON"
        if w in FUNCTION_WORD_CLASSES["pronoun_1st"] and w in {"నేను", "ఏను", "నా", "నాకు", "నన్ను"}:
            lemma = "నేను"
        elif w in FUNCTION_WORD_CLASSES["reflexive"]:
            lemma = "తాను"
        else:
            lemma = mod
        if w.endswith(("కు", "కి")):
            vibhakti = "Ṣaṣṭhī/Caturthī"
            karaka = "Sampradāna / Sambandha"
            features["Case"] = "DAT"
        elif w.endswith(("న్ను", "ని")):
            vibhakti = "Dvitīyā (2nd)"
            karaka = "Karma (Patient/Object)"
            features["Case"] = "ACC"
        elif w in _GENITIVE_PRONOUNS:
            features["Case"] = "GEN"
        else:
            features["Case"] = "NOM"
    elif w in FUNCTION_WORD_CLASSES["numeral"] or w in {"పదివేలు", "ప్రథమ", "ద్వితీయ", "తృతీయ"}:
        pos = "NUM"
        lemma = w
    elif w in FUNCTION_WORD_CLASSES["interjection"] or w in VOCATIVE_PARTICLES or w in FUNCTION_WORD_CLASSES["emphatic"] or w in {"సుమతి", "వేమ"}:
        is_intj = w in FUNCTION_WORD_CLASSES["interjection"]
        pos = "INTJ" if is_intj else "PART"
        features["Case"] = "VOC" if (w in VOCATIVE_PARTICLES or w in {"సుమతి", "వేమ"}) else "PART"
        lemma = "సుమతి" if w == "సుమతీ" else w
    elif any(w.startswith(p) for p in _PROPN_STEMS if len(p) >= 3):
        pos = "PROPN"
        # Still check case suffix on proper nouns
        for suf, v_name, k_name, c_code in VIBHAKTI_SUFFIXES:
            if w.endswith(suf) and len(w) > len(suf) + 2:
                lemma = w[: -len(suf)]
                vibhakti = v_name
                karaka = k_name
                suffix_used = suf
                features["Case"] = c_code
                features["Number"] = "Plur" if "Pl." in v_name else "Sing"
                break
        if "Case" not in features:
            features["Case"] = "NOM"
            features["Number"] = "Sing"
    else:
        # 2. Check verbal morphology (suffix + stem cues)
        is_verb = False
        for suf, vcat, tense, pnum in VERB_SUFFIXES:
            if w.endswith(suf) and len(w) > len(suf) + 1:
                stem_cand = w[: -len(suf)]
                # Require unambiguous verbal suffix OR exact/compound verb-stem match
                strong_v = len(suf) >= 2 and suf not in _AMBIGUOUS_VERB_SUFFIXES
                stem_match = stem_cand in _VERB_STEM_BASES
                if strong_v or stem_match:
                    pos = "VERB"
                    is_verb = True
                    verb_cat = vcat
                    suffix_used = suf
                    lemma = stem_cand + "ు" if not stem_cand.endswith("ు") else stem_cand
                    features["VerbForm"] = vcat.split("(")[0].strip()
                    features["Tense"] = tense
                    if pnum != "-":
                        features["Person"] = pnum
                    break

        if not is_verb and (w in COMMON_VERB_STEMS or mod in COMMON_VERB_STEMS):
            pos = "VERB"
            is_verb = True
            verb_cat = "Finite / Base Verb (క్రియ)"
            features["VerbForm"] = "Fin"
            features["Tense"] = "Pres/Hab"

        # 3. Nominal vibhakti (case & number)
        if not is_verb:
            for suf, v_name, k_name, c_code in VIBHAKTI_SUFFIXES:
                if w.endswith(suf) and len(w) > len(suf) + 1:
                    stem = w[: -len(suf)]
                    vibhakti = v_name
                    karaka = k_name
                    suffix_used = suf
                    features["Case"] = c_code
                    features["Number"] = "Plur" if "Pl." in v_name else "Sing"
                    # Reconstruct citation lemma
                    if suf in ("ంబు", "మ్ము", "ము"):
                        lemma = stem + "ము"
                    elif suf in ("డు", "ండు"):
                        lemma = stem + "డు"
                    elif suf in ("లు", "ల్", "లను", "లన్", "లకు", "లకున్", "లలో", "లతో", "లచే", "లందు"):
                        lemma = stem
                    else:
                        lemma = stem
                    break
            else:
                # Adjective heuristic (-మైన, -అట్టి, -ఇన)
                if w.endswith(("మైన", "అట్టి", "గొప్ప", "మంచి", "చెడ్డ", "పెద్ద", "చిన్న", "సకల", "దివ్య", "పుణ్య")):
                    pos = "ADJ"
                    lemma = w
                else:
                    features["Case"] = "NOM"
                    features["Number"] = "Sing"

    # Preserve high-accuracy Viterbi sandhi results if already run pre-concordance
    if tok.sandhi_split is not None:
        s_parts, s_rule, s_conf = tok.sandhi_split, tok.sandhi_rule, tok.sandhi_confidence
    else:
        s_parts, s_rule, s_conf = split_sandhi(w)
        tok.sandhi_split = s_parts
        tok.sandhi_rule = s_rule
        tok.sandhi_confidence = s_conf

    c_parts, c_type = decompose_compound(w)

    tok.lemma = lemma
    tok.pos = pos
    tok.morph_features = features
    tok.compound_split = c_parts
    tok.compound_type = c_type

    return {
        "vibhakti": vibhakti,
        "karaka": karaka,
        "suffix": suffix_used,
        "verb_cat": verb_cat,
        "sandhi_conf": s_conf,
    }


def _parse_line_dependencies(line: Line) -> Dict[str, Any]:
    """Rule-based Classical Telugu SOV (head-final) dependency parser for a line."""
    toks = line.tokens
    if not toks:
        return {"address": line.address, "text": line.normalized, "arcs": []}

    # Find root: rightmost finite verb, else rightmost verb, else rightmost content token
    root_idx = len(toks) - 1
    for idx in range(len(toks) - 1, -1, -1):
        if toks[idx].pos == "VERB" and "Finite" in toks[idx].morph_features.get("VerbForm", ""):
            root_idx = idx
            break
    else:
        for idx in range(len(toks) - 1, -1, -1):
            if toks[idx].pos == "VERB":
                root_idx = idx
                break

    arcs = []
    for i, tok in enumerate(toks):
        tid = i + 1
        if i == root_idx:
            tok.head = 0
            tok.deprel = "root"
        else:
            case = tok.morph_features.get("Case", "")
            if tok.pos == "ADJ" and i + 1 < len(toks):
                tok.head = i + 2
                tok.deprel = "amod"
            elif tok.pos == "NUM" and i + 1 < len(toks):
                tok.head = i + 2
                tok.deprel = "nummod"
            elif tok.pos == "ADP" and i > 0:
                tok.head = i
                tok.deprel = "case"
            elif tok.pos == "CCONJ" and i + 1 < len(toks):
                tok.head = i + 2
                tok.deprel = "cc"
            elif tok.pos == "SCONJ":
                tok.head = root_idx + 1
                tok.deprel = "mark"
            elif tok.pos == "ADV":
                tok.head = root_idx + 1
                tok.deprel = "advmod"
            elif tok.pos in ("INTJ", "PART") and case == "VOC":
                tok.head = root_idx + 1
                tok.deprel = "vocative"
            elif tok.pos == "VERB":
                tok.head = root_idx + 1
                tok.deprel = "advcl"
            elif case == "GEN" and i + 1 < len(toks):
                tok.head = i + 2
                tok.deprel = "nmod:poss"
            elif case == "ACC":
                tok.head = root_idx + 1
                tok.deprel = "obj"
            elif case in ("DAT", "INS", "COM", "ABL", "LOC"):
                tok.head = root_idx + 1
                tok.deprel = "obl"
            elif case == "NOM" and i < root_idx:
                tok.head = root_idx + 1
                tok.deprel = "nsubj"
            else:
                tok.head = root_idx + 1
                tok.deprel = "nmod"

        arcs.append({
            "id": tid,
            "form": tok.normalized,
            "lemma": tok.lemma,
            "pos": tok.pos,
            "head": tok.head,
            "deprel": tok.deprel,
        })

    return {"address": line.address, "text": line.normalized, "arcs": arcs}


def analyze_morphology(doc: Document) -> Dict[str, Any]:
    """Run Module 5: complete morphological, sandhi, samāsa, POS, kāraka, and dependency analysis."""
    pos_counts: Counter = Counter()
    suffix_counts: Counter = Counter()
    karaka_counts: Counter = Counter()
    karaka_examples: Dict[str, List[str]] = defaultdict(list)

    inflection_tables: Dict[str, Dict[str, Any]] = {}
    sandhi_list: List[Dict[str, Any]] = []
    seen_sandhi = set()
    compound_list: List[Dict[str, Any]] = []
    seen_compounds = set()
    verb_inventory: List[Dict[str, Any]] = []
    verb_cat_counts: Counter = Counter()

    for tok in doc.tokens:
        info = _analyze_token_morphology(tok)
        pos_counts[tok.pos] += 1

        if info["suffix"]:
            suffix_counts[info["suffix"]] += 1
        if info["karaka"]:
            karaka_counts[info["karaka"]] += 1
            if len(karaka_examples[info["karaka"]]) < 8 and tok.normalized not in karaka_examples[info["karaka"]]:
                karaka_examples[info["karaka"]].append(tok.normalized)

        # Inflection table per lemma
        lem = tok.lemma or tok.normalized
        if lem not in inflection_tables:
            inflection_tables[lem] = {
                "lemma": lem,
                "pos": tok.pos,
                "total": 0,
                "forms": {},
            }
        inflection_tables[lem]["total"] += 1
        if tok.normalized not in inflection_tables[lem]["forms"]:
            inflection_tables[lem]["forms"][tok.normalized] = {
                "form": tok.normalized,
                "count": 0,
                "vibhakti": info["vibhakti"] or tok.morph_features.get("Case", "-"),
                "number": tok.morph_features.get("Number", "-"),
                "person": tok.morph_features.get("Person", "-"),
                "tense": tok.morph_features.get("Tense", "-"),
                "sample_address": tok.address,
            }
        inflection_tables[lem]["forms"][tok.normalized]["count"] += 1

        # Sandhi split list
        if tok.sandhi_split and tok.normalized not in seen_sandhi:
            seen_sandhi.add(tok.normalized)
            sandhi_list.append({
                "word": tok.normalized,
                "iso15919": tok.iso15919,
                "split": " + ".join(tok.sandhi_split),
                "components": tok.sandhi_split,
                "rule": tok.sandhi_rule,
                "confidence": info["sandhi_conf"],
                "address": tok.address,
            })

        # Samāsa compound decomposition list
        if tok.compound_split and tok.normalized not in seen_compounds:
            seen_compounds.add(tok.normalized)
            compound_list.append({
                "word": tok.normalized,
                "iso15919": tok.iso15919,
                "components": tok.compound_split,
                "decomposition": " + ".join(tok.compound_split),
                "samasa_type": tok.compound_type,
                "address": tok.address,
            })

        # Verb form inventory
        if tok.pos == "VERB":
            vcat = info["verb_cat"] or "Verb (క్రియ)"
            verb_cat_counts[vcat] += 1
            verb_inventory.append({
                "word": tok.normalized,
                "lemma": tok.lemma,
                "category": vcat,
                "tense": tok.morph_features.get("Tense", "-"),
                "person": tok.morph_features.get("Person", "-"),
                "address": tok.address,
            })

    # Dependency parses for all lines (serialize up to 80 for JSON UI, all tokens annotated for CoNLL-U!)
    dep_parses = [_parse_line_dependencies(ln) for ln in doc.lines]

    # Format inflection tables (prioritize lemmas with multiple forms or high frequency)
    formatted_inflections = []
    for entry in sorted(
        inflection_tables.values(),
        key=lambda x: (-len(x["forms"]), -x["total"]),
    )[:100]:
        formatted_inflections.append({
            "lemma": entry["lemma"],
            "pos": entry["pos"],
            "total": entry["total"],
            "form_count": len(entry["forms"]),
            "forms": sorted(entry["forms"].values(), key=lambda f: -f["count"]),
        })

    # Format kāraka usage
    karaka_list = [
        {
            "karaka": k,
            "count": cnt,
            "examples": karaka_examples[k],
        }
        for k, cnt in karaka_counts.most_common()
    ]

    # Format suffix/postposition inventory
    suffix_inventory = [
        {"suffix": f"-{s}", "count": cnt} for s, cnt in suffix_counts.most_common(40)
    ]

    return {
        "pos_distribution": [
            {"pos": p, "count": c, "pct": round(100.0 * c / max(1, len(doc.tokens)), 2)}
            for p, c in pos_counts.most_common()
        ],
        "pos_tagged_sample": [
            {
                "address": t.address,
                "word": t.normalized,
                "lemma": t.lemma,
                "pos": t.pos,
                "features": t.morph_features,
            }
            for t in doc.tokens[:180]
        ],
        "inflection_tables": formatted_inflections,
        "sandhi_splits": sandhi_list,
        "compound_decompositions": compound_list,
        "verb_form_summary": [
            {"category": k, "count": v} for k, v in verb_cat_counts.most_common()
        ],
        "verb_form_inventory": verb_inventory[:150],
        "suffix_inventory": suffix_inventory,
        "karaka_usage": karaka_list,
        "dependency_parses": dep_parses[:80],
    }
