"""Classical Telugu & Sanskrit Phoneme-Level Viterbi Sandhi Vicchēda Engine (Telugu output labels)."""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from db.database import LexiconDatabase
from nlp.chandas import ARASUNNA, COMBINING_CANDRABINDU, CONSONANTS, SUNNA, VIRAMA, VISARGA
from utils.paths import resource_path

_VOWEL_TO_PH: Dict[str, str] = {
    "అ": "a", "ఆ": "A", "ఇ": "i", "ఈ": "I", "ఉ": "u", "ఊ": "U",
    "ఋ": "R", "ౠ": "RR", "ఌ": "L", "ౡ": "LL",
    "ఎ": "e", "ఏ": "E", "ఐ": "ai", "ఒ": "o", "ఓ": "O", "ఔ": "au",
}
_MATRA_TO_PH: Dict[str, str] = {
    "ా": "A", "ి": "i", "ీ": "I", "ు": "u", "ూ": "U",
    "ృ": "R", "ౄ": "RR", "\u0C62": "L", "\u0C63": "LL",
    "ె": "e", "ే": "E", "ై": "ai", "ొ": "o", "ో": "O", "ౌ": "au",
}
_PH_TO_VOWEL = {v: k for k, v in _VOWEL_TO_PH.items()}
_PH_TO_MATRA = {v: k for k, v in _MATRA_TO_PH.items()}
_PH_VOWELS = set(_VOWEL_TO_PH.values())

_VOICED_CONS = {"గ", "ఘ", "ఙ", "జ", "ఝ", "ఞ", "డ", "ఢ", "ణ", "ద", "ధ", "న", "బ", "భ", "మ", "య", "ర", "ఱ", "ల", "ళ", "వ", "హ"}
_SARALA_UNVOICE = {"గ": "క", "జ": "చ", "డ": "ట", "ద": "త", "బ": "ప"}
_HAL_CODAS = {"త", "ద", "క", "గ", "ట", "డ", "ప", "బ", "న", "మ", "స", "శ", "ష", "ర", "ల"}

