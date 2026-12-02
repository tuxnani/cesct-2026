"""10-Column Classical Telugu Morphological Analyzer & Concordance Table Builder."""

from __future__ import annotations

import json
from collections import OrderedDict
from typing import Any, Dict, List, Set, Tuple

from db.database import LexiconDatabase
from nlp.chandas import PoemWordCoord, tokenize_poem_with_coords
from nlp.llm_hook import enrich_word_via_llm
from nlp.sandhi_engine import SandhiAnalysis, TeluguSandhiEngine
from utils.paths import resource_path

# Telugu Unicode alphabetical collation order (అకారాది క్రమము)
_TELUGU_ORDER = (
    "అఆఇఈఉఊఋౠఌౡఎఏఐఒఓఔఀఁంః"
    "కఖగఘఙచౘఛజౙఝఞటఠడఢణతథదధనపఫబభమ"
    "యరఱలళఴవశషసహ"
    "ాిీుూృౄెేైొోౌ్"
)
_ORDER_MAP = {ch: idx for idx, ch in enumerate(_TELUGU_ORDER)}

POS_OPTIONS_TE = ["నామవాచకము", "సర్వనామము", "విశేషణము", "క్రియ", "అవ్యయము"]
ETYMOLOGY_OPTIONS_TE = ["తత్సమము", "తద్భవము", "దేశ్యము", "అన్యదేశ్యము", "గ్రామ్యము"]
GENDER_OPTIONS_TE = ["పుంలింగము", "స్త్రీలింగము", "నపుంసకలింగము", "మహద్వాచకము", "అమహద్వాచకము", "వర్తించదు"]
TENSE_OPTIONS_TE = ["భూతకాలము", "వర్తమానకాలము", "భవిష్యత్కాలము", "తద్ధర్మార్థకము", "వర్తించదు"]
NUMBER_OPTIONS_TE = ["ఏకవచనము", "బహువచనము"]
VIBHAKTI_OPTIONS_TE = [
    "—",
    "ప్రథమా విభక్తి",
    "ద్వితీయా విభక్తి",
    "తృతీయా విభక్తి",
    "చతుర్థీ విభక్తి",
    "పంచమీ విభక్తి",
    "షష్ఠీ విభక్తి",
    "సప్తమీ విభక్తి",
    "సంబోధనా ప్రథమా విభక్తి",
]
PADABANDHAM_OPTIONS_TE = [
    "—",
    "తత్పురుష సమాసము",
    "షష్ఠీ తత్పురుష సమాసము",
    "కర్మధారయ సమాసము",
    "ద్వంద్వ సమాసము",
    "బహువ్రీహి సమాసము",
    "ద్విగు సమాసము",
    "అవ్యయీభావ సమాసము",
    "రూపక సమాసము",
    "నామ పదబంధము",
    "క్రియా పదబంధము",
    "విశేషణ పదబంధము",
    "మకుటము",
]

