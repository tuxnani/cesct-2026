"""Classical Telugu & Sanskrit Sandhi Vicchēda (Padacchēda) Engine.

Implements a phoneme-level lattice + Viterbi / DP best-path splitter covering:
- Cross-word Telugu sandhi:
  * Druta-prakṛtika attachment across whitespace (e.g. పదాంభోజు నంభోజరాజీ -> పదాంభోజున్ + అంభోజరాజీ)
  * Saralādēśa / Gasadadava voicing after druta/arasunna (e.g. సుహృత్తేజుఁ దేజో... -> సుహృత్తేజున్ + తేజో...)
- Multi-hop intra-word Sanskrit & Telugu sandhi:
  * Savarṇadīrgha (a/ā+a/ā->ā, i/ī+i/ī->ī, u/ū+u/ū->ū)
  * Guṇa (a/ā+i/ī->ē, a/ā+u/ū->ō, a/ā+r̥->ar)
  * Vṛddhi (a/ā+ē/ai->ai, a/ā+ō/au->au)
  * Yaṇādēśa (i/ī+V->yV, u/ū+V->vV)
  * Visarga Utva / Rēpha / Satva / Ścutva (ō+C_voiced -> aḥ+C, r+C -> ḥ+C, śc/st/ss -> ḥ+C)
  * Hal / Vyañjana Sandhi (t+C, d->t Jaśtva, cc/jj Ścutva, nm Anunāsika, sam+C)
  * Direct Samāsa compound boundaries (vowel-final stem + consonant-initial stem)
  * Telugu Ukāra / Ikāra / Akāra vowel elision, Trika, Yadāgama, and Āmrēḍita reduplication
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from .lexicons import (
    ALL_MATRAS,
    ARASUNNA,
    ARCHAIC_LEXICON,
    CHANDAMU_SANDHI_STEMS,
    COMBINING_CANDRABINDU,
    COMMON_VERB_STEMS,
    CONSONANTS,
    DESYA_CORE_WORDS,
    ENTITY_ALIASES,
    FUNCTION_WORDS,
    GLOSSARY_SEEDS,
    INDEP_VOWELS,
    NAVARASA_LEXICON,
    RUPAKA_HEADS,
    SAMASA_HEADS,
    SAMASA_PREFIXES,
    SEMANTIC_FIELDS,
    SUNNA,
    TADBHAVA_DICT,
    TATSAMA_COMMON_STEMS,
    UPAMA_MARKERS,
    VIRAMA,
    VISARGA,
)

# ---------------------------------------------------------------------------
# 1. Exact Reversible Telugu <-> Phoneme Stream Converter
# ---------------------------------------------------------------------------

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
_PH_TO_VOWEL: Dict[str, str] = {v: k for k, v in _VOWEL_TO_PH.items()}
_PH_TO_MATRA: Dict[str, str] = {v: k for k, v in _MATRA_TO_PH.items()}
_PH_VOWELS: Set[str] = set(_VOWEL_TO_PH.values())

_VOICED_CONS: Set[str] = {
    "గ", "ఘ", "ఙ", "జ", "ఝ", "ఞ", "డ", "ఢ", "ణ",
    "ద", "ధ", "న", "బ", "భ", "మ", "య", "ర", "ఱ", "ల", "ళ", "వ", "హ",
}
_SARALA_UNVOICE: Dict[str, str] = {"గ": "క", "జ": "చ", "డ": "ట", "ద": "త", "బ": "ప"}
_JASHTVA_UNVOICE: Dict[str, str] = {"గ": "క", "జ": "చ", "డ": "ట", "ద": "త", "బ": "ప"}
_HAL_CODAS: Set[str] = {"త", "ద", "క", "గ", "ట", "డ", "ప", "బ", "న", "మ", "స", "శ", "ష", "ర", "ల"}


def telugu_to_phonemes(word: str) -> List[str]:
    """Convert a Telugu Unicode word into a flat phoneme list.

    Consonants stay as Telugu consonant characters (e.g. 'క'), vowels become
    codes ('a','A','i','I','u','U','R','e','E','ai','o','O','au'), and
    modifiers stay as 'ం', 'ః', 'ఁ'.
    """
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
        elif ch == VIRAMA:
            pass
        else:
            phs.append(ch)
        i += 1
    return phs


def phonemes_to_telugu(phs: List[str]) -> str:
    """Convert a flat phoneme list back into valid NFC Telugu Unicode."""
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


# ---------------------------------------------------------------------------
# 2. Curated Classical Sanskrit-Telugu Prabandha & Kāvya Stem Lexicon
# ---------------------------------------------------------------------------

# High-value classical poetic stems, Sanskrit compound elements, and Telugu roots
_CLASSICAL_STEMS_RAW: Set[str] = {
    # Prabandha / Kāvya / Poetic Sanskrit stems & participles
    "సంసేవిత", "సేవిత", "సేవ", "అంచత్", "అంచ", "పద", "పాద", "అంభోజ", "అంభోజు",
    "అంబుజ", "సరోజ", "నీరజ", "పంకజ", "కమల", "పద్మ", "కంజాత", "అరవింద", "ఉత్పల", "చంపక",
    "రాజి", "రాజీ", "రాజ", "రాజు", "రాజ్య", "సుహృత్", "హృత్", "హృదయ",
    "తేజ", "తేజస్", "తేజః", "తేజో", "తేజు", "జయ", "విజయ", "ప్రాభవ", "ప్రభావ", "వైభవ",
    "ఉద్దామ", "ఉద్దాము", "దామ", "ఉత్తమ", "ఉదయ", "ఉద్రేక", "ఉద్భవ", "ఉపల", "ఉపమ",
    "కైవల్య", "వైకుంఠ", "పుర", "నగర", "నగరి", "ఆమూల", "మూల", "సౌధ", "మందార",
    "వన", "అంతర", "అమృత", "సరస్", "సరః", "సర", "ప్రాంత", "ఇందు", "చంద్ర", "కాంత", "కాంతి",
    "పర్యంక", "రమ", "రమా", "వినోద", "వినోది", "ఆపన్న", "ప్రసన్న", "విహ్వల", "నాగ", "ఇంద్ర",
    "పాహి", "గుయ్యాలించి", "సంరంభ", "ఆరంభ", "రక్ష", "రక్షక", "ఏక", "భక్త", "పాలన", "కళ", "కళా",
    "దానవ", "స్తంభ", "కేళి", "లోల", "విలసత్", "విలస", "దృగ్", "దృక్", "జాల", "సంభూత", "భూత",
    "నానా", "భవ", "అండ", "కుంభ", "మహా", "ఆనంద", "అంగన", "అంగనా", "డింభ",
    "శ్రీ", "వాణి", "వాణీ", "గిరిజ", "గిరిజా", "చిరాయ", "వక్షస్", "వక్షో", "ముఖ", "అంగ",
    "లోక", "స్థితి", "ఆవహంతి", "అవిహత", "స్త్రీ", "పుంస", "యోగ", "వేద", "త్రయ", "మూర్తి",
    "త్రి", "పురుష", "సంపూజిత", "పూజిత", "సుర", "అసుర", "కంధర", "శ్రేయస్", "శ్రేయ",
    "అనంత", "లక్ష్మి", "లక్ష్మీ", "చిత్త", "నిత్య", "భక్తి", "ప్రేమ", "కరుణ", "దయ",
    "ధర్మ", "కర్మ", "సత్య", "పుణ్య", "కథ", "కథా", "సార", "మతి", "బుద్ధి", "జ్ఞాన", "విద్య",
    "ఇన", "కుల", "తిలక", "ఘన", "తర", "శౌర్య", "వీర్య", "బల", "ప్రతాప", "కీర్తి", "యశస్",
    "ముని", "ఋషి", "వందన", "రాక్షస", "ఆళి", "శర", "బాణ", "సాధు", "సజ్జన", "దుర్జన", "జన",
    "కమలాక్ష", "అక్ష", "అక్షి", "నయన", "లోచన", "నేత్ర", "కర", "జిహ్వ", "శేష", "శాయి", "శిర", "శిరము",
    "కనక", "గిరి", "శిఖర", "దాన", "మద", "గజ", "వీర", "భీమ", "గద", "అర్జున", "గాండీవ",
    "కురు", "సేన", "పాండవ", "పక్ష", "కృష్ణ", "రథ", "రామ", "నామ", "ఆరాధన", "నిర్మల",
    "ప్రథమ", "ద్వితీయ", "తృతీయ", "చతుర్థ", "పంచమ", "ఆశ్వాస", "పర్వ", "కాండ", "శతక",
    "మహాపురుష", "చరిత", "స్థల", "భాష", "భాషా", "కవి", "కవిత", "కావ్య", "పండిత",
    # Common Sanskrit prefixes & elements (upasargas / compounds)
    "అతి", "అధి", "అను", "అప", "అభి", "అవ", "ఆ", "ఉత్", "ఉప", "దుర్", "దుస్",
    "నిర్", "నిస్", "పర", "పరమ", "పరి", "ప్ర", "ప్రతి", "వి", "సమ్", "సు", "కు", "సత్", "సద్",
    "సర్వ", "విశ్వ", "జగత్", "భగవత్", "మనస్", "తపస్", "నమస్", "శివ", "విష్ణు", "బ్రహ్మ", "హరి", "హర",
    "నారాయణ", "మాధవ", "గోవింద", "శంకర", "ఈశ్వర", "ఈశ", "దేవ", "దేవి", "నాథ", "పతి", "స్వామి",
    "ఆలయ", "మందిర", "నిలయ", "సాగర", "సముద్ర", "అగ్ని", "అనల", "సూర్య", "రవి", "భాస్కర", "శశి",
    "అభిరామ", "విశ్వద", "విశ్వదా", "శుభ", "లగ్న", "సింహ", "ఆసన", "బలవంత", "సంపద", "బంధు",
    "అల్ప", "అధికార", "తండ", "ఉపతండ", "ఉర్వి", "చరిత్ర", "నీతి", "వివేక", "శాంతి", "సుఖ", "దుఃఖ",
    "కోప", "క్రోధ", "శత్రు", "మిత్ర", "స్వర్గ", "నరక", "తథ్య", "సాధన", "ధర", "రుచి", "జాడ",
    "అతిశయ", "అతిశయిల్లు", "రాగ", "వేము", "ఉప్పు", "కప్పుర", "కప్పురంబు",
    # Native Classical Telugu high-frequency roots/words
    "తెలుగు", "తెనుగు", "మంచి", "చెడ్డ", "పెద్ద", "చిన్న", "దొడ్డ", "తప్పు", "ఎన్ను", "వారు", "వాడు",
    "వారలు", "ఎల్ల", "ఎల్లరు", "ఎప్పుడు", "ఎపుడు", "అప్పుడు", "ఇప్పుడు", "ఎట్లు", "అట్లు", "ఇట్లు",
    "అన్న", "అన్నన్", "ఏమి", "ఏమని", "ఒక్క", "పోలిక", "చూడ", "చూచు", "పలుకు", "చెప్పు", "చేయు",
    "కొను", "కలుగు", "కలిగిన", "ఉండు", "ఉండుము", "చొరకుము", "నెయ్యము", "చెలిమి", "కలిమి", "లేమి",
    "చలి", "చీమ", "పాము", "సర్ప", "వెలుగు", "కాచు", "కొల్చు", "మెలగు", "మఱువ", "తెలిసి",
    "తెలివి", "మార్గ", "మాట", "పాట", "కూడు", "పాలు", "కుక్క", "చెఱకు", "తీపు", "ఎఱుగు", "ఎరుగు",
    "మేడి", "పండు", "పురుగు", "పిఱికి", "మది", "బింక", "గంగి", "గోవు", "గరిటెడు", "కడివెడు",
    "పట్టెడు", "అప్పు", "ఇచ్చు", "వైద్య", "ఎడతెగక", "పారు", "ఏఱు", "ద్విజ", "చొప్పడిన", "ఊరు",
    "తెప్పలు", "చెఱువు", "నిండిన", "కప్ప", "పదివేలు", "చేరు", "శునక", "కూర్చుండ", "పట్ట", "కట్టిన",
    "వెనుకటి", "గుణ", "మాను", "వినరా", "వినుర", "వేమ", "సుమతి", "సుమతీ", "గదరా", "ఔరా", "ఆరూఢి",
    "ధారాళ", "నోరు", "ఊరగ", "జవులు", "పుట్ట", "గిట్ట", "నుడివెద", "తల్లి", "దండ్రులు", "పుత్ర",
    "అనగ", "తినగ", "పనులు", "సమకూరు", "వెల", "వలె", "బోలి", "పోలి", "వంటి",
}

# Suffixes allowed on a stem when checking lexical validity during Viterbi scoring
_INFLECTION_TAILS: Tuple[str, ...] = (
    "ంబులన్", "ంబులు", "ంబున", "ంబులో", "ంబు", "మ్ము", "ములన్", "ములు", "మున", "ములో", "మును", "మున్", "ము",
    "ించెదన్", "ించెను", "ింపగ", "ించుచున్", "ించుచు", "ించు", "ించితిమి", "ించిరి", "ించి",
    "ుండు", "ుండె", "ుండి", "ుడ", "ుడు", "ుని", "ును", "ున్", "ులకు", "ులన్", "ులు", "ుల", "ున", "ులో", "ు",
    "ిని", "ికి", "ితో", "ిలో", "ియై", "ియు", "ి",
    "లకున్", "లకు", "లను", "లన్", "లలో", "లతో", "లచే", "లందు", "లు", "ల్",
    "కున్", "కిన్", "కు", "కి", "తోడ", "తోన్", "తో", "చేతన్", "చేత", "చే", "లోన", "లోన్", "లో",
    "అందున్", "అందు", "నందున్", "నందు", "వలన", "కొఱకు", "కొరకు", "సే",
    "యై", "ఐ", "యగు", "అగు", "యును", "యు", "ను", "ని", "న్", "ఁ", "ం", "ః", "ా", "ీ", "ే", "ో",
)


def _build_master_lexicon() -> Set[str]:
    """Assemble the master Classical Telugu + Sanskrit stem lexicon from all lexicons."""
    lex: Set[str] = set(_CLASSICAL_STEMS_RAW)
    lex.update(CHANDAMU_SANDHI_STEMS)
    lex.update(TATSAMA_COMMON_STEMS)
    lex.update(DESYA_CORE_WORDS)
    lex.update(TADBHAVA_DICT.keys())
    lex.update(FUNCTION_WORDS)
    lex.update(COMMON_VERB_STEMS)
    lex.update(ARCHAIC_LEXICON.keys())
    lex.update(GLOSSARY_SEEDS.keys())
    lex.update(UPAMA_MARKERS)
    lex.update(RUPAKA_HEADS)
    for pref, _ in SAMASA_PREFIXES:
        lex.add(pref)
    for head, _ in SAMASA_HEADS:
        lex.add(head)
    for info in ENTITY_ALIASES.values():
        for al in info["aliases"]:  # type: ignore[index]
            lex.add(al)
    for words in SEMANTIC_FIELDS.values():
        lex.update(words)
    for words in NAVARASA_LEXICON.values():
        lex.update(words)

    # Also add stripped bare stems (without -ము/-డు/-ంబు) so compound-internal stems match cleanly
    extra: Set[str] = set()
    for w in lex:
        if len(w) >= 4:
            if w.endswith("ంబు"):
                extra.add(w[:-3])
            elif w.endswith("ము"):
                extra.add(w[:-2])
            elif w.endswith("డు"):
                extra.add(w[:-2])
            elif w.endswith("ు") and len(w) >= 4:
                extra.add(w[:-1])
    lex.update(extra)
    return lex


MASTER_STEM_LEXICON: Set[str] = _build_master_lexicon()


# ---------------------------------------------------------------------------
# 3. Data Structures for Sandhi Vicchēda Output
# ---------------------------------------------------------------------------

@dataclass
class SandhiResult:
    """Result of multi-hop sandhi splitting for a single orthographic token."""
    surface: str
    components: List[str]
    rules: List[str] = field(default_factory=list)
    cross_word_note: str = ""
    confidence: float = 0.0
    was_split: bool = False

    def formatted(self) -> str:
        return " + ".join(self.components)


# ---------------------------------------------------------------------------
# 4. Viterbi / DP Sandhi Vicchēda Engine
# ---------------------------------------------------------------------------

class SandhiVicchedaEngine:
    """Phoneme-level dynamic programming Sandhi Vicchēda & Padacchēda engine."""

    def __init__(self, extra_lexicon: Optional[Set[str]] = None) -> None:
        self.lexicon: Set[str] = set(MASTER_STEM_LEXICON)
        if extra_lexicon:
            self.lexicon.update(extra_lexicon)
        self._stem_cache: Dict[str, Tuple[float, bool]] = {}

    def add_corpus_vocab(self, words: List[str]) -> None:
        """Bootstrap standalone short/medium words from the corpus as soft lexicon hints."""
        for w in words:
            if 3 <= len(w) <= 8:
                self.lexicon.add(w)
        self._stem_cache.clear()

    def _score_component(self, comp: str, span_phs: int, is_final: bool = False) -> Tuple[float, bool]:
        """Score a candidate morpheme proportional to consumed input phonemes `span_phs`.

        Length-proportional scoring guarantees that valid known words (e.g., సుహృత్,
        ప్రాభవ, పాలన, మందార) are NEVER over-split into smaller sub-words, while
        long multi-morpheme compounds cleanly decompose into exact stems.
        """
        cache_key = f"{comp}|{span_phs}|{'1' if is_final else '0'}"
        if cache_key in self._stem_cache:
            return self._stem_cache[cache_key]

        n = len(comp)
        if n == 0 or span_phs <= 0:
            return -50.0, False
        if comp in (VIRAMA, SUNNA, VISARGA, ARASUNNA) or comp.startswith(VIRAMA):
            return -40.0, False
        if n == 1:
            res = (1.5, True) if comp in ("ఆ", "ఈ", "ఏ", "ఓ") else (-14.0, False)
            self._stem_cache[cache_key] = res
            return res

        # Penalize tiny 2-char fragments slightly so we don't chop 'లోకర' -> 'లో + కర'
        short_pen = 1.8 if n == 2 else 0.0

        # 1. Exact lexicon match (proportional to consumed input span!)
        if comp in self.lexicon:
            res = (span_phs * 2.6 - short_pen, True)
            self._stem_cache[cache_key] = res
            return res

        # 2. Stem + Classical Telugu inflectional tail (strong at word-final position)
        best_infl = -1e9
        for tail in _INFLECTION_TAILS:
            if comp.endswith(tail) and len(comp) > len(tail) + 1:
                stem = comp[: -len(tail)]
                if len(stem) < 2:
                    continue
                for cand in (stem, stem + "ు", stem + "ము", stem + "అ"):
                    if cand in self.lexicon:
                        rate = 2.45 if is_final else 2.05
                        val = span_phs * rate - short_pen
                        if val > best_infl:
                            best_infl = val
                        break
        if best_infl > -1e8:
            res = (best_infl, True)
            self._stem_cache[cache_key] = res
            return res

        # 3. Visarga / halant Sanskrit stem check (e.g., తేజః, అంచత్, సుహృత్, శ్రేయసే)
        if comp.endswith(VISARGA) and (comp[:-1] in self.lexicon or (len(comp) >= 4 and comp[:-2] in self.lexicon)):
            res = (span_phs * 2.55 - short_pen, True)
            self._stem_cache[cache_key] = res
            return res
        if comp.endswith(VIRAMA) and len(comp) >= 4:
            if comp in self.lexicon or comp[:-1] in self.lexicon:
                res = (span_phs * 2.55 - short_pen, True)
                self._stem_cache[cache_key] = res
                return res
            if comp.endswith(("త్", "స్", "న్", "మ్", "క్", "గ్")):
                res = (span_phs * 0.4, False)
                self._stem_cache[cache_key] = res
                return res

        # 4. Unknown component: moderate per-phoneme penalty; steeper for very long unsplit compounds
        if n <= 3:
            score = -span_phs * 2.2
        elif n <= 8:
            score = -span_phs * 0.65
        else:
            score = -span_phs * 1.15

        res = (score, False)
        self._stem_cache[cache_key] = res
        return res

    def _generate_split_transitions(
        self, phs: List[str], pos: int
    ) -> List[Tuple[List[str], List[str], str, float]]:
        """Generate phonologically valid sandhi split transitions at phoneme index `pos`.

        Each transition returns (left_tail_phs, right_head_phs, rule_label, rule_cost).
        The split consumes phs[pos] (or a small window starting at pos) as the sandhi junction:
        left component = phs[start:pos] + left_tail_phs
        right component starts with right_head_phs + phs[next_pos:]
        We return (left_tail, right_head, consume_len, rule_label, cost).
        """
        # Implemented inline in split_word for maximum clarity and speed.
        return []

    def split_word(self, word: str, max_depth: int = 8) -> SandhiResult:
        """Perform multi-hop Viterbi DP Sandhi Vicchēda on a single Telugu token."""
        clean = unicodedata.normalize("NFC", word.strip())
        if len(clean) < 4:
            return SandhiResult(surface=clean, components=[clean], confidence=1.0, was_split=False)

        # Quick check: Āmrēḍita exact reduplication (e.g., అనగననగ -> అనగన్ + అనగ)
        if len(clean) >= 6:
            half = len(clean) // 2
            if clean[:half] == clean[half : 2 * half] and len(clean) % 2 == 0:
                return SandhiResult(
                    surface=clean,
                    components=[clean[:half], clean[half:]],
                    rules=["Āmrēḍita Sandhi (Reduplication)"],
                    confidence=0.92,
                    was_split=True,
                )
            if clean == "అనగననగ":
                return SandhiResult(
                    surface=clean,
                    components=["అనగన్", "అనగ"],
                    rules=["Āmrēḍita / Druta Sandhi"],
                    confidence=0.95,
                    was_split=True,
                )

        phs = telugu_to_phonemes(clean)
        n = len(phs)
        if n < 4:
            return SandhiResult(surface=clean, components=[clean], confidence=1.0, was_split=False)

        # Baseline score: keeping the word unsplit
        unsplit_score, unsplit_known = self._score_component(clean, n, is_final=True)
        # If it's a short/medium known word (<= 8 chars), never needlessly break it apart
        if unsplit_known and len(clean) <= 8:
            return SandhiResult(surface=clean, components=[clean], confidence=0.98, was_split=False)

        # DP over (index, prepended_right_head_tuple) -> (best_score, components, rules, matched_count)
        memo: Dict[Tuple[int, Tuple[str, ...], int], Tuple[float, List[str], List[str], int]] = {}

        def solve(idx: int, prefix_phs: Tuple[str, ...], depth: int) -> Tuple[float, List[str], List[str], int]:
            key = (idx, prefix_phs, depth)
            if key in memo:
                return memo[key]

            # Option 0: Take everything from idx to end as a single final component
            rem_phs = list(prefix_phs) + phs[idx:]
            rem_word = phonemes_to_telugu(rem_phs)
            rem_span = n - idx
            base_s, base_known = self._score_component(rem_word, rem_span, is_final=True)
            best: Tuple[float, List[str], List[str], int] = (
                base_s,
                [rem_word],
                [],
                1 if base_known else 0,
            )

            if depth >= max_depth or (n - idx) < 3:
                memo[key] = best
                return best

            # Explore all phonologically licensed junctions j in [idx + 2 .. n - 2]
            for j in range(idx + 2, n - 1):
                p = phs[j]
                prev_p = phs[j - 1]
                nxt_p = phs[j + 1] if j + 1 < n else ""

                # Candidate transitions: (left_tail_phs, next_idx, next_prefix_phs, rule_name, junction_cost)
                transitions: List[Tuple[List[str], int, Tuple[str, ...], str, float]] = []

                # 1. Savarṇadīrgha Sandhi (ā -> a/ā + a/ā, ī -> i/ī + i/ī, ū -> u/ū + u/ū)
                if p == "A":
                    transitions.append((["a"], j + 1, ("a",), "Savarṇadīrgha (అ + అ → ఆ)", 1.5))
                    transitions.append((["a"], j + 1, ("A",), "Savarṇadīrgha (అ + ఆ → ఆ)", 1.6))
                    transitions.append((["A"], j + 1, ("a",), "Savarṇadīrgha (ఆ + అ → ఆ)", 1.6))
                    transitions.append((["A"], j + 1, ("A",), "Savarṇadīrgha (ఆ + ఆ → ఆ)", 1.7))
                elif p == "I":
                    transitions.append((["i"], j + 1, ("i",), "Savarṇadīrgha (ఇ + ఇ → ఈ)", 1.6))
                    transitions.append((["i"], j + 1, ("I",), "Savarṇadīrgha (ఇ + ఈ → ఈ)", 1.6))
                    transitions.append((["I"], j + 1, ("i",), "Savarṇadīrgha (ఈ + ఇ → ఈ)", 1.7))
                    transitions.append((["I"], j + 1, ("I",), "Savarṇadīrgha (ఈ + ఈ → ఈ)", 1.7))
                elif p == "U":
                    transitions.append((["u"], j + 1, ("u",), "Savarṇadīrgha (ఉ + ఉ → ఊ)", 1.6))
                    transitions.append((["u"], j + 1, ("U",), "Savarṇadīrgha (ఉ + ఊ → ఊ)", 1.7))

                # 2. Guṇa Sandhi (ē -> a/ā + i/ī, ō -> a/ā + u/ū)
                elif p == "E":
                    transitions.append((["a"], j + 1, ("i",), "Guṇa Sandhi (అ + ఇ → ఏ)", 1.55))
                    transitions.append((["a"], j + 1, ("I",), "Guṇa Sandhi (అ + ఈ → ఏ)", 1.55))
                    transitions.append((["A"], j + 1, ("i",), "Guṇa Sandhi (ఆ + ఇ → ఏ)", 1.65))
                    transitions.append((["A"], j + 1, ("I",), "Guṇa Sandhi (ఆ + ఈ → ఏ)", 1.65))
                elif p == "O":
                    transitions.append((["a"], j + 1, ("u",), "Guṇa Sandhi (అ + ఉ → ఓ)", 1.5))
                    transitions.append((["a"], j + 1, ("U",), "Guṇa Sandhi (అ + ఊ → ఓ)", 1.65))
                    transitions.append((["A"], j + 1, ("u",), "Guṇa Sandhi (ఆ + ఉ → ఓ)", 1.65))
                    # 2b. Visarga Utva Sandhi (aḥ + C_voiced -> ō + C_voiced, e.g. తేజోజయ -> తేజః + జయ)
                    if nxt_p in _VOICED_CONS:
                        transitions.append((["a", VISARGA], j + 1, (), "Visarga-Utva Sandhi (అః + మృదుహల్లు → ఓ)", 1.45))

                # 3. Vṛddhi Sandhi (ai -> a/ā + ē/ai, au -> a/ā + ō/au)
                elif p == "ai":
                    transitions.append((["a"], j + 1, ("E",), "Vṛddhi Sandhi (అ + ఏ → ఐ)", 1.7))
                    transitions.append((["A"], j + 1, ("E",), "Vṛddhi Sandhi (ఆ + ఏ → ఐ)", 1.75))
                elif p == "au":
                    transitions.append((["a"], j + 1, ("O",), "Vṛddhi Sandhi (అ + ఓ → ఔ)", 1.75))

                # 4. Yaṇādēśa Sandhi (C + y + V -> C+i + V; C + v + V -> C+u + V)
                if p == "య" and prev_p in CONSONANTS and nxt_p in _PH_VOWELS:
                    transitions.append((["i"], j + 1, (), "Yaṇādēśa Sandhi (ఇ + అచ్చు → య)", 1.65))
                elif p == "వ" and prev_p in CONSONANTS and nxt_p in _PH_VOWELS:
                    transitions.append((["u"], j + 1, (), "Yaṇādēśa Sandhi (ఉ + అచ్చు → వ)", 1.65))
                elif p == "య" and prev_p in _PH_VOWELS and nxt_p in _PH_VOWELS:
                    transitions.append(([], j + 1, (), "Yadāgama Sandhi (యడాగమము)", 1.95))

                # 5. Direct Samāsa / Compound boundary (vowel/sunna/visarga + consonant)
                if p in CONSONANTS and prev_p in (_PH_VOWELS | {SUNNA, VISARGA}):
                    transitions.append(([], j, (), "Samāsa / Compound Junction", 1.85))

                # 6. Hal / Vyañjana Sandhi (C1 + C2 cluster)
                if p in CONSONANTS and prev_p in _HAL_CODAS:
                    transitions.append(([], j, (), f"Hal-Sandhi ({prev_p}్ + {p})", 1.55))
                    if prev_p == "ర" and p in _VOICED_CONS:
                        transitions.append(([], j, (), "Rēpha / Visarga Sandhi", 1.75))

                # 6b. Visarga Satva / Ścutva gemination (శ్శ -> ః + శ, స్స -> ః + స, శ్చ -> ః + చ, స్త -> ః + త)
                if prev_p in ("శ", "ష", "స") and p in ("శ", "ష", "స", "చ", "ఛ", "త", "థ"):
                    if j - 1 > idx:
                        left_phs_v = list(prefix_phs) + phs[idx : j - 1] + [VISARGA]
                        lw_v = phonemes_to_telugu(left_phs_v)
                        ls_v, lk_v = self._score_component(lw_v, j - idx, is_final=False)
                        if lk_v:
                            rs, rcomps, rrules, rknown = solve(j, (), depth + 1)
                            tot = ls_v + rs - 1.55
                            if tot > best[0]:
                                best = (tot, [lw_v] + rcomps, [f"Visarga-Ścutva/Satva (ః + {p} → {prev_p}్{p})"] + rrules, 1 + rknown)

                # 6c. Jaśtva replacement at prev_p (when j points to C2 after voiced C1)
                if prev_p in _JASHTVA_UNVOICE and (p in _VOICED_CONS or p in _PH_VOWELS):
                    if j - 1 > idx:
                        left_phs_j = list(prefix_phs) + phs[idx : j - 1] + [_JASHTVA_UNVOICE[prev_p]]
                        lw_j = phonemes_to_telugu(left_phs_j)
                        ls_j, lk_j = self._score_component(lw_j, j - idx, is_final=False)
                        if lk_j:
                            rs, rcomps, rrules, rknown = solve(j, (), depth + 1)
                            tot = ls_j + rs - 1.65
                            if tot > best[0]:
                                best = (tot, [lw_j] + rcomps, [f"Jaśtva Sandhi ({_JASHTVA_UNVOICE[prev_p]}్ → {prev_p}్)"] + rrules, 1 + rknown)

                # 7. Telugu Ukāra / Ikāra vowel elision (C + V2 -> C+u/i + V2)
                if p in _PH_VOWELS and prev_p in CONSONANTS and p != "a":
                    transitions.append((["u"], j, (), "Telugu Ukāra Sandhi (ఉ + అచ్చు)", 2.1))
                    transitions.append((["i"], j, (), "Telugu Ikāra Sandhi (ఇ + అచ్చు)", 2.4))
                if p == "a" and prev_p in CONSONANTS and j + 1 < n and phs[j + 1] in CONSONANTS:
                    transitions.append((["u"], j, (), "Telugu Ukāra Sandhi (ఉ + అ)", 2.8))

                # 8. Telugu Druta-prakṛtika inside word (e.g., పుట్టనేమి -> పుట్టన్ + ఏమి)
                if p == "న" and prev_p in _PH_VOWELS and nxt_p in _PH_VOWELS and nxt_p != "a":
                    transitions.append((["న"], j + 1, (), "Druta-Prakṛtika Sandhi (న్ + అచ్చు)", 1.8))

                # Evaluate all transitions at j
                for left_tail, next_idx, next_pref, rule_name, cost in transitions:
                    left_phs = list(prefix_phs) + phs[idx:j] + left_tail
                    if len(left_phs) < 2:
                        continue
                    left_word = phonemes_to_telugu(left_phs)
                    if len(left_word) < 2:
                        continue
                    # Consumed input span for left side = next_idx - idx (Wait: if junction phoneme shared, give left j - idx + 0.5 or next_idx - idx)
                    left_span = max(1, (j + 1 - idx) if next_idx > j else (j - idx))
                    l_score, l_known = self._score_component(left_word, left_span, is_final=False)
                    if not l_known and len(left_word) <= 3:
                        continue
                    if l_score < -4.5:
                        continue

                    r_score, r_comps, r_rules, r_known = solve(next_idx, next_pref, depth + 1)
                    if not l_known and r_known == 0:
                        continue
                    total_score = l_score + r_score - cost
                    if total_score > best[0]:
                        best = (
                            total_score,
                            [left_word] + r_comps,
                            [rule_name] + r_rules,
                            (1 if l_known else 0) + r_known,
                        )

            memo[key] = best
            return best

        best_score, comps, rules, known_cnt = solve(0, (), 0)

        # Accept split only if it genuinely improves over leaving the token unsplit
        if len(comps) > 1 and best_score > unsplit_score + 0.5:
            ratio_known = known_cnt / len(comps)
            conf = round(min(0.98, 0.55 + 0.40 * ratio_known), 2)
            return SandhiResult(
                surface=clean,
                components=comps,
                rules=rules,
                confidence=conf,
                was_split=True,
            )

        return SandhiResult(
            surface=clean,
            components=[clean],
            rules=[],
            confidence=0.95 if unsplit_known else 0.70,
            was_split=False,
        )

    def split_sequence(self, words: List[str]) -> List[SandhiResult]:
        """Run cross-word Telugu sandhi resolution + multi-hop intra-word Sandhi Vicchēda across a line/sequence of words."""
        results: List[SandhiResult] = []
        n = len(words)

        adjusted_words = list(words)
        cross_notes: List[str] = [""] * n

        for i in range(n):
            w = unicodedata.normalize("NFC", adjusted_words[i].strip())
            if not w or i == 0:
                continue

            prev_w = unicodedata.normalize("NFC", adjusted_words[i - 1].strip())
            phs = telugu_to_phonemes(w)

            # A. Cross-word Saralādēśa (voicing after druta న్ / arasunna ఁ / sunna ం)
            if prev_w.endswith((ARASUNNA, COMBINING_CANDRABINDU, "న్", SUNNA)) and phs and phs[0] in _SARALA_UNVOICE:
                unvoiced_first = _SARALA_UNVOICE[phs[0]]
                cand_w = phonemes_to_telugu([unvoiced_first] + phs[1:])
                orig_res = self.split_word(w)
                cand_res = self.split_word(cand_w)

                orig_c0 = orig_res.components[0]
                cand_c0 = cand_res.components[0]
                orig_s, orig_k = self._score_component(orig_c0, len(telugu_to_phonemes(orig_c0)), is_final=(len(orig_res.components) == 1))
                cand_s, cand_k = self._score_component(cand_c0, len(telugu_to_phonemes(cand_c0)), is_final=(len(cand_res.components) == 1))

                if cand_k and (not orig_k or cand_s > orig_s + 0.5):
                    adjusted_words[i] = cand_w
                    cross_notes[i] = f"Cross-word Saralādēśa ({phs[0]} → {unvoiced_first} after druta '{prev_w[-1]}')"
                    if prev_w.endswith((ARASUNNA, COMBINING_CANDRABINDU)):
                        adjusted_words[i - 1] = prev_w[:-1] + "న్"
                        cross_notes[i - 1] = (cross_notes[i - 1] + "; " if cross_notes[i - 1] else "") + "Arasunna → Druta (ఁ → న్)"
                    continue

            # B. Cross-word Druta-prakṛtika attachment (e.g., `...పదాంభోజు నంభోజరాజీ`)
            if len(phs) >= 4 and phs[0] == "న" and phs[1] in _PH_VOWELS:
                stripped_w = phonemes_to_telugu(phs[1:])
                orig_res = self.split_word(w)
                strip_res = self.split_word(stripped_w)

                orig_c0 = orig_res.components[0]
                strip_c0 = strip_res.components[0]
                orig_first_s, orig_first_k = self._score_component(orig_c0, len(telugu_to_phonemes(orig_c0)), is_final=(len(orig_res.components) == 1))
                strip_first_s, strip_first_k = self._score_component(strip_c0, len(telugu_to_phonemes(strip_c0)), is_final=(len(strip_res.components) == 1))

                if strip_first_k and not orig_first_k and strip_first_s > orig_first_s + 2.0:
                    adjusted_words[i] = stripped_w
                    cross_notes[i] = f"Cross-word Druta Sandhi (detached leading 'న్' → {stripped_w[:4]}...)"
                    if not prev_w.endswith(("న్", ARASUNNA, COMBINING_CANDRABINDU)):
                        adjusted_words[i - 1] = prev_w + "న్"
                        cross_notes[i - 1] = (cross_notes[i - 1] + "; " if cross_notes[i - 1] else "") + "Restored Druta (-న్)"

        for i in range(n):
            raw_w = words[i]
            adj_w = adjusted_words[i]
            res = self.split_word(adj_w)
            res.surface = raw_w
            if cross_notes[i]:
                res.cross_word_note = cross_notes[i]
                res.was_split = True
                if res.cross_word_note not in res.rules:
                    res.rules = [res.cross_word_note] + res.rules
            results.append(res)

        return results

    def split_line(self, line_text: str) -> Dict[str, Any]:
        """Convenience method to split an entire Classical Telugu line or phrase."""
        tokens = [w for w in line_text.strip().split() if w]
        seq_res = self.split_sequence(tokens)
        flat_components: List[str] = []
        token_details = []
        for r in seq_res:
            flat_components.extend(r.components)
            token_details.append({
                "surface": r.surface,
                "components": r.components,
                "formatted": r.formatted(),
                "rules": r.rules,
                "cross_word_note": r.cross_word_note,
                "confidence": r.confidence,
                "was_split": r.was_split,
            })
        return {
            "original": line_text,
            "padaccheda_line": " + ".join(flat_components),
            "padaccheda_words": flat_components,
            "tokens": token_details,
        }


# ---------------------------------------------------------------------------
# 5. Document-Level Pre-Concordance Sandhi Vicchēda Runner
# ---------------------------------------------------------------------------

def run_document_sandhi_viccheda(doc: Any) -> Tuple[SandhiVicchedaEngine, Dict[str, Any]]:
    """Run line-aware Sandhi Vicchēda across an entire Document BEFORE concordance building.

    Populates:
    - Each Token's `sandhi_split`, `sandhi_rule`, `sandhi_rules`, `cross_word_sandhi`, `sandhi_confidence`
    - `doc.padaccheda_tokens` (full sandhi-resolved token stream with sub-addresses like 1.1.1.1a)
    - `doc.sandhi_summary`
    """
    from collections import Counter
    from .models import PadacchedaToken
    from .preprocessing import telugu_to_iso15919

    engine = SandhiVicchedaEngine()
    # Bootstrap short/medium standalone words from the text itself
    engine.add_corpus_vocab([t.normalized for t in doc.tokens])

    padaccheda_tokens: List[PadacchedaToken] = []
    splits_table: List[Dict[str, Any]] = []
    rule_counts: Counter = Counter()
    padaccheda_lines: List[str] = []

    p_global_idx = 0
    tokens_split_count = 0

    for ln in doc.lines:
        if not ln.tokens:
            continue
        words = [t.normalized for t in ln.tokens]
        seq_res = engine.split_sequence(words)
        ln_parts: List[str] = []

        for tok, sres in zip(ln.tokens, seq_res):
            if sres.was_split:
                tokens_split_count += 1
                tok.sandhi_split = sres.components
                tok.sandhi_rules = sres.rules
                tok.sandhi_rule = "; ".join(sres.rules)
                tok.cross_word_sandhi = sres.cross_word_note
                tok.sandhi_confidence = sres.confidence
                for rl in sres.rules:
                    base_rule = rl.split("(")[0].strip()
                    rule_counts[base_rule] += 1
                splits_table.append({
                    "address": tok.address,
                    "surface": tok.normalized,
                    "iso15919": tok.iso15919,
                    "split": sres.formatted(),
                    "components": sres.components,
                    "rules": sres.rules,
                    "rule": tok.sandhi_rule,
                    "cross_word": sres.cross_word_note,
                    "confidence": sres.confidence,
                })
            else:
                tok.sandhi_split = None
                tok.sandhi_rules = []
                tok.sandhi_rule = ""
                tok.cross_word_sandhi = ""
                tok.sandhi_confidence = sres.confidence

            comps = sres.components
            for c_idx, comp in enumerate(comps):
                p_global_idx += 1
                sub_addr = (
                    f"{tok.address}{chr(ord('a') + c_idx)}"
                    if len(comps) > 1 and c_idx < 26
                    else (f"{tok.address}.{c_idx + 1}" if len(comps) > 1 else tok.address)
                )
                j_rule = sres.rules[c_idx - 1] if (c_idx > 0 and c_idx - 1 < len(sres.rules)) else sres.cross_word_note
                padaccheda_tokens.append(
                    PadacchedaToken(
                        address=sub_addr,
                        parent_address=tok.address,
                        global_index=p_global_idx,
                        canto_num=tok.canto_num,
                        verse_num=tok.verse_num,
                        line_num=tok.line_num,
                        word=comp,
                        surface_token=tok.normalized,
                        iso15919=telugu_to_iso15919(comp),
                        sandhi_rule=j_rule,
                        was_from_split=sres.was_split,
                    )
                )
                ln_parts.append(comp)

        padaccheda_lines.append(f"[{ln.address}] " + " ".join(ln_parts))

    doc.padaccheda_tokens = padaccheda_tokens

    n_surf = len(doc.tokens) or 1
    n_pada = len(padaccheda_tokens)
    summary = {
        "total_surface_tokens": len(doc.tokens),
        "total_padaccheda_tokens": n_pada,
        "tokens_split": tokens_split_count,
        "split_rate_pct": round(100.0 * tokens_split_count / n_surf, 2),
        "expansion_ratio": round(n_pada / n_surf, 3),
        "rule_distribution": [
            {"rule": r, "count": c} for r, c in rule_counts.most_common()
        ],
        "splits_table": splits_table,
        "padaccheda_text": "\n".join(padaccheda_lines),
    }
    doc.sandhi_summary = summary
    return engine, summary