_CLASSICAL_STEMS: Set[str] = {
    "సంసేవిత", "సేవిత", "అంచత్", "పద", "పాద", "అంభోజ", "అంభోజు", "అంబుజ", "సరోజ",
    "కమల", "పద్మ", "కంజాత", "ఉత్పల", "చంపక", "రాజి", "రాజీ", "రాజ", "రాజు",
    "సుహృత్", "హృత్", "హృదయ", "తేజ", "తేజస్", "తేజః", "తేజో", "తేజు", "జయ", "విజయ",
    "ప్రాభవ", "ప్రభావ", "వైభవ", "ఉద్దామ", "ఉద్దాము", "ఉత్తమ", "ఉదయ", "ఉద్రేక", "ఉద్భవ",
    "కైవల్య", "వైకుంఠ", "పుర", "నగర", "నగరి", "ఆమూల", "మూల", "సౌధ", "మందార",
    "వన", "అంతర", "అమృత", "సరస్", "సరః", "ప్రాంత", "ఇందు", "చంద్ర", "కాంత", "కాంతి",
    "ఉపల", "పర్యంక", "రమ", "రమా", "వినోద", "వినోది", "ఆపన్న", "ప్రసన్న", "విహ్వల", "నాగ", "ఇంద్ర",
    "పాహి", "సంరంభ", "ఆరంభ", "రక్ష", "రక్షక", "ఏక", "భక్త", "పాలన", "కళ", "కళా",
    "దానవ", "స్తంభ", "కేళి", "లోల", "విలసత్", "దృగ్", "దృక్", "జాల", "సంభూత", "భూత",
    "నానా", "భవ", "అండ", "కుంభ", "మహా", "ఆనంద", "అంగన", "అంగనా", "డింభ",
    "శ్రీ", "వాణి", "వాణీ", "గిరిజ", "గిరిజా", "చిరాయ", "వక్షస్", "వక్షో", "ముఖ", "అంగ",
    "లోక", "స్థితి", "స్త్రీ", "పుంస", "యోగ", "వేద", "త్రయ", "మూర్తి", "త్రి", "పురుష",
    "సంపూజిత", "పూజిత", "సుర", "అసుర", "కంధర", "శ్రేయస్", "శ్రేయ", "శ్రేయసే",
    "అనంత", "లక్ష్మి", "లక్ష్మీ", "చిత్త", "నిత్య", "భక్తి", "ప్రేమ", "కరుణ", "దయ",
    "ధర్మ", "కర్మ", "సత్య", "పుణ్య", "పాప", "కథ", "కథా", "సార", "మతి", "బుద్ధి", "జ్ఞాన", "విద్య",
    "కోప", "కోపము", "శాంత", "శాంతము", "సంతోష", "సంతోషము", "దుఃఖ", "దుఃఖము", "స్వర్గ", "నరక",
    "శత్రువు", "మిత్రుడు", "చుట్టము", "తథ్యము", "సుమతి", "సుమతీ", "విశ్వద", "అభిరామ", "వేమ",
    "ఉప్పు", "కప్పురంబు", "కప్పురము", "ఒక్క", "పోలిక", "ఉండు", "చూడ", "రుచి", "జాడ", "వేఱు",
    "కమలాక్షు", "అర్చించు", "కరము", "శ్రీనాథు", "నాథ", "వర్ణించు", "జిహ్వ", "చూచు", "చూడ్కి",
    "శేష", "శాయి", "మ్రొక్కు", "శిరము", "మంచి", "మాట", "పలుకు", "మార్గ", "చరిత", "తెలివి",
    "అండ్రు", "అయా", "ఎపుడు", "ఎప్పుడు", "అప్పుడు", "ఏమి", "ఎన్ను", "వారు", "తప్పు", "తీపు", "ఎఱుగు",
    "అల", "దాపల", "నగరి", "సకల", "జన", "దేవ", "రామ", "కృష్ణ", "హరి", "శివ", "విష్ణు", "బ్రహ్మ",
    "కరుణా", "దయా", "జ్ఞాన", "భక్తి", "సంసార", "సాగర", "సముద్ర", "సింధు", "అర్ణవ", "తిమిర",
    "అంధకార", "దీప", "భాను", "సూర్య", "శశి", "చంద్రిక", "కౌముది", "సుధ", "మకరంద", "కుసుమ",
    "పల్లవ", "కిసలయ", "మాలిక", "హార", "కిరీట", "మకుట", "సింహాసన", "అలంకార", "సంగీత", "నాట్య",
    "కవిత్వ", "కావ్య", "ప్రబంధ", "శతక", "ఆశ్వాస", "పర్వ", "కాండ", "స్కంధ", "విశ్వరూప", "అవతార",
    "అయోధ్య", "ద్వారక", "హస్తినాపుర", "శ్రీశైల", "కాళహస్తి", "వేంకటాద్రి", "గోదావరి", "భాగీరథి",
}

_INFLECTION_TAILS = (
    "ంబులన్", "ంబులు", "ంబున", "ంబులో", "ంబు", "మ్ము", "ములన్", "ములు", "మున", "ములో", "మును", "మున్", "ము",
    "ించెదన్", "ించెను", "ింపగ", "ించుచున్", "ించుచు", "ించు", "ించి",
    "ుండు", "ుండె", "ుడు", "ుని", "ును", "ున్", "ులు", "ుల", "ున", "ులో", "ు",
    "ిని", "ికి", "ితో", "ిలో", "ియై", "ి",
    "లకున్", "లకు", "లను", "లన్", "లు", "ల్",
    "కున్", "కిన్", "కు", "కి", "తోడ", "తోన్", "తో", "చేతన్", "చేత", "లోన", "లోన్", "లో",
    "అందున్", "అందు", "నందునన్", "నందున్", "నందు", "వలన", "కొఱకు", "కొరకు", "సే",
    "యై", "ఐ", "యగు", "అగు", "ను", "ని", "న్", "ఁ", "ం", "ః", "ా", "ీ", "ే", "ో",
)