_PRONOUNS = {
    "నేను", "ఏను", "నీవు", "తాను", "తను", "వాడు", "వాఁడు", "అతడు", "అతఁడు", "ఆతఁడు",
    "ఇతడు", "ఇతఁడు", "ఈతఁడు", "ఆమె", "ఈమె", "అది", "ఇది", "ఎవరు", "ఎవ్వరు", "ఎవడు", "ఎవఁడు",
    "మేము", "మీరు", "మీరలు", "వారు", "వారలు", "వీరు", "వీరలు", "తాము", "తమరు", "అవి", "ఇవి",
    "నా", "నీ", "తన", "మా", "మీ", "వారి", "వీరి", "వాని", "దాని", "దీని", "తమ",
    "నాకు", "నీకు", "తనకు", "మాకు", "మీకు", "వారికి", "తమకు", "నన్ను", "నిన్ను", "తన్ను",
    "యే", "తే", "ఏది", "ఏమి", "అందఱు", "అందరు", "ఎల్లరు", "కొందఱు", "కొందరు",
}
_AVAYAYAS = {
    "మరియు", "మఱియు", "మఱి", "మరి", "కాని", "కానీ", "అయినను", "ఐనను", "అని", "అనగా", "అనగ",
    "వలె", "వలెన్", "ఓలె", "వోలె", "బోలి", "పోలి", "వంటి", "మాడ్కి", "కైవడి", "కరణి", "భంగి", "పగిది", "రీతి",
    "ఇక", "ఇంక", "ఇంకా", "ఇట్లు", "అట్లు", "ఎట్లు", "కదా", "కద", "గదా", "సుమా", "సుమీ",
    "అయ్యో", "ఓ", "ఓయి", "ఓరీ", "హే", "ఆహా", "ఔరా", "అహో", "అక్కటా",
    "దాపల", "పల", "యన", "గాన", "కావున", "కావునన్", "కనుక", "ఎప్పుడు", "అప్పుడు", "ఇప్పుడు",
    "ఎపుడు", "అపుడు", "ఇపుడు", "వేఱయా", "కడ", "ఎడ", "ఎదుట", "చెంత", "నడుమ", "వఱకు", "వరకు", "దాక",
    "గూర్చి", "గురించి", "కొఱకు", "కొరకు", "కోసము", "వలన", "కంటె", "కంటే", "నుండి", "నుంచి", "యొక్క",
}
_ADJECTIVES = {
    "మంచి", "చెడ్డ", "పెద్ద", "చిన్న", "పుణ్య", "సకల", "సమస్త", "సర్వ", "దివ్య", "నిర్మల", "ఘన",
    "బలవంతమైన", "వేఱు", "ఒక్క", "నొక్కపోలిక", "నానా", "ధారాళమైన", "శ్రేష్ఠమైన",
    "పలు", "పెక్కు", "కడు", "మిక్కిలి", "బహు", "అతి", "మహా", "ఇట్టి", "అట్టి", "ఎట్టి",
}
_SANSKRIT_CHARS = set("ఖఘఛఝఠఢథధఫభశషఋౠృౄఃఙఞ")
_TADBHAVA_CUES = {
    "కప్పుర", "అగ్గి", "నిద్దుర", "నిదుర", "మొగము", "కజ్జము", "జన్నము", "రతనము", "పున్నెము", "పున్నమి",
    "రాజు", "రేడు", "రాణి", "సిరి", "జోగి", "జోదు", "బంటు", "సంద్రము", "అముదము", "సెజ్జ", "వెన్నెల",
    "ఆకసము", "కైత", "తపసి", "లచ్చి", "అద్దము", "ఒజ్జ", "కంబము", "చదరము", "నిచ్చెన", "ముత్యము", "ముత్తెము",
    "సింగము", "జాతర", "జాము", "జోస్యము", "దివ్వె", "దీవి", "బాస", "వడ్డి", "సుద్ది", "సెట్టి", "సామి", "రచ్చ", "బావి",
}
_ANYADESYA_CUES = {
    "దర్బారు", "కచేరీ", "ఖజానా", "హుకుం", "దివాను", "జమీను", "సిపాయి", "తారీఖు", "బజారు",
    "నవాబు", "సుల్తాను", "ఫౌజు", "సలాము", "ఖర్చు", "కాగితము", "తుపాకి", "ఇనాము", "ఇలాకా",
    "ఖిల్లా", "జాగీరు", "జిల్లా", "తాలూకా", "ఫర్మానా", "వకీలు", "వజీరు", "శిస్తు", "సరిహద్దు",
    "సర్కారు", "సుబేదారు", "ఖైదు", "జవాబు", "దుకాణము", "దస్తావేజు", "బంగళా", "సబ్బు", "మేజా", "అలమార",
}

