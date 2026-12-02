"""Module 6: Etymology and register (tatsama/tadbhava/dēśya/anyadēśya classification, Sanskrit-to-native ratio per section, loanword list by period, archaic-form list)."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

from .lexicons import (
    ANYADESYA_DICT,
    ARASUNNA,
    ARCHAIC_CHARS,
    ARCHAIC_LEXICON,
    COMBINING_CANDRABINDU,
    DESYA_CORE_WORDS,
    FUNCTION_WORDS,
    SANSKRIT_INDICATORS,
    TADBHAVA_DICT,
    TATSAMA_COMMON_STEMS,
)
from .models import Document, Token

# Sanskritic conjunct cues
_SANSKRIT_CLUSTERS = ("క్ష", "జ్ఞ", "స్త్ర", "త్ర", "ద్ర", "ప్ర", "శ్ర", "స్త", "స్వ", "ద్వ", "భ్య", "ధ్య", "త్య", "న్య", "ర్య", "ర్వ", "ర్మ", "ర్ణ", "ర్థ", "ల్క", "ష్ఠ", "ష్ట", "ష్ణ", "శ్చ", "శ్శ")


def classify_etymology(tok: Token) -> Tuple[str, str, str, str]:
    """Classify a Telugu token's etymological stratum.

    Returns (stratum, reason, source_language, period).
    stratum in {'tatsama', 'tadbhava', 'desya', 'anyadesya'}.
    """
    w = tok.normalized
    mod = tok.modernized
    lem = tok.lemma or mod

    # 1. Anyadēśya (loanwords from Persian, Arabic, Urdu, Kannada, Tamil, Marathi, Portuguese)
    for cand in (w, mod, lem):
        if cand in ANYADESYA_DICT:
            lang, period = ANYADESYA_DICT[cand]
            return "anyadesya", f"Attested {lang} loanword", lang, period
        for key, (lang, period) in ANYADESYA_DICT.items():
            if cand.startswith(key) and len(key) >= 3:
                return "anyadesya", f"Inflected {lang} loanword ({key})", lang, period

    # 2. Tadbhava (Prakrit/nativized Sanskrit)
    for cand in (w, mod, lem):
        if cand in TADBHAVA_DICT:
            return "tadbhava", f"Derived from Sanskrit {TADBHAVA_DICT[cand]}", "Prakrit/Sanskrit", "Classical (Pre-14th c.)"
        for key, etym in TADBHAVA_DICT.items():
            if len(key) >= 3 and cand.startswith(key):
                return "tadbhava", f"Derived from Sanskrit {etym}", "Prakrit/Sanskrit", "Classical (Pre-14th c.)"

    # 3. Native Dēśya core words & function words (check before phonological tatsama heuristic)
    if w in DESYA_CORE_WORDS or mod in DESYA_CORE_WORDS or lem in DESYA_CORE_WORDS:
        return "desya", "Core native Telugu / Dravidian lexicon", "Dravidian (Native)", "Proto-Telugu / Classical"
    if w in FUNCTION_WORDS and not any(ch in SANSKRIT_INDICATORS for ch in w):
        return "desya", "Native Telugu function word / particle", "Dravidian (Native)", "Classical"
    if "ఱ" in w or "ౘ" in w or "ౙ" in w or "ఴ" in w:
        return "desya", "Contains native Dravidian archaic phoneme (ఱ/ౘ/ౙ)", "Dravidian (Native)", "Classical"

    # 4. Tatsama (Sanskritic phonology, clusters, or curated Sanskrit stems)
    skt_chars = [ch for ch in w if ch in SANSKRIT_INDICATORS]
    if skt_chars:
        return "tatsama", f"Sanskritic phonology ({', '.join(sorted(set(skt_chars)))})", "Sanskrit", "Classical (Sanskritic)"

    for cl in _SANSKRIT_CLUSTERS:
        if cl in w:
            return "tatsama", f"Sanskritic consonant cluster ({cl})", "Sanskrit", "Classical (Sanskritic)"

    for stem in TATSAMA_COMMON_STEMS:
        if len(stem) >= 2 and (w.startswith(stem) or mod.startswith(stem)):
            return "tatsama", f"Sanskritic lexical stem ({stem})", "Sanskrit", "Classical (Sanskritic)"

    # Long nominal compounds ending in classical Sanskritic nominalizers
    if len(w) >= 9 and (w.endswith(("ంబు", "ము", "ండు", "డు", "త్వము", "మయము")) or tok.compound_split):
        return "tatsama", "Prabandha / Sanskritic compound morphology", "Sanskrit", "Classical (Sanskritic)"

    # 5. Default: Dēśya (native Telugu)
    return "desya", "Native Telugu phonological & morphological structure", "Dravidian (Native)", "Classical"


def _detect_archaic_features(tok: Token) -> List[str]:
    """Identify archaic Classical Telugu features dropped in modern standard Telugu."""
    reasons: List[str] = []
    w = tok.normalized

    if w in ARCHAIC_LEXICON:
        reasons.append(f"Archaic lexical form: {ARCHAIC_LEXICON[w]}")
    if "ఱ" in w:
        reasons.append("Śakaṭarēpha (ఱ)")
    if ARASUNNA in w or COMBINING_CANDRABINDU in w:
        reasons.append("Arasunna / Ardhānusvāra (ఁ/ఀ)")
    if any(ch in w for ch in ("ౘ", "ౙ", "ఌ", "ౡ", "ఴ")):
        reasons.append("Obsolete Telugu grapheme (ౘ/ౙ/ఌ/ఴ)")
    if w.endswith("ంబు") and len(w) > 4:
        reasons.append("Classical nominal ending -ంబు (modern -ము)")
    elif w.endswith("ండు") and len(w) > 4:
        reasons.append("Classical masculine -ండు (modern -డు)")
    elif w.endswith("న్") and len(w) > 3:
        reasons.append("Classical druta ending -న్")
    elif w.endswith(("ెడు", "ెడి")) and len(w) > 4:
        reasons.append("Classical participle -ఎడు/-ఎడి")
    elif w.endswith(("కొఱకు", "వలన", "తోడ", "చేతన్", "అందున్", "కున్", "కిన్")):
        reasons.append("Classical / Grānthika postposition")
    elif w.endswith(("తిమి", "తిని", "తిరి", "ెదన్", "ెదము")) and len(w) > 4:
        reasons.append("Classical finite verbal inflection")

    return reasons


def analyze_etymology(doc: Document) -> Dict[str, Any]:
    """Run Module 6: etymological classification, Sanskrit/native ratios, loanwords, and archaic forms."""
    overall_counts: Counter = Counter()
    word_entries: Dict[str, Dict[str, Any]] = {}
    loanwords: Dict[str, Dict[str, Any]] = {}
    archaic_forms: Dict[str, Dict[str, Any]] = {}

    canto_counts: Dict[int, Counter] = defaultdict(Counter)

    for tok in doc.tokens:
        stratum, reason, lang, period = classify_etymology(tok)
        tok.etymology = stratum
        overall_counts[stratum] += 1
        canto_counts[tok.canto_num][stratum] += 1

        if tok.normalized not in word_entries:
            word_entries[tok.normalized] = {
                "word": tok.normalized,
                "iso15919": tok.iso15919,
                "stratum": stratum,
                "reason": reason,
                "source_language": lang,
                "count": 0,
                "sample_address": tok.address,
            }
        word_entries[tok.normalized]["count"] += 1

        # Track non-native loanwords (Anyadēśya + notable Tadbhava)
        if stratum in ("anyadesya", "tadbhava"):
            if tok.normalized not in loanwords:
                loanwords[tok.normalized] = {
                    "word": tok.normalized,
                    "iso15919": tok.iso15919,
                    "stratum": stratum,
                    "source_language": lang,
                    "period": period,
                    "note": reason,
                    "count": 0,
                    "addresses": [],
                }
            loanwords[tok.normalized]["count"] += 1
            if len(loanwords[tok.normalized]["addresses"]) < 10:
                loanwords[tok.normalized]["addresses"].append(tok.address)

        # Track archaic Classical Telugu forms
        arch_reasons = _detect_archaic_features(tok)
        if arch_reasons:
            if tok.normalized not in archaic_forms:
                archaic_forms[tok.normalized] = {
                    "word": tok.normalized,
                    "modern_equivalent": tok.modernized,
                    "iso15919": tok.iso15919,
                    "features": arch_reasons,
                    "count": 0,
                    "addresses": [],
                }
            archaic_forms[tok.normalized]["count"] += 1
            if len(archaic_forms[tok.normalized]["addresses"]) < 10:
                archaic_forms[tok.normalized]["addresses"].append(tok.address)

    total = len(doc.tokens) or 1
    skt_total = overall_counts["tatsama"] + overall_counts["tadbhava"]
    native_total = overall_counts["desya"]

    summary = {
        "total_tokens": len(doc.tokens),
        "tatsama_count": overall_counts["tatsama"],
        "tatsama_pct": round(100.0 * overall_counts["tatsama"] / total, 2),
        "tadbhava_count": overall_counts["tadbhava"],
        "tadbhava_pct": round(100.0 * overall_counts["tadbhava"] / total, 2),
        "desya_count": overall_counts["desya"],
        "desya_pct": round(100.0 * overall_counts["desya"] / total, 2),
        "anyadesya_count": overall_counts["anyadesya"],
        "anyadesya_pct": round(100.0 * overall_counts["anyadesya"] / total, 2),
        "sanskrit_to_native_ratio": round(skt_total / max(1, native_total), 3),
        "register_profile": (
            "Highly Sanskritized Prabandha / Grandhika Register"
            if overall_counts["tatsama"] / total >= 0.45
            else "Balanced Classical Kāvya Register"
            if overall_counts["tatsama"] / total >= 0.25
            else "Native Jānu-Tenugu / Dēśya Register"
        ),
    }

    # Per-canto comparison
    per_canto = []
    for canto in doc.cantos:
        cc = canto_counts[canto.canto_num]
        ctot = sum(cc.values()) or 1
        c_skt = cc["tatsama"] + cc["tadbhava"]
        c_nat = cc["desya"]
        per_canto.append({
            "canto_num": canto.canto_num,
            "title": canto.title,
            "tokens": sum(cc.values()),
            "tatsama_pct": round(100.0 * cc["tatsama"] / ctot, 2),
            "tadbhava_pct": round(100.0 * cc["tadbhava"] / ctot, 2),
            "desya_pct": round(100.0 * cc["desya"] / ctot, 2),
            "anyadesya_pct": round(100.0 * cc["anyadesya"] / ctot, 2),
            "sanskrit_to_native_ratio": round(c_skt / max(1, c_nat), 3),
        })

    classified_words = sorted(word_entries.values(), key=lambda x: (-x["count"], x["word"]))
    loanword_list = sorted(loanwords.values(), key=lambda x: (-x["count"], x["period"]))
    archaic_list = sorted(archaic_forms.values(), key=lambda x: (-x["count"], x["word"]))

    return {
        "summary": summary,
        "per_canto": per_canto,
        "classified_vocabulary": classified_words[:250],
        "loanword_list": loanword_list,
        "archaic_forms": archaic_list,
    }