_SAMASA_HINTS: List[Tuple[str, str]] = [
    ("మహా", "కర్మధారయ సమాసము"),
    ("పరమ", "కర్మధారయ సమాసము"),
    ("పుణ్య", "కర్మధారయ సమాసము"),
    ("మంచి", "కర్మధారయ సమాసము"),
    ("దివ్య", "కర్మధారయ సమాసము"),
    ("నిర్మల", "కర్మధారయ సమాసము"),
    ("శ్రీ", "కర్మధారయ / తత్పురుష సమాసము"),
    ("సు", "కర్మధారయ / బహువ్రీహి సమాసము"),
    ("ద్వి", "ద్విగు సమాసము"),
    ("త్రి", "ద్విగు సమాసము"),
    ("చతుర్", "ద్విగు సమాసము"),
    ("పంచ", "ద్విగు సమాసము"),
    ("షట్", "ద్విగు సమాసము"),
    ("సప్త", "ద్విగు సమాసము"),
    ("అష్ట", "ద్విగు సమాసము"),
    ("నవ", "ద్విగు సమాసము"),
    ("దశ", "ద్విగు సమాసము"),
    ("శత", "ద్విగు సమాసము"),
    ("ప్రతి", "అవ్యయీభావ సమాసము"),
    ("యథా", "అవ్యయీభావ సమాసము"),
    ("ఆజన్మ", "అవ్యయీభావ సమాసము"),
    ("నిర్", "అవ్యయీభావ / బహువ్రీహి సమాసము"),
    ("అంభోజ", "రూపక / బహువ్రీహి సమాసము"),
    ("కమల", "రూపక / బహువ్రీహి సమాసము"),
    ("పద్మ", "రూపక / బహువ్రీహి సమాసము"),
    ("సాగర", "రూపక సమాసము"),
    ("సముద్ర", "రూపక సమాసము"),
    ("సింధు", "రూపక సమాసము"),
    ("దీప", "రూపక సమాసము"),
    ("లత", "రూపక సమాసము"),
    ("నాథ", "షష్ఠీ తత్పురుష సమాసము"),
    ("పతి", "షష్ఠీ తత్పురుష సమాసము"),
    ("రక్ష", "తత్పురుష సమాసము"),
    ("పుర", "తత్పురుష సమాసము"),
    ("వన", "షష్ఠీ తత్పురుష సమాసము"),
    ("మార్గ", "షష్ఠీ తత్పురుష సమాసము"),
    ("ఆలయ", "షష్ఠీ తత్పురుష సమాసము"),
    ("మందిర", "షష్ఠీ తత్పురుష సమాసము"),
    ("తిలక", "రూపక / తత్పురుష సమాసము"),
    ("భూషణ", "తత్పురుష సమాసము"),
    ("శేఖర", "బహువ్రీహి సమాసము"),
    ("లోచన", "బహువ్రీహి సమాసము"),
    ("నయన", "బహువ్రీహి సమాసము"),
    ("వదన", "బహువ్రీహి సమాసము"),
]