_VERB_TENSE_ENDINGS: List[Tuple[str, str]] = [
    ("ుచుండెను", "భూతకాలము"),
    ("చుండెను", "భూతకాలము"),
    ("చున్నాడు", "వర్తమానకాలము"),
    ("చున్నది", "వర్తమానకాలము"),
    ("చున్నారు", "వర్తమానకాలము"),
    ("ుచుండు", "తద్ధర్మార్థకము"),
    ("ుచున్", "వర్తమానకాలము"),
    ("చున్", "వర్తమానకాలము"),
    ("చు", "వర్తమానకాలము"),
    ("ఎదన్", "భవిష్యత్కాలము"),
    ("ఎదను", "భవిష్యత్కాలము"),
    ("ఎదము", "భవిష్యత్కాలము"),
    ("ఎదవు", "భవిష్యత్కాలము"),
    ("ఎదరు", "భవిష్యత్కాలము"),
    ("ెదన్", "భవిష్యత్కాలము"),
    ("ెదను", "భవిష్యత్కాలము"),
    ("ెదము", "భవిష్యత్కాలము"),
    ("ెదవు", "భవిష్యత్కాలము"),
    ("ెదరు", "భవిష్యత్కాలము"),
    ("ెద", "భవిష్యత్కాలము"),
    ("ుదును", "భవిష్యత్కాలము"),
    ("ుదురు", "భవిష్యత్కాలము"),
    ("ుదుము", "భవిష్యత్కాలము"),
    ("ుదాము", "భవిష్యత్కాలము"),
    ("ుగాక", "భవిష్యత్కాలము"),
    ("ఁగాక", "భవిష్యత్కాలము"),
    ("బడెను", "భూతకాలము"),
    ("బడిన", "భూతకాలము"),
    ("ెనేని", "తద్ధర్మార్థకము"),
    ("ినచో", "తద్ధర్మార్థకము"),
    ("ినను", "తద్ధర్మార్థకము"),
    ("ుటకు", "తద్ధర్మార్థకము"),
    ("ుటకై", "తద్ధర్మార్థకము"),
    ("కుండగ", "తద్ధర్మార్థకము"),
    ("కుండ", "తద్ధర్మార్థకము"),
    ("ెను", "భూతకాలము"),
    ("ెన్", "భూతకాలము"),
    ("ితిమి", "భూతకాలము"),
    ("ితిని", "భూతకాలము"),
    ("ితివి", "భూతకాలము"),
    ("ితిరి", "భూతకాలము"),
    ("ిరి", "భూతకాలము"),
    ("ిన", "భూతకాలము"),
    ("ించి", "భూతకాలము"),
    ("ిగి", "భూతకాలము"),
    ("గలడు", "భవిష్యత్కాలము"),
    ("గలదు", "భవిష్యత్కాలము"),
    ("గలరు", "భవిష్యత్కాలము"),
    ("దురు", "తద్ధర్మార్థకము"),
    ("ించు", "తద్ధర్మార్థకము"),
    ("ెడు", "తద్ధర్మార్థకము"),
    ("ెడి", "తద్ధర్మార్థకము"),
    ("ుండు", "తద్ధర్మార్థకము"),
    ("రాదు", "తద్ధర్మార్థకము"),
    ("నెమి", "తద్ధర్మార్థకము"),
    ("కొనగ", "తద్ధర్మార్థకము"),
]


def telugu_sort_key(word: str) -> Tuple[int, ...]:
    return tuple(_ORDER_MAP.get(ch, 500 + ord(ch)) for ch in word)