def telugu_to_phonemes(word: str) -> List[str]:
    word = unicodedata.normalize("NFC", word)
    phs: List[str] = []
    n = len(word)
    i = 0
    while i < n:
        ch = word[i]
        if ch in _VOWEL_TO_PH:
            phs.append(_VOWEL_TO_PH[ch])
        elif ch in CONSONANTS:
            phs.append(ch)
            nxt = word[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                i += 1
            elif nxt in _MATRA_TO_PH:
                phs.append(_MATRA_TO_PH[nxt])
                i += 1
            else:
                phs.append("a")
        elif ch in _MATRA_TO_PH:
            phs.append(_MATRA_TO_PH[ch])
        elif ch in (SUNNA, VISARGA, ARASUNNA, COMBINING_CANDRABINDU):
            phs.append(ch)
        elif ch != VIRAMA:
            phs.append(ch)
        i += 1
    return phs


def phonemes_to_telugu(phs: List[str]) -> str:
    out: List[str] = []
    n = len(phs)
    i = 0
    while i < n:
        p = phs[i]
        if p in CONSONANTS:
            out.append(p)
            nxt = phs[i + 1] if i + 1 < n else ""
            if nxt in _PH_VOWELS:
                if nxt != "a":
                    out.append(_PH_TO_MATRA[nxt])
                i += 1
            else:
                out.append(VIRAMA)
        elif p in _PH_VOWELS:
            out.append(_PH_TO_VOWEL[p])
        else:
            out.append(p)
        i += 1
    return unicodedata.normalize("NFC", "".join(out))


@dataclass
class SandhiAnalysis:
    surface: str
    components: List[str]
    rules: List[str] = field(default_factory=list)
    padabandham: str = "—"
    confidence: float = 0.75
    was_split: bool = False
    from_user_db: bool = False

    @property
    def split_text(self) -> str:
        return " + ".join(self.components) if self.was_split else ""

    @property
    def rule_text(self) -> str:
        return "; ".join(self.rules)


class TeluguSandhiEngine:
    """Hybrid Sandhi Vicchēda engine backed by SQLite user overrides + phoneme Viterbi DP."""

    def __init__(self, db: LexiconDatabase) -> None:
        self.db = db
        self.lexicon: Set[str] = set(_CLASSICAL_STEMS)
        # Enrich with permanent Chandamu-mined classical Telugu stems (lexicon_kb.json)
        kb_path = resource_path("nlp", "lexicon_kb.json")
        if kb_path.exists():
            try:
                lkb = json.loads(kb_path.read_text(encoding="utf-8"))
                self.lexicon.update(lkb.get("sandhi_stems", []))
                self.lexicon.update(lkb.get("tatsama_stems", [])[:400])
                self.lexicon.update(lkb.get("desya_words", [])[:300])
            except Exception:
                pass
        for entry in db.get_all_lexicon_entries():
            self.lexicon.add(entry["word"])
            if entry.get("root"):
                self.lexicon.add(entry["root"])
        self._cache: Dict[str, Tuple[float, bool]] = {}

    def _score_component(self, comp: str, span_phs: int, is_final: bool = False) -> Tuple[float, bool]:
        key = f"{comp}|{span_phs}|{'1' if is_final else '0'}"
        if key in self._cache:
            return self._cache[key]
        n = len(comp)
        if n == 0 or span_phs <= 0 or comp.startswith(VIRAMA):
            return -50.0, False
        if n == 1:
            res = (1.5, True) if comp in ("ఆ", "ఈ", "ఏ", "ఓ") else (-14.0, False)
            self._cache[key] = res
            return res

        short_pen = 1.8 if n == 2 else 0.0
        if comp in self.lexicon:
            res = (span_phs * 2.6 - short_pen, True)
            self._cache[key] = res
            return res

        best_infl = -1e9
        for tail in _INFLECTION_TAILS:
            if comp.endswith(tail) and len(comp) > len(tail) + 1:
                stem = comp[: -len(tail)]
                if len(stem) < 2:
                    continue
                for cand in (stem, stem + "ు", stem + "ము"):
                    if cand in self.lexicon:
                        rate = 2.45 if is_final else 2.05
                        val = span_phs * rate - short_pen
                        if val > best_infl:
                            best_infl = val
                        break
        if best_infl > -1e8:
            res = (best_infl, True)
            self._cache[key] = res
            return res

        if comp.endswith(VISARGA) and (comp[:-1] in self.lexicon or (len(comp) >= 4 and comp[:-2] in self.lexicon)):
            res = (span_phs * 2.55 - short_pen, True)
            self._cache[key] = res
            return res
        if comp.endswith(VIRAMA) and len(comp) >= 4 and (comp in self.lexicon or comp[:-1] in self.lexicon):
            res = (span_phs * 2.55 - short_pen, True)
            self._cache[key] = res
            return res

        score = -span_phs * (2.2 if n <= 3 else 0.65 if n <= 8 else 1.15)
        res = (score, False)
        self._cache[key] = res
        return res

    def _infer_padabandham(self, components: List[str], rules: List[str]) -> str:
        if len(components) < 2:
            return "—"
        joined = "".join(components)
        for cue, stype in _SAMASA_HINTS:
            if any(c.startswith(cue) or cue in c for c in components):
                return stype
        if any("సవర్ణదీర్ఘ" in r or "గుణ" in r or "విసర్గ" in r or "హల్" in r for r in rules):
            return "తత్పురుష / కర్మధారయ సమాసము"
        if any("ఉత్వ" in r or "ద్రుత" in r or "సరళాదేశ" in r for r in rules):
            return "నామ / క్రియా పదబంధము"
        return "సమాస పదబంధము"

    def split_word(self, word: str) -> SandhiAnalysis:
        clean = unicodedata.normalize("NFC", word.strip())

        # 1. Highest priority: check SQLite lexicon / user-saved override!
        db_row = self.db.get_word_entry(clean)
        if db_row and (db_row.get("sandhi_split") or db_row.get("is_user_defined")):
            sp = db_row.get("sandhi_split", "").strip()
            comps = [c.strip() for c in sp.split("+") if c.strip()] if sp else [clean]
            rules = [r.strip() for r in db_row.get("sandhi_rule", "").split(";") if r.strip()]
            return SandhiAnalysis(
                surface=clean,
                components=comps,
                rules=rules,
                padabandham=db_row.get("padabandham") or "—",
                confidence=0.99 if db_row.get("is_user_defined") else 0.94,
                was_split=len(comps) > 1 or bool(rules),
                from_user_db=bool(db_row.get("is_user_defined")),
            )

        if len(clean) < 4:
            return SandhiAnalysis(clean, [clean], confidence=0.95, was_split=False)

        # Āmrēḍita reduplication
        if len(clean) >= 6 and len(clean) % 2 == 0 and clean[: len(clean) // 2] == clean[len(clean) // 2 :]:
            h = len(clean) // 2
            return SandhiAnalysis(clean, [clean[:h], clean[h:]], ["ఆమ్రేడిత సంధి"], "ద్విరుక్త పదబంధము", 0.92, True)

        phs = telugu_to_phonemes(clean)
        n = len(phs)
        unsplit_s, unsplit_k = self._score_component(clean, n, is_final=True)
        if unsplit_k and len(clean) <= 8:
            return SandhiAnalysis(clean, [clean], confidence=0.96, was_split=False)

        memo: Dict[Tuple[int, Tuple[str, ...], int], Tuple[float, List[str], List[str], int]] = {}

        def solve(idx: int, pref: Tuple[str, ...], depth: int) -> Tuple[float, List[str], List[str], int]:
            k = (idx, pref, depth)
            if k in memo:
                return memo[k]
            rem_w = phonemes_to_telugu(list(pref) + phs[idx:])
            bs, bk = self._score_component(rem_w, n - idx, is_final=True)
            best = (bs, [rem_w], [], 1 if bk else 0)
            if depth >= 7 or (n - idx) < 3:
                memo[k] = best
                return best

            for j in range(idx + 2, n - 1):
                p = phs[j]
                prev_p = phs[j - 1]
                nxt_p = phs[j + 1] if j + 1 < n else ""
                trans: List[Tuple[List[str], int, Tuple[str, ...], str, float]] = []

                if p == "A":
                    trans.append((["a"], j + 1, ("a",), "సవర్ణదీర్ఘ సంధి (అ + అ → ఆ)", 1.5))
                    trans.append((["a"], j + 1, ("A",), "సవర్ణదీర్ఘ సంధి (అ + ఆ → ఆ)", 1.6))
                    trans.append((["A"], j + 1, ("a",), "సవర్ణదీర్ఘ సంధి (ఆ + అ → ఆ)", 1.6))
                elif p == "I":
                    trans.append((["i"], j + 1, ("i",), "సవర్ణదీర్ఘ సంధి (ఇ + ఇ → ఈ)", 1.6))
                    trans.append((["i"], j + 1, ("I",), "సవర్ణదీర్ఘ సంధి (ఇ + ఈ → ఈ)", 1.6))
                elif p == "U":
                    trans.append((["u"], j + 1, ("u",), "సవర్ణదీర్ఘ సంధి (ఉ + ఉ → ఊ)", 1.6))
                elif p == "E":
                    trans.append((["a"], j + 1, ("i",), "గుణ సంధి (అ + ఇ → ఏ)", 1.55))
                    trans.append((["a"], j + 1, ("I",), "గుణ సంధి (అ + ఈ → ఏ)", 1.55))
                elif p == "O":
                    trans.append((["a"], j + 1, ("u",), "గుణ సంధి (అ + ఉ → ఓ)", 1.5))
                    trans.append((["a"], j + 1, ("U",), "గుణ సంధి (అ + ఊ → ఓ)", 1.65))
                    if nxt_p in _VOICED_CONS:
                        trans.append((["a", VISARGA], j + 1, (), "విసర్గ ఉత్వ సంధి (అః + హల్లు → ఓ)", 1.45))
                elif p == "ai":
                    trans.append((["a"], j + 1, ("E",), "వృద్ధి సంధి (అ + ఏ → ఐ)", 1.7))
                elif p == "au":
                    trans.append((["a"], j + 1, ("O",), "వృద్ధి సంధి (అ + ఓ → ఔ)", 1.75))

                if p == "య" and prev_p in CONSONANTS and nxt_p in _PH_VOWELS:
                    trans.append((["i"], j + 1, (), "యణాదేశ సంధి (ఇ + అచ్చు → య)", 1.65))
                elif p == "వ" and prev_p in CONSONANTS and nxt_p in _PH_VOWELS:
                    trans.append((["u"], j + 1, (), "యణాదేశ సంధి (ఉ + అచ్చు → వ)", 1.65))
                elif p == "య" and prev_p in _PH_VOWELS and nxt_p in _PH_VOWELS:
                    trans.append(([], j + 1, (), "యడాగమ సంధి", 1.95))

                if p in CONSONANTS and prev_p in (_PH_VOWELS | {SUNNA, VISARGA}):
                    trans.append(([], j, (), "సమాస సంయోగము", 1.85))
                if p in CONSONANTS and prev_p in _HAL_CODAS:
                    trans.append(([], j, (), f"హల్ సంధి ({prev_p}్ + {p})", 1.55))

                if prev_p in ("శ", "ష", "స") and p in ("శ", "ష", "స", "చ", "ఛ", "త", "థ") and j - 1 > idx:
                    lw_v = phonemes_to_telugu(list(pref) + phs[idx : j - 1] + [VISARGA])
                    ls_v, lk_v = self._score_component(lw_v, j - idx, is_final=False)
                    if lk_v:
                        rs, rc, rr, rk = solve(j, (), depth + 1)
                        if ls_v + rs - 1.55 > best[0]:
                            best = (ls_v + rs - 1.55, [lw_v] + rc, [f"విసర్గ శ్చుత్వ/సత్వ సంధి (ః + {p})"] + rr, 1 + rk)

                if p in _PH_VOWELS and prev_p in CONSONANTS and p != "a":
                    trans.append((["u"], j, (), "ఉత్వ సంధి (ఉ + అచ్చు)", 2.1))
                    trans.append((["i"], j, (), "ఇత్వ సంధి (ఇ + అచ్చు)", 2.4))
                if p == "న" and prev_p in _PH_VOWELS and nxt_p in _PH_VOWELS and nxt_p != "a":
                    trans.append((["న"], j + 1, (), "ద్రుతప్రకృతిక సంధి (న్ + అచ్చు)", 1.8))

                for l_tail, nxt_i, nxt_p_tup, r_name, cost in trans:
                    l_phs = list(pref) + phs[idx:j] + l_tail
                    if len(l_phs) < 2:
                        continue
                    lw = phonemes_to_telugu(l_phs)
                    if len(lw) < 2:
                        continue
                    l_span = max(1, (j + 1 - idx) if nxt_i > j else (j - idx))
                    ls, lk = self._score_component(lw, l_span, is_final=False)
                    if (not lk and len(lw) <= 3) or ls < -4.5:
                        continue
                    rs, rc, rr, rk = solve(nxt_i, nxt_p_tup, depth + 1)
                    if not lk and rk == 0:
                        continue
                    tot = ls + rs - cost
                    if tot > best[0]:
                        best = (tot, [lw] + rc, [r_name] + rr, (1 if lk else 0) + rk)

            memo[k] = best
            return best

        best_s, comps, rules, known_cnt = solve(0, (), 0)
        if len(comps) > 1 and best_s > unsplit_s + 0.5:
            conf = round(min(0.96, 0.50 + 0.44 * (known_cnt / len(comps))), 2)
            pb = self._infer_padabandham(comps, rules)
            return SandhiAnalysis(clean, comps, rules, pb, conf, True)

        return SandhiAnalysis(clean, [clean], [], "—", 0.92 if unsplit_k else 0.52, False)

    def analyze_line_words(self, words: List[str]) -> List[SandhiAnalysis]:
        """Run cross-word Druta/Saralādēśa sandhi + intra-word Viterbi Sandhi across a poetic line."""
        n = len(words)
        adj = list(words)
        notes = [""] * n

        for i in range(1, n):
            w = unicodedata.normalize("NFC", adj[i])
            prev = unicodedata.normalize("NFC", adj[i - 1])
            # Skip cross-word rewriting if exact word is already in DB
            if self.db.get_word_entry(w):
                continue
            phs = telugu_to_phonemes(w)
            if prev.endswith((ARASUNNA, COMBINING_CANDRABINDU, "న్", SUNNA)) and phs and phs[0] in _SARALA_UNVOICE:
                unv = _SARALA_UNVOICE[phs[0]]
                cand = phonemes_to_telugu([unv] + phs[1:])
                r_orig = self.split_word(w)
                r_cand = self.split_word(cand)
                s0, k0 = self._score_component(r_orig.components[0], len(telugu_to_phonemes(r_orig.components[0])), len(r_orig.components) == 1)
                s1, k1 = self._score_component(r_cand.components[0], len(telugu_to_phonemes(r_cand.components[0])), len(r_cand.components) == 1)
                if k1 and (not k0 or s1 > s0 + 0.5):
                    adj[i] = cand
                    notes[i] = f"సరళాదేశ సంధి ({unv} → {phs[0]})"
                    if prev.endswith((ARASUNNA, COMBINING_CANDRABINDU)):
                        adj[i - 1] = prev[:-1] + "న్"
                        notes[i - 1] = "ద్రుతప్రకృతిక సంధి (ఁ → న్)"
                    continue

            if len(phs) >= 4 and phs[0] == "న" and phs[1] in _PH_VOWELS:
                stripped = phonemes_to_telugu(phs[1:])
                r_orig = self.split_word(w)
                r_str = self.split_word(stripped)
                s0, k0 = self._score_component(r_orig.components[0], len(telugu_to_phonemes(r_orig.components[0])), len(r_orig.components) == 1)
                s1, k1 = self._score_component(r_str.components[0], len(telugu_to_phonemes(r_str.components[0])), len(r_str.components) == 1)
                if k1 and not k0 and s1 > s0 + 2.0:
                    adj[i] = stripped
                    notes[i] = "ద్రుతప్రకృతిక సంధి (న్ + అచ్చు)"

        out: List[SandhiAnalysis] = []
        for i in range(n):
            res = self.split_word(adj[i])
            res.surface = words[i]
            if notes[i]:
                res.was_split = True
                if notes[i] not in res.rules:
                    res.rules = [notes[i]] + res.rules
                if res.padabandham == "—":
                    res.padabandham = self._infer_padabandham(res.components, res.rules)
            out.append(res)
        return out