class TeluguMorphologyAnalyzer:
    """Produces 10-column Telugu Concordance entries combining SQLite, Sandhi Engine, and optional LLM."""

    def __init__(self, db: LexiconDatabase) -> None:
        self.db = db
        self.sandhi_engine = TeluguSandhiEngine(db)
        self.vibhakti_rows = db.get_vibhakti_suffixes()
        self._kb_tatsama: Set[str] = set()
        self._kb_desya: Set[str] = set()
        kb_path = resource_path("nlp", "lexicon_kb.json")
        if kb_path.exists():
            try:
                lkb = json.loads(kb_path.read_text(encoding="utf-8"))
                self._kb_tatsama = set(lkb.get("tatsama_stems", []))
                self._kb_desya = set(lkb.get("desya_words", []))
            except Exception:
                pass

    def reload_lexicon(self) -> None:
        self.sandhi_engine = TeluguSandhiEngine(self.db)
        self.vibhakti_rows = self.db.get_vibhakti_suffixes()

    def _detect_etymology(self, word: str) -> str:
        if any(c in word for c in _ANYADESYA_CUES):
            return "అన్యదేశ్యము"
        if any(c in word for c in _TADBHAVA_CUES):
            return "తద్భవము"
        if "ఱ" in word or "ౘ" in word or "ౙ" in word:
            return "దేశ్యము"
        if word in self._kb_tatsama:
            return "తత్సమము"
        if word in self._kb_desya:
            return "దేశ్యము"
        if any(ch in _SANSKRIT_CHARS for ch in word):
            return "తత్సమము"
        if any(cl in word for cl in ("క్ష", "జ్ఞ", "ప్ర", "త్ర", "ద్ర", "స్త", "స్వ", "ద్వ", "ర్య", "ర్మ", "ర్ణ", "ర్థ", "ంత", "ంప", "ంబ")):
            return "తత్సమము"
        return "దేశ్యము"

    def _detect_gender(self, word: str, pos: str) -> str:
        if pos not in ("నామవాచకము", "సర్వనామము"):
            return "వర్తించదు"
        if word.endswith(("డు", "ండు", "కున్", "కుని", "నాథు", "పతి", "రాజు", "పురుషు", "వాడు")):
            return "పుంలింగము"
        if word.endswith(("దేవి", "లక్ష్మి", "లక్ష్మీ", "వాణి", "వాణీ", "గిరిజ", "జిహ్వ", "స్త్రీ", "రాజీ", "కాంత", "రమ", "ఆమె", "దయ", "రక్ష", "కళా")):
            return "స్త్రీలింగము"
        if word.endswith(("ము", "ంబు", "మ్ము", "పురంబు", "పదంబు", "సరః", "వనం")):
            return "నపుంసకలింగము"
        if word.endswith(("లు", "ల్", "రు", "వారలు", "వారు")):
            return "మహద్వాచకము" if any(k in word for k in ("పురుష", "జన", "వార", "భక్త", "సుర")) else "అమహద్వాచకము"
        return "అమహద్వాచకము"

    def _analyze_single_word(
        self,
        word: str,
        sandhi: SandhiAnalysis,
        poem_context: str,
        use_llm: bool = False,
    ) -> Dict[str, Any]:
        # 1. Exact SQLite Lexicon / User Override lookup
        db_row = self.db.get_word_entry(word)
        if db_row:
            pos = db_row.get("pos", "నామవాచకము")
            vibhakti = db_row.get("vibhakti", "—") if pos in ("నామవాచకము", "సర్వనామము") else "—"
            sp = db_row.get("sandhi_split", "").strip()
            sr = db_row.get("sandhi_rule", "").strip()
            pb = db_row.get("padabandham", "—").strip() or "—"
            cs_parts = []
            if pb and pb != "—":
                cs_parts.append(pb)
            if sp:
                cs_parts.append(f"[{sp}]")
            if sr:
                cs_parts.append(f"({sr})")
            compound_col = " ".join(cs_parts) if cs_parts else "—"
            return {
                "word": word,
                "root": db_row.get("root") or word,
                "meaning": db_row.get("meaning") or "—",
                "pos": pos,
                "etymology": db_row.get("etymology", "దేశ్యము"),
                "gender": db_row.get("gender", "వర్తించదు"),
                "tense": db_row.get("tense", "వర్తించదు") if pos == "క్రియ" else "వర్తించదు",
                "number": db_row.get("number", "ఏకవచనము"),
                "vibhakti": vibhakti,
                "sandhi_split": sp,
                "sandhi_rule": sr,
                "padabandham": pb,
                "compound_sandhi": compound_col,
                "confidence": 1.0 if db_row.get("is_user_defined") else 0.95,
                "is_user_verified": bool(db_row.get("is_user_defined")),
            }

        # 2. Optional LLM enrichment for unseen words if configured
        if use_llm:
            llm_data = enrich_word_via_llm(self.db, word, poem_context)
            if llm_data:
                pos = llm_data.get("pos", "నామవాచకము")
                sp = llm_data.get("sandhi_split", "")
                sr = llm_data.get("sandhi_rule", "")
                pb = llm_data.get("padabandham", "—") or "—"
                cs = " ".join(p for p in [pb if pb != "—" else "", f"[{sp}]" if sp else "", f"({sr})" if sr else ""] if p) or "—"
                return {
                    "word": word,
                    "root": llm_data.get("root", word),
                    "meaning": llm_data.get("meaning", "—"),
                    "pos": pos,
                    "etymology": llm_data.get("etymology", self._detect_etymology(word)),
                    "gender": llm_data.get("gender", "వర్తించదు"),
                    "tense": llm_data.get("tense", "వర్తించదు") if pos == "క్రియ" else "వర్తించదు",
                    "number": llm_data.get("number", "ఏకవచనము"),
                    "vibhakti": llm_data.get("vibhakti", "—") if pos in ("నామవాచకము", "సర్వనామము") else "—",
                    "sandhi_split": sp,
                    "sandhi_rule": sr,
                    "padabandham": pb,
                    "compound_sandhi": cs,
                    "confidence": 0.85,
                    "is_user_verified": False,
                }

        # 3. Rule-based Classical Telugu Morphological Analysis
        etym = self._detect_etymology(word)
        pos = "నామవాచకము"
        tense = "వర్తించదు"
        number = "ఏకవచనము"
        vibhakti = "ప్రథమా విభక్తి"
        root = word
        confidence = sandhi.confidence

        if word in _PRONOUNS:
            pos = "సర్వనామము"
            if word in ("మేము", "మీరు", "వారు", "తాము", "అవి", "ఇవి", "మా", "మీ", "వారి", "తమ"):
                number = "బహువచనము"
            vibhakti = "షష్ఠీ విభక్తి" if word in ("నా", "నీ", "తన", "మా", "మీ", "వారి", "తమ", "నాకు", "నీకు", "తనకు") else "ప్రథమా విభక్తి"
            confidence = 0.90
        elif word in _AVAYAYAS:
            pos = "అవ్యయము"
            vibhakti = "—"
            confidence = 0.90
        elif word in _ADJECTIVES or word.endswith(("మైన", "అట్టి")):
            pos = "విశేషణము"
            vibhakti = "—"
            confidence = 0.85
        else:
            # Check verb endings
            verb_hit = False
            for suf, t_name in _VERB_TENSE_ENDINGS:
                if word.endswith(suf) and len(word) > len(suf) + 1:
                    pos = "క్రియ"
                    tense = t_name
                    vibhakti = "—"
                    root = word[: -len(suf)] + "ు"
                    if suf in ("చున్నారు", "ిరి", "ితిమి", "ఎదము", "ఎదరు", "దురు"):
                        number = "బహువచనము"
                    verb_hit = True
                    confidence = max(confidence, 0.78)
                    break

            if not verb_hit:
                # Match Vibhakti suffixes from SQLite (ordered longest-first)
                for vr in self.vibhakti_rows:
                    suf = vr["suffix"]
                    if word.endswith(suf) and len(word) > len(suf) + 1:
                        vibhakti = vr["vibhakti_name"]
                        number = vr["number_hint"]
                        stem = word[: -len(suf)]
                        root = (stem + "ము") if suf in ("ంబు", "మ్ము", "ము") else (stem + "డు" if suf in ("డు", "ండు") else stem)
                        confidence = max(confidence, 0.74)
                        break

        gender = self._detect_gender(word, pos)
        if pos not in ("నామవాచకము", "సర్వనామము"):
            vibhakti = "—"

        sp = sandhi.split_text
        sr = sandhi.rule_text
        pb = sandhi.padabandham
        cs_parts = []
        if pb and pb != "—":
            cs_parts.append(pb)
        if sp:
            cs_parts.append(f"[{sp}]")
        if sr:
            cs_parts.append(f"({sr})")
        compound_col = " ".join(cs_parts) if cs_parts else "—"

        meaning_hint = (
            f"విడదీత: {sp} (సవరించవలెను)" if sp else "అర్థము నమోదు చేయవలెను"
        )
        # Mark unverified words without DB gloss as lower confidence so user notices them
        confidence = min(confidence, 0.62)

        return {
            "word": word,
            "root": root,
            "meaning": meaning_hint,
            "pos": pos,
            "etymology": etym,
            "gender": gender,
            "tense": tense,
            "number": number,
            "vibhakti": vibhakti,
            "sandhi_split": sp,
            "sandhi_rule": sr,
            "padabandham": pb,
            "compound_sandhi": compound_col,
            "confidence": round(confidence, 2),
            "is_user_verified": False,
        }

    def analyze_poem(
        self,
        raw_text: str,
        group_by_root: bool = False,
        alphabetical: bool = True,
        use_llm: bool = False,
    ) -> List[Dict[str, Any]]:
        """Analyze an entire poem and build the 10-column Concordance Table rows."""
        clean_lines, coords = tokenize_poem_with_coords(raw_text)
        if not coords:
            return []

        # Group coordinates by line for cross-word Sandhi Vicchēda
        lines_words: Dict[int, List[PoemWordCoord]] = OrderedDict()
        for c in coords:
            lines_words.setdefault(c.line_num, []).append(c)

        token_analyses: List[Tuple[PoemWordCoord, Dict[str, Any]]] = []
        for ln_num, ln_coords in lines_words.items():
            words = [c.word for c in ln_coords]
            sandhi_list = self.sandhi_engine.analyze_line_words(words)
            for c, s_an in zip(ln_coords, sandhi_list):
                morph = self._analyze_single_word(c.word, s_an, raw_text, use_llm=use_llm)
                token_analyses.append((c, morph))

        # Format positional index: `పాదం 2, పదం 4 [మొత్తం: 11]`
        def fmt_pos(c: PoemWordCoord) -> str:
            return f"పాదం {c.line_num}, పదం {c.word_in_line} [మొత్తం: {c.global_index}]"

        # Group repeated words (exact word or normalized root when group_by_root=True)
        grouped: Dict[str, Dict[str, Any]] = {}
        for c, morph in token_analyses:
            gkey = morph["root"] if group_by_root else morph["word"]
            pos_str = fmt_pos(c)
            if gkey not in grouped:
                row = dict(morph)
                if group_by_root and morph["root"] != morph["word"]:
                    row["word"] = f"{morph['root']} ({morph['word']})"
                    row["lookup_word"] = morph["word"]
                else:
                    row["lookup_word"] = morph["word"]
                row["positions"] = [pos_str]
                row["occurrence_count"] = 1
                grouped[gkey] = row
            else:
                grouped[gkey]["positions"].append(pos_str)
                grouped[gkey]["occurrence_count"] += 1

        rows: List[Dict[str, Any]] = []
        for row in grouped.values():
            row["position_index"] = " ; ".join(row["positions"])
            rows.append(row)

        if alphabetical:
            rows.sort(key=lambda r: telugu_sort_key(r["lookup_word"]))

        return rows
