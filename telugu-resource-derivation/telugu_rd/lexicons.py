"""Curated Classical Telugu linguistic, orthographic, etymological, prosodic,
onomastic, semantic and bibliographic lexicons.

Layout
------
 1. Unicode character tables, vargas, yati-maitri groups, OCR/modern normalization
 2. Transliteration tables (ISO 15919, IAST, Roman, ITRANS, HK, Devanagari, Kannada)
 3. Structural markers (cantos, colophons) and metre tags
 4. Prosody: gaṇas and vṛtta / jāti profiles
 5. Function words & fine-grained stylometry classes
 6. Morphology: vibhakti, vocatives, postpositions, verb suffixes, verb stems, samāsa
 7. Etymology: tadbhava, anyadēśya, tatsama, dēśya, archaic lexicon, flagged items
 8. Named entities, alias clusters, ambiguous aliases
 9. Semantic fields, navarasa, numerals, calendar, kinship, rasa names
10. Alaṅkāra cues, definitions, and Telugu names
11. Classical works catalogue (author, period, genre, metres)
12. Glossary seeds & Chandamu Knowledge Base auto-loader
13. Helper reverse indices & normalization utilities
"""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# 1. Telugu Unicode Character Tables
# ---------------------------------------------------------------------------

VIRAMA = "\u0C4D"  # ్
SUNNA = "\u0C02"   # ం (pūrṇānusvāra)
VISARGA = "\u0C03" # ః
ARASUNNA = "\u0C01"  # ఁ (ardhānusvāra / candrabindu)
COMBINING_CANDRABINDU = "\u0C00"  # ఀ
NUKTA = "\u0C3C"
AVAGRAHA = "\u0C3D"  # ఽ
LENGTH_MARK = "\u0C55"  # ౕ
AI_LENGTH_MARK = "\u0C56"  # ౖ
ZWJ = "\u200D"
ZWNJ = "\u200C"
DANDA = "\u0964"         # ।
DOUBLE_DANDA = "\u0965"  # ॥
TELUGU_BLOCK = (0x0C00, 0x0C7F)
KANNADA_OFFSET = 0x80     # Telugu U+0Cxx + 0x80 <-> Kannada U+0C80..0CFF
MALAYALAM_OFFSET = 0x100  # Telugu U+0Cxx + 0x100 <-> Malayalam (approximate 1:1)

SHORT_INDEP_VOWELS = {"అ", "ఇ", "ఉ", "ఋ", "ఌ", "ఎ", "ఒ"}
LONG_INDEP_VOWELS = {"ఆ", "ఈ", "ఊ", "ౠ", "ౡ", "ఏ", "ఐ", "ఓ", "ఔ"}
INDEP_VOWELS = SHORT_INDEP_VOWELS | LONG_INDEP_VOWELS

SHORT_MATRAS = {"ి", "ు", "ృ", "ె", "ొ", "\u0C62"}
LONG_MATRAS = {"ా", "ీ", "ూ", "ౄ", "ే", "ై", "ో", "ౌ", "\u0C63"}
ALL_MATRAS = SHORT_MATRAS | LONG_MATRAS

# Independent vowel <-> dependent sign (None for inherent 'a')
VOWEL_TO_MATRA: Dict[str, Optional[str]] = {
    "అ": None, "ఆ": "ా", "ఇ": "ి", "ఈ": "ీ", "ఉ": "ు", "ఊ": "ూ",
    "ఋ": "ృ", "ౠ": "ౄ", "ఌ": "\u0C62", "ౡ": "\u0C63",
    "ఎ": "ె", "ఏ": "ే", "ఐ": "ై", "ఒ": "ొ", "ఓ": "ో", "ఔ": "ౌ",
}
MATRA_TO_VOWEL: Dict[str, str] = {m: v for v, m in VOWEL_TO_MATRA.items() if m}

# Short <-> long vowel pairs (useful for laghu/guru computation and sandhi)
SHORT_TO_LONG_VOWEL: Dict[str, str] = {
    "అ": "ఆ", "ఇ": "ఈ", "ఉ": "ఊ", "ఋ": "ౠ", "ఌ": "ౡ", "ఎ": "ఏ", "ఒ": "ఓ",
}
SHORT_TO_LONG_MATRA: Dict[str, str] = {
    "ి": "ీ", "ు": "ూ", "ృ": "ౄ", "ె": "ే", "ొ": "ో",
}
DIPHTHONG_INDEP = {"ఐ", "ఔ"}
DIPHTHONG_MATRAS = {"ై", "ౌ"}

CONSONANTS = set(
    "కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరఱలళఴవశషసహౘౙౚ"
)

ASPIRATED_CONSONANTS = {"ఖ", "ఘ", "ఛ", "ఝ", "ఠ", "ఢ", "థ", "ధ", "ఫ", "భ"}
SANSKRIT_SIBILANTS = {"శ", "ష"}
SANSKRIT_INDICATORS = ASPIRATED_CONSONANTS | SANSKRIT_SIBILANTS | {"ఋ", "ౠ", "ృ", "ౄ", "ః", "ఙ", "ఞ"}
ARCHAIC_CHARS = {"ఱ", "ఀ", "ఁ", "ౘ", "ౙ", "ఌ", "ౡ", "ఴ"}

# Varga (articulatory class) tables
VARGA_CLASSES: Dict[str, List[str]] = {
    "Kavarga (velar)": ["క", "ఖ", "గ", "ఘ", "ఙ"],
    "Cavarga (palatal)": ["చ", "ఛ", "జ", "ఝ", "ఞ"],
    "Ṭavarga (retroflex)": ["ట", "ఠ", "డ", "ఢ", "ణ"],
    "Tavarga (dental)": ["త", "థ", "ద", "ధ", "న"],
    "Pavarga (labial)": ["ప", "ఫ", "బ", "భ", "మ"],
    "Antastha (semivowels / liquids)": ["య", "ర", "ఱ", "ల", "ళ", "ఴ", "వ"],
    "Ūṣma (sibilants / aspirate)": ["శ", "ష", "స", "హ"],
    "Telugu-specific affricates": ["ౘ", "ౙ"],
}
CONSONANT_TO_VARGA: Dict[str, str] = {c: v for v, cs in VARGA_CLASSES.items() for c in cs}

VARGA_NASAL: Dict[str, str] = {
    "Kavarga (velar)": "ఙ", "Cavarga (palatal)": "ఞ", "Ṭavarga (retroflex)": "ణ",
    "Tavarga (dental)": "న", "Pavarga (labial)": "మ",
}

VOICELESS_UNASPIRATED = {"క", "చ", "ట", "త", "ప"}
VOICELESS_ASPIRATED = {"ఖ", "ఛ", "ఠ", "థ", "ఫ"}
VOICED_UNASPIRATED = {"గ", "జ", "డ", "ద", "బ"}
VOICED_ASPIRATED = {"ఘ", "ఝ", "ఢ", "ధ", "భ"}
NASALS = {"ఙ", "ఞ", "ణ", "న", "మ"}
SEMIVOWELS = {"య", "ర", "ఱ", "ల", "ళ", "ఴ", "వ"}
SIBILANTS = {"శ", "ష", "స"}

YATI_MAITRI_GROUPS: List[Set[str]] = [
    {"అ", "ఆ", "ఐ", "ఔ", "హ", "య", "ం", "ః"},
    {"ఇ", "ఈ", "ఎ", "ఏ", "ఋ", "ౠ"},
    {"ఉ", "ఊ", "ఒ", "ఓ"},
    {"క", "ఖ", "గ", "ఘ"},
    {"చ", "ఛ", "జ", "ఝ", "శ", "ష", "స"},
    {"ట", "ఠ", "డ", "ఢ", "త", "థ", "ద", "ధ"},
    {"ప", "ఫ", "బ", "భ", "వ", "మ"},
    {"ర", "ఱ", "ల", "ళ"},
    {"న", "ణ", "ఙ", "ఞ"},
]
YATI_GROUP_INDEX: Dict[str, int] = {ch: i for i, grp in enumerate(YATI_MAITRI_GROUPS) for ch in grp}

TELUGU_DIGITS = str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")
ASCII_TO_TELUGU_DIGITS = str.maketrans("0123456789", "౦౧౨౩౪౫౬౭౮౯")

TELUGU_FRACTION_SIGNS = {
    "\u0C78": "1/16 (with zero)", "\u0C79": "1/16", "\u0C7A": "1/16 (two)",
    "\u0C7B": "3/16", "\u0C7C": "1/8", "\u0C7D": "3/8", "\u0C7E": "5/8",
    "\u0C7F": "tuumu (tick sign)",
}

# Classical Telugu collation order for Index Verborum
TELUGU_COLLATION_ORDER = (
    "అఆఇఈఉఊఋౠఌౡఎఏఐఒఓఔఀఁంః"
    "కఖగఘఙచౘఛజౙఝఞటఠడఢణతథదధనపఫబభమ"
    "యరఱలళఴవశషసహ"
    "ాిీుూృౄెేైొోౌ్"
)
COLLATION_RANK: Dict[str, int] = {ch: idx for idx, ch in enumerate(TELUGU_COLLATION_ORDER)}

OCR_NORMALISATION_PAIRS: Dict[str, str] = {
    "ఁ": "ం",
    "\u0C00": "ం",
    "ఽ": "",
    "\u200C": "",
    "\u200D": "",
    "ఱ": "ఱ",
}
MODERN_NORMALISATION: Dict[str, str] = {"ఱ": "ర", "ఴ": "ళ", "ౘ": "చ", "ౙ": "జ", "ఁ": "ం"}

COMMON_GEMINATES: Set[str] = {
    "క్క", "గ్గ", "చ్చ", "జ్జ", "ట్ట", "డ్డ", "త్త", "ద్ద", "ప్ప", "బ్బ",
    "మ్మ", "న్న", "ల్ల", "ళ్ళ", "ర్ర", "ఱ్ఱ", "య్య", "వ్వ", "ణ్ణ",
}

SANSKRIT_CONJUNCTS: Set[str] = {
    "క్ష", "జ్ఞ", "త్ర", "ప్ర", "శ్ర", "స్త", "స్థ", "ష్ట", "ష్ఠ", "ద్ధ", "ర్థ", "ర్మ",
    "ర్య", "ర్వ", "ద్య", "ద్వ", "త్య", "త్వ", "న్య", "మ్య", "శ్చ", "శ్వ", "స్వ", "హ్మ",
    "క్త", "క్ర", "గ్ర", "ధ్య", "భ్య", "ష్ణ", "స్న", "స్మ", "ద్ర", "బ్ద", "ల్య", "ప్త", "క్ష్మ",
}

# ---------------------------------------------------------------------------
# 2. Transliteration Tables (ISO 15919, IAST, Roman, ITRANS, HK, Devanagari, Kannada)
# ---------------------------------------------------------------------------

VOWEL_TO_ISO: Dict[str, str] = {
    "అ": "a", "ఆ": "ā", "ఇ": "i", "ఈ": "ī", "ఉ": "u", "ఊ": "ū",
    "ఋ": "r̥", "ౠ": "r̥̄", "ఌ": "l̥", "ౡ": "l̥̄",
    "ఎ": "e", "ఏ": "ē", "ఐ": "ai", "ఒ": "o", "ఓ": "ō", "ఔ": "au",
}

MATRA_TO_ISO: Dict[str, str] = {
    "ా": "ā", "ి": "i", "ీ": "ī", "ు": "u", "ూ": "ū",
    "ృ": "r̥", "ౄ": "r̥̄", "\u0C62": "l̥", "\u0C63": "l̥̄",
    "ె": "e", "ే": "ē", "ై": "ai", "ొ": "o", "ో": "ō", "ౌ": "au",
}

CONS_TO_ISO: Dict[str, str] = {
    "క": "k", "ఖ": "kh", "గ": "g", "ఘ": "gh", "ఙ": "ṅ",
    "చ": "c", "ౘ": "ĉ", "ఛ": "ch", "జ": "j", "ౙ": "ĵ", "ఝ": "jh", "ఞ": "ñ",
    "ట": "ṭ", "ఠ": "ṭh", "డ": "ḍ", "ఢ": "ḍh", "ణ": "ṇ",
    "త": "t", "థ": "th", "ద": "d", "ధ": "dh", "న": "n",
    "ప": "p", "ఫ": "ph", "బ": "b", "భ": "bh", "మ": "m",
    "య": "y", "ర": "r", "ఱ": "ṟ", "ల": "l", "ళ": "ḷ", "ఴ": "ḻ",
    "వ": "v", "శ": "ś", "ష": "ṣ", "స": "s", "హ": "h",
}

ISO_SPECIAL: Dict[str, str] = {
    "ం": "ṁ", "ః": "ḥ", "ఁ": "m̐", "ఀ": "m̐", "ఽ": "’",
}

ISO_TO_IAST_MAP: Dict[str, str] = {
    "r̥̄": "ṝ", "r̥": "ṛ", "l̥̄": "ḹ", "l̥": "ḷ",
    "ē": "e", "ō": "o", "ṁ": "ṃ", "ṟ": "r", "ĉ": "c", "ĵ": "j",
}

ISO_TO_ROMAN_MAP: Dict[str, str] = {
    "ā": "aa", "ī": "ii", "ū": "uu", "r̥̄": "ruu", "r̥": "ru",
    "l̥̄": "luu", "l̥": "lu", "ē": "ee", "ō": "oo",
    "ṅ": "ng", "ñ": "ny", "ṭ": "t", "ḍ": "d", "ṇ": "n",
    "ś": "sh", "ṣ": "sh", "ḷ": "l", "ḻ": "zh", "ṟ": "r",
    "ṁ": "m", "m̐": "n", "ḥ": "h", "ĉ": "ts", "ĵ": "dz",
}

ISO_TO_ITRANS_MAP: Dict[str, str] = {
    "ā": "A", "ī": "I", "ū": "U", "r̥̄": "RRI", "r̥": "RRi", "l̥̄": "LLI", "l̥": "LLi",
    "ē": "E", "ō": "O", "ṅ": "~N", "ñ": "~n", "ṭh": "Th", "ṭ": "T", "ḍh": "Dh", "ḍ": "D",
    "ṇ": "N", "ś": "sh", "ṣ": "Sh", "ṁ": "M", "ḥ": "H", "ḷ": "L", "ḻ": "zh",
    "ṟ": "R", "ĉ": "ch", "ĵ": "j", "m̐": ".N", "’": ".a",
}

ISO_TO_HK_MAP: Dict[str, str] = {
    "ā": "A", "ī": "I", "ū": "U", "r̥̄": "RR", "r̥": "R", "l̥̄": "lRR", "l̥": "lR",
    "ē": "e", "ō": "o", "ṅ": "G", "ñ": "J", "ṭh": "Th", "ṭ": "T", "ḍh": "Dh", "ḍ": "D",
    "ṇ": "N", "ś": "z", "ṣ": "S", "ṁ": "M", "ḥ": "H", "ḷ": "L", "ḻ": "L",
    "ṟ": "r", "ĉ": "c", "ĵ": "j", "m̐": "M", "’": "'",
}

TELUGU_TO_DEVA: Dict[str, str] = {
    "అ": "अ", "ఆ": "आ", "ఇ": "इ", "ఈ": "ई", "ఉ": "उ", "ఊ": "ऊ",
    "ఋ": "ऋ", "ౠ": "ॠ", "ఌ": "ऌ", "ౡ": "ॡ",
    "ఎ": "ऎ", "ఏ": "ए", "ఐ": "ऐ", "ఒ": "ऒ", "ఓ": "ओ", "ఔ": "औ",
    "క": "क", "ఖ": "ख", "గ": "ग", "ఘ": "घ", "ఙ": "ङ",
    "చ": "च", "ౘ": "च़", "ఛ": "छ", "జ": "ज", "ౙ": "ज़", "ఝ": "झ", "ఞ": "ञ",
    "ట": "ट", "ఠ": "ठ", "డ": "ड", "ఢ": "ढ", "ణ": "ण",
    "త": "त", "థ": "थ", "ద": "द", "ధ": "ध", "న": "न",
    "ప": "प", "ఫ": "फ", "బ": "ब", "భ": "भ", "మ": "म",
    "య": "य", "ర": "र", "ఱ": "ऱ", "ల": "ल", "ళ": "ळ", "ఴ": "ऴ",
    "వ": "व", "శ": "श", "ష": "ष", "స": "स", "హ": "ह",
    "ా": "ा", "ి": "ि", "ీ": "ी", "ు": "ु", "ూ": "ू",
    "ృ": "ृ", "ౄ": "ॄ", "ె": "ॆ", "ే": "े", "ై": "ै",
    "ొ": "ॊ", "ో": "ो", "ౌ": "ौ", "్": "्",
    "ం": "ं", "ః": "ः", "ఁ": "ँ", "ఀ": "ँ", "ఽ": "ऽ",
    "౦": "०", "౧": "१", "౨": "२", "౩": "३", "౪": "४",
    "౫": "५", "౬": "६", "౭": "७", "౮": "८", "౯": "९",
    "\u0C62": "ॢ", "\u0C63": "ॣ",
    "\u0964": "\u0964", "\u0965": "\u0965",
}

TELUGU_TO_KANNADA_SPECIAL: Dict[str, str] = {
    "ౘ": "ಚ", "ౙ": "ಜ", "ఀ": "ಁ", "ఁ": "ಂ",
}

LETTER_NAMES_TE: Dict[str, str] = {
    "అ": "అ-కారము", "ఆ": "ఆ-కారము", "ఇ": "ఇ-కారము", "ఈ": "ఈ-కారము",
    "ఉ": "ఉ-కారము", "ఊ": "ఊ-కారము", "ఋ": "ఋ-కారము", "ఎ": "ఎ-కారము",
    "ఏ": "ఏ-కారము", "ఐ": "ఐ-కారము", "ఒ": "ఒ-కారము", "ఓ": "ఓ-కారము",
    "ఔ": "ఔ-కారము", "ఱ": "ఱ (శకటరేఫ)", "ం": "సున్న (పూర్ణబిందువు)",
    "ః": "విసర్గ", "ఁ": "అరసున్న (అర్ధబిందువు)", "్": "హలంతము / విరామము",
}

# ---------------------------------------------------------------------------
# 3. Structural Markers (Cantos & Verse Meter Abbreviations)
# ---------------------------------------------------------------------------

SECTION_KEYWORDS = [
    ("asvasamu", ["ఆశ్వాసము", "ఆశ్వాసం", "ాశ్వాసము", "ాశ్వాసం", "శ్వాసము", "ఆశ్వాస"]),
    ("parvamu", ["పర్వము", "పర్వం", "పర్వ"]),
    ("kanda", ["కాండము", "కాండం", "కాండ"]),
    ("satakamu", ["శతకము", "శతకం"]),
    ("adhyayamu", ["అధ్యాయము", "అధ్యాయం", "ాధ్యాయము", "ాధ్యాయం", "అధ్యాయ"]),
    ("sargamu", ["సర్గము", "సర్గం"]),
    ("sandarbhamu", ["సందర్భము", "సందర్భం"]),
    ("skandhamu", ["స్కంధము", "స్కంధం", "స్కంధ"]),
    ("khandamu", ["ఖండము", "ఖండం", "ఖండ"]),
    ("prakaranamu", ["ప్రకరణము", "ప్రకరణం"]),
    ("ullasamu", ["ఉల్లాసము", "ఉల్లాసం"]),
    ("sopanamu", ["సోపానము", "సోపానం"]),
    ("kalpamu", ["కల్పము"]),
    ("astakamu", ["అష్టకము", "అష్టకం"]),
    ("dasakamu", ["దశకము", "దశకం"]),
    ("pithika", ["పీఠిక", "పీఠికా", "ఉపోద్ఘాతము", "ఉపోద్ఘాతం"]),
    ("avatarika", ["అవతారిక", "అవతారికా"]),
    ("prarthana", ["ప్రార్థన", "ఇష్టదేవతాప్రార్థన", "ఇష్టదేవతా స్తుతి"]),
    ("kavivamsa", ["కవివంశ", "కవివంశవర్ణనము", "కవి వంశ వర్ణనము", "కృతిపతి"]),
    ("sashtyantamulu", ["షష్ఠ్యంతములు", "షష్ట్యంతములు", "షష్ఠ్యంతాలు"]),
    ("asvasanta_gadya", ["ఆశ్వాసాంతము", "ఆశ్వాసాంత", "ఇది శ్రీ", "ఇది సకల", "ఇత్యాది"]),
    ("sloka_marker", ["శ్లోకము", "శ్లోకం"]),
    ("vacanamu_marker", ["వచనము", "వచనం"]),
    ("gadyamu_marker", ["గద్యము", "గద్యం"]),
    ("mangalam", ["మంగళము", "మంగళం", "మంగళ శ్లోకము", "శుభమస్తు", "సర్వం శ్రీకృష్ణార్పణమస్తు"]),
    ("sangrahamu", ["సంగ్రహము", "సంగ్రహం"]),
    ("patalamu", ["పటలము", "పటలం"]),
    ("vilasamu", ["విలాసము", "విలాసం"]),
    ("tarangamu", ["తరంగము", "తరంగం"]),
    ("sandhi_canto", ["ప్రథమసంధి", "ద్వితీయసంధి"]),
    ("kandamu_nirnaya", ["కథాసారము"]),
]

DECLARED_METER_TAGS: Dict[str, str] = {
    "ఉ": "Utpalamāla", "ఉ.": "Utpalamāla", "ఉత్పలమాల": "Utpalamāla", "ఉత్పలమాలావృత్తము": "Utpalamāla",
    "చ": "Campakamāla", "చ.": "Campakamāla", "చంపకమాల": "Campakamāla", "చంపకమాలావృత్తము": "Campakamāla",
    "శా": "Śārdūlavikrīḍita", "శా.": "Śārdūlavikrīḍita", "శార్దూలము": "Śārdūlavikrīḍita", "శార్దూలవిక్రీడితము": "Śārdūlavikrīḍita",
    "మ": "Mattēbhavikrīḍita", "మ.": "Mattēbhavikrīḍita", "మత్తేభము": "Mattēbhavikrīḍita", "మత్తేభవిక్రీడితము": "Mattēbhavikrīḍita",
    "కం": "Kanda", "కం.": "Kanda", "క": "Kanda", "క.": "Kanda", "కందము": "Kanda", "కందపద్యము": "Kanda",
    "ఆ": "Āṭaveladi", "ఆ.": "Āṭaveladi", "ఆ.వె": "Āṭaveladi", "ఆ.వె.": "Āṭaveladi", "అ.వె": "Āṭaveladi", "అ.వె.": "Āṭaveladi", "ఆటవెలది": "Āṭaveladi", "ఆటవెలదిపద్యము": "Āṭaveladi",
    "తే": "Tēṭagīti", "తే.": "Tēṭagīti", "తే.గీ": "Tēṭagīti", "తే.గీ.": "Tēṭagīti", "తేటగీతి": "Tēṭagīti", "తేటగీతిపద్యము": "Tēṭagīti",
    "సీ": "Sīsamu", "సీ.": "Sīsamu", "సీసము": "Sīsamu", "సీసపద్యము": "Sīsamu", "సీసపద్యం": "Sīsamu",
    "గీ": "Gīti", "గీ.": "Gīti",
    "ద్వి": "Dvipada", "ద్వి.": "Dvipada", "ద్విపద": "Dvipada",
    "మంజరి": "Mañjarī Dvipada", "మంజరీ ద్విపద": "Mañjarī Dvipada",
    "స్ర": "Sragdharā", "స్ర.": "Sragdharā", "స్రగ్ధర": "Sragdharā",
    "మ.కో": "Mattakōkila", "మ.కో.": "Mattakōkila", "మత్తకోకిల": "Mattakōkila", "మత్త.": "Mattakōkila",
    "మాలిని": "Mālinī", "మాలి.": "Mālinī",
    "తరళము": "Tarala", "తరళ": "Tarala", "తర.": "Tarala", "తరలము": "Tarala",
    "ఉత్సాహ": "Utsāha", "ఉత్సాహము": "Utsāha", "ఉత్సా.": "Utsāha",
    "మధ్యాక్కర": "Madhyākkara", "మధ్యా.": "Madhyākkara", "అక్కర": "Akkara", "అక్కరలు": "Akkara",
    "రగడ": "Ragaḍa", "రగడలు": "Ragaḍa", "తరువోజ": "Taruvōja", "తరువోజలు": "Taruvōja",
    "ఏలలు": "Ēlalu", "జాజర": "Jājara", "జాజరలు": "Jājara", "గొబ్బిళ్ళు": "Gobbi", "సుద్దులు": "Suddulu",
    "ఇంద్రవజ్ర": "Indravajrā", "ఉపేంద్రవజ్ర": "Upēndravajrā",
    "వసంతతిలకము": "Vasantatilaka", "వసంతతిలక": "Vasantatilaka",
    "భుజంగప్రయాతము": "Bhujaṅgaprayāta", "తోటకము": "Toṭaka",
    "పంచచామరము": "Pañcacāmara", "మందాక్రాంత": "Mandākrāntā",
    "కవిరాజవిరాజితము": "Kavirājavirājita", "లయగ్రాహి": "Layagrāhi", "లయవిభాతి": "Layavibhāti",
    "మానిని": "Mānini", "కలహంస": "Kalahaṃsa",
    "వ": "Vacanamu (Prose)", "వ.": "Vacanamu (Prose)", "వచనం": "Vacanamu (Prose)", "వచనము": "Vacanamu (Prose)",
    "గ.": "Vacanamu (Prose)", "గద్య": "Vacanamu (Prose)", "గద్యము": "Vacanamu (Prose)",
    "శ్లో": "Ślōka / Anuṣṭup", "అనుష్టుప్": "Ślōka / Anuṣṭup", "శ్లోకము": "Ślōka / Anuṣṭup",
}

# ---------------------------------------------------------------------------
# 4. Prosody: Gaṇas and Vṛtta / Jāti Profiles
# ---------------------------------------------------------------------------

VRITTA_GANAS: Dict[str, Tuple[str, str]] = {
    "య": ("IUU", "లఘువు గురువు గురువు"),
    "మ": ("UUU", "గురువు గురువు గురువు"),
    "త": ("UUI", "గురువు గురువు లఘువు"),
    "ర": ("UIU", "గురువు లఘువు గురువు"),
    "జ": ("IUI", "లఘువు గురువు లఘువు"),
    "భ": ("UII", "గురువు లఘువు లఘువు"),
    "న": ("III", "లఘువు లఘువు లఘువు"),
    "స": ("IIU", "లఘువు లఘువు గురువు"),
    "ల": ("I", "లఘువు"),
    "గ": ("U", "గురువు"),
    "వ": ("IU", "లఘువు గురువు (వృత్త అంత్య గణము)"),
}

SURYA_GANAS_LEX: Dict[str, str] = {"న": "III", "హ (గల)": "UI"}
INDRA_GANAS_LEX: Dict[str, str] = {
    "నల": "IIII", "నగ": "IIIU", "సల": "IIUI", "భ": "UII", "ర": "UIU", "త": "UUI",
}

VRITTA_PROFILES: Dict[str, Dict[str, object]] = {
    "Utpalamāla": {"ganas": "భ ర న భ భ ర వ", "syllables": 20, "yati": 10, "padas": 4, "class": "vṛtta"},
    "Campakamāla": {"ganas": "న జ భ జ జ జ ర", "syllables": 21, "yati": 11, "padas": 4, "class": "vṛtta"},
    "Śārdūlavikrīḍita": {"ganas": "మ స జ స త త గ", "syllables": 19, "yati": 13, "padas": 4, "class": "vṛtta"},
    "Mattēbhavikrīḍita": {"ganas": "స భ ర న మ య వ", "syllables": 20, "yati": 14, "padas": 4, "class": "vṛtta"},
    "Mattakōkila": {"ganas": "ర స జ జ భ ర", "syllables": 18, "yati": 11, "padas": 4, "class": "vṛtta"},
    "Mālinī": {"ganas": "న న మ య య", "syllables": 15, "yati": 9, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Sragdharā": {"ganas": "మ ర భ న య య య", "syllables": 21, "yati": 8, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Vasantatilaka": {"ganas": "త భ జ జ గ గ", "syllables": 14, "yati": 8, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Indravajrā": {"ganas": "త త జ గ గ", "syllables": 11, "yati": 8, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Upēndravajrā": {"ganas": "జ త జ గ గ", "syllables": 11, "yati": 8, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Bhujaṅgaprayāta": {"ganas": "య య య య", "syllables": 12, "yati": 8, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Toṭaka": {"ganas": "స స స స", "syllables": 12, "yati": 9, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Pañcacāmara": {"ganas": "జ ర జ ర జ గ", "syllables": 16, "yati": 10, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Mandākrāntā": {"ganas": "మ భ న త త గ గ", "syllables": 17, "yati": 11, "padas": 4, "class": "vṛtta (Sanskrit)"},
    "Ślōka / Anuṣṭup": {"ganas": "-", "syllables": 8, "yati": None, "padas": 4, "class": "vṛtta (Sanskrit, 8 per pāda)"},
}

JATI_PROFILES: Dict[str, Dict[str, object]] = {
    "Kanda": {
        "padas": 4, "ganas": "1,3 pādas: 3 gaṇas; 2,4 pādas: 5 gaṇas (4-mātra gaṇas: గగ, భ, జ, స, నల)",
        "note": "Yati at 4th gaṇa on even pādas; prāsa required; odd gaṇas cannot be జ",
        "class": "jāti",
    },
    "Āṭaveladi": {
        "padas": 4, "ganas": "odd pādas: 3 sūrya + 2 indra; even pādas: 5 sūrya",
        "note": "Yati at 1st syllable of 4th gaṇa; prāsa-yati permitted",
        "class": "upajāti",
    },
    "Tēṭagīti": {
        "padas": 4, "ganas": "1 sūrya + 2 indra + 2 sūrya per pāda",
        "note": "Yati at start of 4th gaṇa; prāsa-yati permitted",
        "class": "upajāti",
    },
    "Sīsamu": {
        "padas": 4, "ganas": "6 indra + 2 sūrya per pāda (8 gaṇas), closed by Tēṭagīti / Āṭaveladi (gīti)",
        "note": "Sīsa + Gīti unit = 1 complete padyam",
        "class": "upajāti",
    },
    "Dvipada": {
        "padas": 2, "ganas": "3 indra + 1 sūrya per pāda",
        "note": "Yati at start of 3rd gaṇa; prāsa required (Raṅganātha Rāmāyaṇam)",
        "class": "jāti",
    },
}

PROSODY_TERMS_TE: Dict[str, str] = {
    "laghu": "లఘువు", "guru": "గురువు", "gana": "గణము", "yati": "యతి",
    "prasa": "ప్రాసము", "prasa-yati": "ప్రాసయతి", "pada": "పాదము", "padyam": "పద్యము",
    "vrttam": "వృత్తము", "jati": "జాతి", "upajati": "ఉపజాతి", "chandassu": "ఛందస్సు",
    "yati-maitri": "యతిమైత్రి", "dvitiyakshara-prasa": "ద్వితీయాక్షర ప్రాసము",
    "surya-gana": "సూర్యగణము", "indra-gana": "ఇంద్రగణము", "chandra-gana": "చంద్రగణము",
    "gadya": "గద్యము", "vacanamu": "వచనము", "campu": "చంపూ కావ్యము", "prabandha": "ప్రబంధము",
    "satakamu": "శతకము", "kavyam": "కావ్యము", "makutam": "మకుటము", "aasvasamu": "ఆశ్వాసము",
}

# ---------------------------------------------------------------------------
# 5. Classical Telugu Function Words (Stylometry & POS)
# ---------------------------------------------------------------------------

FUNCTION_WORDS: Set[str] = {
    # Pronouns
    "నేను", "ఏను", "నీవు", "తాను", "తను", "వాడు", "వాఁడు", "ఆమె", "అది", "ఇది",
    "మేము", "మీరు", "వారు", "తాము", "అవి", "ఇవి", "ఎవరు", "ఎవ్వరు", "ఏది", "ఏమి",
    "నా", "నీ", "తన", "మా", "మీ", "వారి", "వీరి", "వాని", "దాని", "దీని",
    "నాకు", "నీకు", "తనకు", "మాకు", "మీకు", "వారికి", "నన్ను", "నిన్ను", "తన్ను",
    "అతడు", "అతఁడు", "ఆతఁడు", "ఇతడు", "ఇతఁడు", "ఈతఁడు", "ఎవడు", "ఎవఁడు", "ఎవతె", "ఎవ్వడు",
    "ఈమె", "అతివ", "వాఁడె", "వీడు", "వీరు", "వీరలు", "వారలు", "మీరలు", "మేమెల్ల",
    "ఏల", "ఏలన", "ఏలనో", "ఎందుకు", "ఎందుకన", "ఎట్టి", "అట్టి", "ఇట్టి", "ఏ", "ఈ", "ఆ",
    "అవ్వాడు", "ఇవ్వాడు", "తమ", "తమరు", "తమకు", "తమచే", "అందఱు", "అందరు", "ఎల్లరు",
    "ఎల్లవారు", "ఎల్లప్పుడు", "ఎల్లెడల", "ఎల్లయెడ", "సకల", "సమస్త", "సర్వ", "పలు", "పెక్కు",
    "పెక్కండ్రు", "కొందఱు", "కొందరు", "కొంత", "కొంచెము", "కొంచెం", "ఇంచుక", "ఒక్కింత", "ఒక్కొక్క",
    "మఱొక", "వేఱొక", "వేరొక", "ఇతర", "అన్య", "ఇరువురు", "ఇద్దరు", "ముగ్గురు", "నల్వురు",
    # Conjunctions, particles, postpositions
    "మరియు", "మఱియు", "కాని", "కానీ", "అయినను", "అయిన", "అని", "అను", "అన",
    "ఇక", "ఇంక", "ఇంకా", "అటు", "ఇటు", "ఎటు", "అట్లు", "ఇట్లు", "ఎట్లు",
    "అప్పుడు", "ఇప్పుడు", "ఎప్పుడు", "అక్కడ", "ఇక్కడ", "ఎక్కడ",
    "కూడ", "కూడా", "మాత్రము", "మాత్రమే", "వలె", "వలెన్", "వంటి", "బోలి", "పోలి",
    "కొఱకు", "కొరకు", "కోసము", "వలన", "కంటె", "కంటే", "నుండి", "నుంచి",
    "యొక్క", "లో", "లోన", "లోపల", "అందు", "అందున్", "పైన", "మీద", "కింద", "క్రింద",
    "తోడ", "తో", "చేత", "చేతన్", "ద్వారా", "గూర్చి", "గురించి", "వద్ద", "చెంత",
    "కదా", "కద", "సుమతీ", "సుమా", "అయ్యో", "ఓ", "ఓరీ", "హే", "ఆహా",
    "యును", "ను", "యు", "గదా", "గద", "కదే", "కదె", "కదయ్యా", "సుమీ", "సుమి", "సుమ్ము",
    "అయ్య", "ఔరా", "ఔర", "అహో", "అహహ", "అక్కట", "అక్కటా", "ఔనౌను", "కాదె", "కాదా",
    "ఏమో", "ఏమె", "ఏలా", "తగునె", "మేలు", "ఇదె", "అదె", "ఎదె", "ఇదిగో", "అదిగో", "ఇదే", "అదే",
    "ఎంత", "అంత", "ఇంత", "ఎంతటి", "అంతటి", "ఇంతటి", "అంతట", "ఇంతట", "ఎంతయు", "అంతయు", "ఇంతయు",
    "ఎందు", "ఎందుల", "ఎందఱు", "ఎందరు", "ఎవ్వరి", "ఎవరి", "ఎవరిని", "ఎవ్వరిని", "ఎవ్వరికి",
    # Discourse connectives & adverbials
    "అంతన్", "ఇంతన్", "ఆపై", "అనంతరము", "తదనంతరము", "తరువాత", "తఱువాత",
    "అపుడు", "అప్పుడె", "అపుడె", "ఇపుడు", "ఎపుడు", "ఆక్షణమున", "ఒక్కపరి", "ఒకమాఱు",
    "మఱల", "మరల", "మఱొకమాఱు", "మఱి", "మరి", "కావున", "కావునన్", "కనుక", "కనుకనే", "అందువలన",
    "అందుచేత", "అందుచేతన్", "ఇందుచేత", "అనగా", "అనగ", "ఏమనగా", "ఏమన", "ఏమనిన", "అనిన", "అనినను",
    "అయినచో", "అయ్యెనేని", "అటులైన", "అట్లైన", "ఐనను", "ఐన", "ఐతే", "అయితే", "కానిచో",
    "ఎటులైన", "ఎట్లైన", "ఎట్లయినను", "ఎంతయును", "ఎన్నడును", "ఎన్నడు", "ఎన్నడైనను", "ఎన్నటికిని",
    "ఇంకను", "ఇంకెను", "ఇప్పటికి", "అప్పటికి", "అప్పటి", "ఇప్పటి", "ఎప్పటి", "నిత్యము", "సతతము",
    "అనిశము", "అనిశంబు", "ఎల్లపుడు", "ఎపుడును", "ఒకవేళ", "ఒక్కపుడు", "ఒకప్పుడు", "ఒకనాడు",
    "ఒక్కనాడు", "ఒకనాఁడు", "ఒకింత", "ఒకయెడ", "ఒకచో", "ఒకచోట", "ఒకతరి", "ఒకవేళన్",
    # Postpositions & relators
    "కడ", "కడన్", "ఎడ", "ఎడన్", "ఎదుట", "ఎదుటన్", "ముందు", "ముందర", "వెనుక", "వెనుకన్", "వెంట",
    "వెంటన్", "ప్రక్క", "పక్క", "పార్శ్వమున", "సమీపమున", "చెంగట", "చెంతన్", "దాపున", "దరిని", "దరి",
    "నడుమ", "నడుమన్", "మధ్యమున", "నడిమి", "అడుగున", "అడుగు", "పైనన్", "మీదన్", "మీదట",
    "క్రిందన్", "దిగువ", "లోపలన్", "లోనన్", "లోనే", "బయట", "వెలుపల", "వెలిని",
    "పట్టి", "పట్టున", "పట్టున్", "కొలది", "కొలదిన్", "దాక", "దాకా", "వఱకు", "వరకు", "వరకున్",
    "తఱి", "తఱిన్", "సమయమున", "కాలమున", "వేళ", "వేళన్", "వేళను", "తరి", "తరిన్", "ఎడల", "యెడల", "యెడ",
    "గూర్చిన", "ప్రకారము", "ప్రకారం", "విధమున", "విధముగ", "రీతి", "రీతిని",
    # Auxiliary / copular / existential & numerals
    "ఒక", "ఒక్క", "ఒకటి", "ఒక్కటి", "రెండు", "ఇరు", "మూడు", "ముప్పది", "నాలుగు", "నాల్గు",
    "ఐదు", "అయిదు", "ఆరు", "ఏడు", "ఎనిమిది", "తొమ్మిది", "పది", "పదునొకండు", "పండ్రెండు", "ఇరువది",
    "నూఱు", "నూరు", "వంద", "వేయి", "వెయ్యి", "లక్ష", "కోటి", "పదివేల", "అనేక",
    "ఎల్ల", "అన్ని", "కొన్ని", "చాల", "చాలా", "మిక్కిలి", "బహు", "అతి", "మహా", "తగ", "తగు", "వలయు", "వద్దు",
    "ఉండు", "ఉండె", "అగు", "అయ్యె", "అవును", "కాదు", "లేదు", "లేక", "లేని",
    "ఉన్నది", "ఉన్నాడు", "ఉన్నారు", "ఉన్నవి", "ఉన్న", "ఉండెను", "ఉండిరి", "ఉండిన", "ఉండగా", "ఉండగ",
    "ఉండును", "ఉండెడి", "ఉండెడు", "ఉండుట", "అయ్యెను", "అయ్యిరి", "అయ్యెడి", "అగును", "అగుదురు", "అగుచు",
    "అగుటచే", "అగుట", "కావలెను", "కావలయు", "వలెను", "వలయును", "వలదు", "వలదని", "వలనా", "కాకుండ",
    "కలదు", "కలదె", "కలవు", "కలిగిన", "కలిగి", "కలిగెను", "కల", "కలుగు", "లేదె", "లేరు", "లేవు",
    "లేడు", "లేకయే", "లేకుండ", "లేకుండగ", "కాదయ్యా", "కారు", "కావు", "కాడు",
}

FUNCTION_WORD_CLASSES: Dict[str, Set[str]] = {
    "pronoun_1st": {"నేను", "ఏను", "నా", "నాకు", "నన్ను", "మేము", "మా", "మాకు", "మేమెల్ల"},
    "pronoun_2nd": {"నీవు", "నీ", "నీకు", "నిన్ను", "మీరు", "మీ", "మీకు", "మీరలు", "తమరు"},
    "pronoun_3rd": {"వాడు", "వాఁడు", "అతడు", "అతఁడు", "ఆతఁడు", "ఇతడు", "ఇతఁడు", "ఆమె", "ఈమె", "వారు", "వారలు", "వీరు", "వీరలు", "అది", "ఇది", "అవి", "ఇవి"},
    "reflexive": {"తాను", "తను", "తన", "తనకు", "తన్ను", "తాము", "తమ", "తమకు"},
    "interrogative": {"ఎవరు", "ఎవ్వరు", "ఎవడు", "ఎవఁడు", "ఏది", "ఏమి", "ఏల", "ఎందుకు", "ఎందుకన", "ఎక్కడ", "ఎప్పుడు", "ఎట్లు", "ఎటు", "ఎంత", "ఎన్నడు", "ఏమో", "ఏలా"},
    "demonstrative": {"ఈ", "ఆ", "ఇదె", "అదె", "ఇదిగో", "అదిగో", "ఇట్టి", "అట్టి", "అంత", "ఇంత", "ఇట్లు", "అట్లు"},
    "conjunction": {"మరియు", "మఱియు", "కాని", "కానీ", "అయినను", "కావున", "కనుక", "అయితే", "ఐతే", "ఐనను", "అనగా", "యును", "యు", "ను", "లేక"},
    "postposition": {"కొఱకు", "కొరకు", "కోసము", "వలన", "కంటె", "కంటే", "నుండి", "నుంచి", "యొక్క", "తో", "చేత", "చేతన్", "ద్వారా", "గూర్చి", "గురించి", "వద్ద", "చెంత", "కడ", "ఎడ", "వఱకు", "వరకు", "దాక", "దాకా"},
    "interjection": {"అయ్యో", "ఓ", "ఓరీ", "హే", "ఆహా", "ఔరా", "అహో", "అక్కటా", "అక్కట", "అహహ"},
    "emphatic": {"కదా", "కద", "గదా", "గద", "సుమా", "సుమీ", "సుమి", "కదే", "కదె", "ఏ"},
    "copula_existential": {"ఉండు", "ఉండె", "అగు", "అయ్యె", "అవును", "కాదు", "లేదు", "కలదు", "కలవు", "లేరు", "లేవు", "లేడు", "కారు", "కావు", "కాడు"},
    "numeral": {"ఒక", "ఒక్క", "ఒకటి", "రెండు", "మూడు", "నాలుగు", "ఐదు", "ఆరు", "ఏడు", "ఎనిమిది", "తొమ్మిది", "పది", "నూరు", "వంద", "వేయి", "వెయ్యి"},
    "quantifier": {"ఎల్ల", "అన్ని", "కొన్ని", "చాల", "చాలా", "మిక్కిలి", "బహు", "అతి", "మహా", "పలు", "పెక్కు", "సకల", "సమస్త", "సర్వ", "కొంత", "ఇంచుక", "ఒక్కింత"},
}

# ---------------------------------------------------------------------------
# 6. Morphology: Vibhakti (Cases), Kārakas, Verbal Suffixes, Sandhi, Samāsa
# ---------------------------------------------------------------------------

# Ordered longest-first for greedy suffix stripping
VIBHAKTI_SUFFIXES: List[Tuple[str, str, str, str]] = [
    ("నిమిత్తము", "Caturthī (4th)", "Sampradāna (Purpose)", "DAT"),
    ("కొఱకున్", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("కొఱకై", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("కొఱకు", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("కొరకు", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("కోసము", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("లోపలన్", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("లోపల", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("యందున్", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("యందు", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("చేతను", "Tṛtīyā (3rd)", "Karaṇa (Instrument)", "INS"),
    ("చేతన్", "Tṛtīyā (3rd)", "Karaṇa (Instrument)", "INS"),
    ("చేత", "Tṛtīyā (3rd)", "Karaṇa (Instrument)", "INS"),
    ("తోడన్", "Tṛtīyā (3rd)", "Sahārtha / Karaṇa", "COM"),
    ("తోడ", "Tṛtīyā (3rd)", "Sahārtha / Karaṇa", "COM"),
    ("వలనన్", "Pañcamī (5th)", "Apādāna (Source)", "ABL"),
    ("వలన", "Pañcamī (5th)", "Apādāna (Source)", "ABL"),
    ("కంటెన్", "Pañcamī (5th)", "Apādāna (Comparative)", "ABL"),
    ("కంటె", "Pañcamī (5th)", "Apādāna (Comparative)", "ABL"),
    ("కన్నను", "Pañcamī (5th)", "Apādāna (Comparative)", "ABL"),
    ("కన్న", "Pañcamī (5th)", "Apādāna (Comparative)", "ABL"),
    ("నుండి", "Pañcamī (5th)", "Apādāna (Source)", "ABL"),
    ("నుంచి", "Pañcamī (5th)", "Apādāna (Source)", "ABL"),
    ("పట్టున", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("యొక్క", "Ṣaṣṭhī (6th)", "Sambandha (Genitive)", "GEN"),
    ("అందున్", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("అందు", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("లవలన", "Pañcamī (5th) Pl.", "Apādāna (Source)", "ABL"),
    ("లకంటె", "Pañcamī (5th) Pl.", "Apādāna (Comparative)", "ABL"),
    ("లందు", "Saptamī (7th) Pl.", "Adhikaraṇa (Locative)", "LOC"),
    ("లను", "Dvitīyā (2nd) Pl.", "Karma (Patient/Object)", "ACC"),
    ("లన్", "Dvitīyā (2nd) Pl.", "Karma (Patient/Object)", "ACC"),
    ("లకున్", "Ṣaṣṭhī/Caturthī Pl.", "Sampradāna / Sambandha", "DAT"),
    ("లకు", "Ṣaṣṭhī/Caturthī Pl.", "Sampradāna / Sambandha", "DAT"),
    ("లలో", "Saptamī (7th) Pl.", "Adhikaraṇa (Locative)", "LOC"),
    ("లతో", "Tṛtīyā (3rd) Pl.", "Karaṇa (Comitative)", "INS"),
    ("లచే", "Tṛtīyā (3rd) Pl.", "Karaṇa (Instrument)", "INS"),
    ("ఎడన్", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("ఎడ", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("కడన్", "Saptamī (7th)", "Adhikaraṇa (Proximal)", "LOC"),
    ("కడ", "Saptamī (7th)", "Adhikaraṇa (Proximal)", "LOC"),
    ("కున్", "Ṣaṣṭhī/Caturthī", "Sampradāna / Sambandha", "DAT"),
    ("కిన్", "Ṣaṣṭhī/Caturthī", "Sampradāna / Sambandha", "DAT"),
    ("తోన్", "Tṛtīyā (3rd)", "Karaṇa (Comitative)", "INS"),
    ("లోన్", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("లోన", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("కై", "Caturthī (4th)", "Sampradāna (Recipient)", "DAT"),
    ("చే", "Tṛtīyā (3rd)", "Karaṇa (Instrument)", "INS"),
    ("తో", "Tṛtīyā (3rd)", "Karaṇa (Comitative)", "INS"),
    ("లో", "Saptamī (7th)", "Adhikaraṇa (Locative)", "LOC"),
    ("కు", "Ṣaṣṭhī/Caturthī", "Sampradāna / Sambandha", "DAT"),
    ("కి", "Ṣaṣṭhī/Caturthī", "Sampradāna / Sambandha", "DAT"),
    ("ను", "Dvitīyā (2nd)", "Karma (Patient/Object)", "ACC"),
    ("ని", "Dvitīyā (2nd)", "Karma (Patient/Object)", "ACC"),
    ("న్", "Dvitīyā / Druta", "Karma / Locative", "ACC"),
    ("ండ్రు", "Prathamā (1st) Pl. Archaic Hum.", "Kartā (Agent/Subject)", "NOM"),
    ("ంబు", "Prathamā (1st) Archaic", "Kartā (Agent/Subject)", "NOM"),
    ("మ్ము", "Prathamā (1st) Classical", "Kartā (Agent/Subject)", "NOM"),
    ("ండు", "Prathamā (1st) Archaic Masc.", "Kartā (Agent/Subject)", "NOM"),
    ("ము", "Prathamā (1st)", "Kartā (Agent/Subject)", "NOM"),
    ("డు", "Prathamā (1st) Masc.", "Kartā (Agent/Subject)", "NOM"),
    ("వు", "Prathamā (1st)", "Kartā (Agent/Subject)", "NOM"),
    ("లు", "Prathamā (1st) Pl.", "Kartā (Agent/Subject)", "NOM"),
    ("ల్", "Prathamā (1st) Pl.", "Kartā (Agent/Subject)", "NOM"),
    ("రు", "Prathamā (1st) Pl. Hum.", "Kartā (Agent/Subject)", "NOM"),
    ("ఱు", "Prathamā (1st) Pl. Hum. Archaic", "Kartā (Agent/Subject)", "NOM"),
]

VOCATIVE_PARTICLES: Set[str] = {
    "ఓ", "ఓయి", "ఓరీ", "ఓరి", "ఓయమ్మా", "ఓసీ", "ఓసి", "ఓహో", "ఏల", "ఏమయ్యా", "ఔరా",
    "అయ్యా", "అమ్మా", "తండ్రీ", "తల్లీ", "ఇంతీ", "చెలీ", "సఖీ", "సుమతీ", "కుమారా", "రాజా",
    "ప్రభూ", "స్వామీ", "దేవా", "దేవీ", "నాథా", "నాయకా", "పుత్రా", "వత్సా", "భూపాలా", "నరేంద్రా",
}

POSTPOSITION_RELATORS: Set[str] = {
    "కడ", "ఎడ", "ఎడల", "ఎదుట", "ముందు", "వెనుక", "వెంట", "పక్క", "ప్రక్క", "సమీపమున", "చెంత", "దాపున",
    "నడుమ", "అడుగున", "మీద", "మీదట", "క్రింద", "కింద", "లోపల", "వెలుపల", "బయట", "దరి", "దిగువ",
    "కంటె", "కంటే", "వలన", "చేత", "కొఱకు", "కొరకు", "కోసము", "నుండి", "నుంచి", "వఱకు", "వరకు", "దాక",
    "గూర్చి", "గురించి", "పట్టి", "కొలది", "తోడ", "తో", "అనుసరించి", "బట్టి", "ప్రకారము", "ప్రకారం",
}

VERB_SUFFIXES: List[Tuple[str, str, str, str]] = [
    ("ుచుండెను", "Finite Verb (సమాపక క్రియ)", "Past Progressive", "3sg/pl"),
    ("చుండెను", "Finite Verb (సమాపక క్రియ)", "Past Progressive", "3sg/pl"),
    ("చున్నాడు", "Finite Verb (సమాపక క్రియ)", "Present Progressive", "3sg.m"),
    ("చున్నది", "Finite Verb (సమాపక క్రియ)", "Present Progressive", "3sg.fn"),
    ("చున్నారు", "Finite Verb (సమాపక క్రియ)", "Present Progressive", "3pl.h"),
    ("ుటవలన", "Verbal Noun (భావార్థక)", "Verbal Noun + Ablative", "-"),
    ("ుచుండు", "Finite Verb (సమాపక క్రియ)", "Habitual Progressive", "3"),
    ("కుండగ", "Negative Absolutive (వ్యతిరేక క్త్వార్థక)", "Negative Infinitive/Absolutive", "-"),
    ("చుండు", "Finite Verb (సమాపక క్రియ)", "Habitual Progressive", "3"),
    ("ింపగా", "Causative (ప్రేరణార్థక)", "Causative Absolutive/Infinitive", "-"),
    ("ఇతిమి", "Finite Verb (సమాపక క్రియ)", "Past", "1pl"),
    ("ఇతిని", "Finite Verb (సమాపక క్రియ)", "Past", "1sg"),
    ("ఇతివి", "Finite Verb (సమాపక క్రియ)", "Past", "2sg"),
    ("ఇతిరి", "Finite Verb (సమాపక క్రియ)", "Past", "2pl/3pl"),
    ("ితిమి", "Finite Verb (సమాపక క్రియ)", "Past", "1pl"),
    ("ితిని", "Finite Verb (సమాపక క్రియ)", "Past", "1sg"),
    ("ితివి", "Finite Verb (సమాపక క్రియ)", "Past", "2sg"),
    ("ితిరి", "Finite Verb (సమాపక క్రియ)", "Past", "2pl/3pl"),
    ("ఎదను", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1sg"),
    ("ఎదము", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1pl"),
    ("ఎదవు", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "2sg"),
    ("ఎదరు", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "2pl/3pl"),
    ("ెదను", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1sg"),
    ("ెదము", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1pl"),
    ("ెదవు", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "2sg"),
    ("ెదరు", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "2pl/3pl"),
    ("ుదును", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1sg"),
    ("ుదురు", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "3pl"),
    ("ుదుము", "Finite Verb (సమాపక క్రియ)", "Hortative", "1pl"),
    ("ుదాము", "Finite Verb (సమాపక క్రియ)", "Hortative", "1pl"),
    ("ుదము", "Finite Verb (సమాపక క్రియ)", "Hortative", "1pl"),
    ("ుగాక", "Finite Verb (సమాపక క్రియ)", "Optative", "3"),
    ("ఁగాక", "Finite Verb (సమాపక క్రియ)", "Optative", "3"),
    ("ెనేని", "Conditional (హేత్వర్థక)", "Conditional (Archaic)", "-"),
    ("ెనని", "Quotative Complement", "Past + quotative", "-"),
    ("ినచో", "Conditional (హేత్వర్థక)", "Conditional", "-"),
    ("ినను", "Concessive (అప్యర్థక)", "Concessive", "-"),
    ("ుచున్", "Present Participle (శత్రర్థక)", "Present Participle (Druta)", "-"),
    ("ుటకై", "Infinitive (తుమున్నర్థక)", "Purposive Infinitive", "-"),
    ("ుటయు", "Verbal Noun (భావార్థక)", "Verbal Noun + and", "-"),
    ("ుటచే", "Verbal Noun (భావార్థక)", "Verbal Noun + Instrumental", "-"),
    ("ుటకు", "Infinitive (తుమున్నర్థక)", "Purposive Infinitive", "-"),
    ("బడెను", "Passive (కర్మార్థక)", "Passive Past", "3sg/pl"),
    ("బడిన", "Passive (కర్మార్థక)", "Passive Past Participle", "-"),
    ("ియున్", "Absolutive (క్త్వార్థక)", "Absolutive + and (Druta)", "-"),
    ("కుండ", "Negative Absolutive (వ్యతిరేక క్త్వార్థక)", "Negative Infinitive/Absolutive", "-"),
    ("ింపు", "Causative (ప్రేరణార్థక)", "Causative Stem", "-"),
    ("ించు", "Causative (ప్రేరణార్థక)", "Causative Stem", "-"),
    ("గలడు", "Finite Verb (సమాపక క్రియ)", "Future/Potential", "3sg.m"),
    ("గలదు", "Finite Verb (సమాపక క్రియ)", "Future/Potential", "3sg.fn"),
    ("గలరు", "Finite Verb (సమాపక క్రియ)", "Future/Potential", "3pl"),
    ("రాదు", "Negative Finite (నిషేధార్థక)", "Prohibitive/Negative", "3"),
    ("లేదు", "Negative Finite (నిషేధార్థక)", "Negative Existential", "3"),
    ("లేడు", "Negative Finite (నిషేధార్థక)", "Negative Existential", "3sg.m"),
    ("ెదన్", "Finite Verb (సమాపక క్రియ)", "Future/Habitual (Druta)", "1sg"),
    ("ినన్", "Conditional (హేత్వర్థక)", "Conditional (Druta)", "-"),
    ("ుచు", "Present Participle (శత్రర్థక)", "Present Participle", "-"),
    ("చున్", "Present Participle (శత్రర్థక)", "Present Participle", "-"),
    ("దురు", "Finite Verb (సమాపక క్రియ)", "Habitual", "3pl"),
    ("దును", "Finite Verb (సమాపక క్రియ)", "Habitual", "1sg"),
    ("దువు", "Finite Verb (సమాపక క్రియ)", "Habitual", "2sg"),
    ("దము", "Finite Verb (సమాపక క్రియ)", "Hortative", "1pl"),
    ("ును", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "3sg/pl"),
    ("ునే", "Finite Verb (సమాపక క్రియ)", "Future/Habitual (Interrogative)", "3"),
    ("ుము", "Finite Verb (సమాపక క్రియ)", "Imperative (Sg.)", "2sg"),
    ("ుడు", "Finite Verb (సమాపక క్రియ)", "Imperative (Pl./Resp.)", "2pl"),
    ("ండి", "Finite Verb (సమాపక క్రియ)", "Imperative (Respectful)", "2pl"),
    ("కొను", "Reflexive Verb (ఆత్మార్థక)", "Base/Habitual", "-"),
    ("కొని", "Absolutive (క్త్వార్థక)", "Past Absolutive", "-"),
    ("బడు", "Passive (కర్మార్థక)", "Passive Stem", "-"),
    ("పడు", "Passive (కర్మార్థక)", "Passive Stem", "-"),
    ("ియు", "Absolutive (క్త్వార్థక)", "Absolutive + and", "-"),
    ("కయే", "Negative Absolutive (వ్యతిరేక క్త్వార్థక)", "Negative Participle (Emphatic)", "-"),
    ("ఎను", "Finite Verb (సమాపక క్రియ)", "Past", "3sg/pl"),
    ("ెను", "Finite Verb (సమాపక క్రియ)", "Past", "3sg/pl"),
    ("ెన్", "Finite Verb (సమాపక క్రియ)", "Past (Druta)", "3sg/pl"),
    ("ెడు", "Relative Participle (కృదంత)", "Present/Habitual Participle", "-"),
    ("ెడి", "Relative Participle (కృదంత)", "Present/Habitual Participle", "-"),
    ("ెద", "Finite Verb (సమాపక క్రియ)", "Future/Habitual", "1sg"),
    ("ెనే", "Finite Verb (సమాపక క్రియ)", "Past (Emphatic)", "3sg/pl"),
    ("ెనా", "Finite Verb (సమాపక క్రియ)", "Past (Interrogative)", "3sg/pl"),
    ("ెగ", "Finite Verb (సమాపక క్రియ)", "Past (Poetic)", "3sg/pl"),
    ("ిన", "Past Participle (భూత కృదంత)", "Past Relative Participle", "-"),
    ("ిరి", "Finite Verb (సమాపక క్రియ)", "Past", "3pl"),
    ("ిరే", "Finite Verb (సమాపక క్రియ)", "Past (Emphatic)", "3pl"),
    ("ిరా", "Finite Verb (సమాపక క్రియ)", "Past (Interrogative)", "3pl"),
    ("ితి", "Finite Verb (సమాపక క్రియ)", "Past", "1sg/2sg"),
    ("ుట", "Verbal Noun (భావార్థక)", "Verbal Noun", "-"),
    ("చు", "Present Participle (శత్రర్థక)", "Present Participle", "-"),
    ("గల", "Participle (కృదంత)", "Potential Participle", "-"),
    ("అక", "Negative Participle (వ్యతిరేక క్త్వార్థక)", "Negative Participle", "-"),
    ("డు", "Negative Finite (నిషేధార్థక)", "Negative", "3sg.m"),
    ("దు", "Negative Finite (నిషేధార్థక)", "Negative", "3sg"),
    ("రు", "Negative Finite (నిషేధార్థక)", "Negative", "3pl"),
    ("క", "Negative Participle (వ్యతిరేక)", "Negative", "-"),
    ("ని", "Negative/Past Participle", "Participle", "-"),
    ("ి", "Absolutive (క్త్వార్థక)", "Past Absolutive", "-"),
    ("న్", "Infinitive (తుమున్నర్థక)", "Infinitive", "-"),
]

COMMON_VERB_STEMS: Set[str] = {
    "చేయు", "చేస", "చేసి", "చెప్పు", "చెప్ప", "చూచు", "చూడ", "చూసి",
    "వచ్చు", "వచ్చ", "వచ్చి", "పోవు", "పోయ", "పోయి", "ఇచ్చు", "ఇచ్చ", "ఇచ్చి",
    "తీసు", "కొను", "అను", "అని", "అన", "ఉండు", "ఉండ", "అగు", "అయ్య", "అయి",
    "పల్కు", "పలిక", "పలుకు", "నిల్చు", "నిలిచ", "వెడలు", "నడచు", "నడిచ",
    "పొందు", "పొంద", "కను", "కని", "కల", "కలుగు", "కలిగ", "విను", "విని",
    "చదువు", "వ్రాసు", "పాడు", "ఆడు", "కోరు", "మెచ్చు", "మెచ్చ", "మొక్కు",
    "పూజించు", "స్తుతించు", "రక్షించు", "పాలించు", "జీవించు", "ధరించు", "భజించు",
    "స్మరించు", "వసించు", "జయించు", "వర్ణించు", "తలంచు", "తలచ", "ఎఱుగు", "ఎరుగు",
    "తెలుసు", "తెలియ", "మఱచు", "మరచ", "పెంచు", "పంచు", "కట్టు", "కొట్టు",
    "పెట్టు", "తిను", "త్రాగు", "నిద్రించు", "నవ్వు", "ఏడ్చు", "చంపు", "చంప",
    # Movement
    "ఏగు", "ఏగుదెంచు", "ఏతెంచు", "ఏతెంచె", "చనుదెంచు", "చనుదెంచె", "చొచ్చు", "ఎక్కు", "దిగు", "దూకు", "దుముకు",
    "పరుగెత్తు", "పరువెత్తు", "పాఱు", "పాఱి", "ఎగురు", "ఎగిరి", "నడువు", "నడచి", "వెళ్ళు", "వెడలి", "తరలు", "తరలి",
    "చొరబడు", "ప్రవేశించు", "నిష్క్రమించు", "ఈదు", "తేలు", "మునుగు", "మునిగి", "తిరుగు", "తిరిగి", "మరలు", "మరలి",
    "చేరు", "చేరి", "చేరుకొను", "సమీపించు", "అరుదెంచు", "అరుదెంచె", "అరిగె", "అరిగి", "పయనించు", "పోవుచు",
    # Speech / cognition
    "పలికి", "పలికె", "నుడువు", "నుడివి", "నుడివె", "వచించు", "ఉపదేశించు", "ఆజ్ఞాపించు", "ప్రశ్నించు",
    "అడుగు", "అడిగి", "కోరి", "వేడు", "వేడి", "వేడుకొను", "ప్రార్థించు", "విన్నవించు", "మొఱపెట్టు", "తెలుపు", "తెలిపి",
    "ఎఱిగించు", "ఎరిగించు", "నుతించు", "స్తవించు", "పొగడు", "పొగడి", "కొనియాడు", "కీర్తించు", "కీర్తించి", "శపించు",
    "దీవించు", "ఆశీర్వదించు", "ఊహించు", "భావించు", "భావించి", "ఎంచు", "ఎంచి", "తలఁచు", "తలఁచి",
    "తలంచి", "చింతించు", "చింతించి", "ధ్యానించు", "ఎఱిగి", "తెలియు", "తెలిసి", "గ్రహించు", "గుర్తించు",
    "మఱచి", "స్మరించి", "నమ్ము", "నమ్మి", "సందేహించు", "సంశయించు", "వింటి", "వినుము",
    # Perception / body / emotion
    "కాంచు", "కాంచి", "చూచి", "చూచెను", "తిలకించు", "తిలకించి", "వీక్షించు", "ఈక్షించు", "గాంచు", "గాంచి",
    "తొడగు", "తొడుగు", "ధరియించు", "ధరియించి", "ఒప్పు", "ఒప్పారు", "ఒప్పెడు", "ఒప్ప", "ఒప్పె", "అలరు", "అలరారు",
    "మెఱయు", "మెఱసి", "వెలయు", "వెలసి", "వెలుగు", "ప్రకాశించు", "తొలకు", "తొలంకు", "కులుకు", "నిగనిగలాడు",
    "కోపించు", "కోపగించు", "క్రోధించు", "భయపడు", "వెఱచు", "వెఱచి", "భీతిల్లు", "వణకు", "వణకి", "కంపించు",
    "సంతసించు", "సంతోషించు", "హర్షించు", "మురియు", "ముదమందు", "ఆనందించు", "ఏడ్చి", "విలపించు", "విలపించి", "రోదించు",
    "దుఃఖించు", "శోకించు", "కుములు", "కుందు", "కుమిలి", "చింతిల్లు", "అనురాగించు", "ప్రేమించు", "వలచు", "వలచి",
    # Action / ritual / social
    "వేయు", "వేసి", "వేసె", "తెచ్చు", "తెచ్చి", "తెమ్ము", "తెచ్చె", "ఇచ్చెను", "ఈయు", "కాచు", "కాచి",
    "కాపాడు", "కాపాడి", "రక్షించి", "పోషించు", "పోషించి", "పాలించి", "ఏలు", "ఏలి", "ఏలెను", "పాలుపడు", "కొలుచు", "కొలిచి",
    "సేవించు", "సేవించి", "పూజించి", "అర్చించు", "అర్చించి", "హవించు", "యజించు", "ఇచ్చుచు",
    "చెల్లించు", "చెల్లు", "చెల్లెను", "గెలుచు", "గెలిచి", "గెలిచె", "ఓడు", "ఓడి", "ఓడెను", "ఓడించు", "చంపి", "చంపెను",
    "వధించు", "వధించి", "సంహరించు", "సంహరించి", "కూల్చు", "కూల్చి", "కూలు", "కూలి", "కూలెను", "పడు", "పడి", "పడెను",
    "కొట్టి", "కొట్టెను", "కొట్టుచు", "మొత్తు", "మొత్తి", "పొడుచు", "పొడిచి", "వ్రేయు", "వ్రేసి", "గుచ్చు", "గ్రుచ్చి",
    "ఎత్తు", "ఎత్తి", "ఎత్తెను", "మోయు", "మోసి", "మోసెను", "దాల్చు", "దాల్చి", "దాల్చెను", "తాల్చు", "తాల్చి", "తాల్చెను",
    "ఆడి", "ఆడెను", "పాడి", "పాడెను", "నటించు", "నృత్యమాడు", "కూయు", "కూసి", "కూసెను", "మ్రోగు", "మ్రోగి", "మ్రోయు",
    "చదివి", "చదివెను", "వ్రాసి", "వ్రాసెను", "లిఖించు", "రచించు", "రచించి", "కూర్చు", "కూర్చి", "కూర్చెను", "కూర్చుండు",
    "కూర్చుండి", "నిలుచు", "నిలిచి", "నిలిచెను", "నిలువు", "నిలిపి", "నిలుపు", "లేచు", "లేచి", "లేచెను", "లేపు", "లేపి",
    "పండు", "పండి", "పండెను", "పొడగను", "పొడసూపు", "పొడమి", "పొడమెను", "పుట్టు", "పుట్టి", "పుట్టెను", "పుట్టించు",
    "చచ్చు", "చచ్చి", "చచ్చెను", "మరణించు", "మరణించి", "మడియు", "మడిసి", "మడిసెను", "గతించు", "గతించి", "ఏగె",
    "కలయు", "కలసి", "కలసెను", "కూడు", "కూడి", "కూడెను", "కూడగొను", "చేర్చు", "చేర్చి", "చేర్చెను", "ఎడబాయు", "ఎడబాసి",
    "విడుచు", "విడిచి", "విడిచెను", "వదలు", "వదలి", "వదలెను", "త్యజించు", "త్యజించి", "ఈడ్చు", "ఈడ్చి", "లాగు", "లాగి",
    "తోయు", "తోసి", "తోసెను", "త్రోయు", "త్రోచి", "త్రోసెను", "తాకు", "తాకి", "తాకెను", "తగులు", "తగిలి", "తగిలెను",
}

SAMASA_PREFIXES: List[Tuple[str, str]] = [
    ("మహా", "Karmadhāraya"),
    ("పరమ", "Karmadhāraya"),
    ("సర్వ", "Karmadhāraya / Tatpuruṣa"),
    ("దేవ", "Tatpuruṣa"),
    ("రాజ", "Tatpuruṣa"),
    ("ధర్మ", "Tatpuruṣa"),
    ("లోక", "Tatpuruṣa"),
    ("విశ్వ", "Tatpuruṣa"),
    ("సూర్య", "Tatpuruṣa"),
    ("చంద్ర", "Tatpuruṣa"),
    ("నవ", "Dvigu / Karmadhāraya"),
    ("త్రి", "Dvigu"),
    ("చతుర్", "Dvigu"),
    ("పంచ", "Dvigu"),
    ("సప్త", "Dvigu"),
    ("అష్ట", "Dvigu"),
    ("దశ", "Dvigu"),
    ("శత", "Dvigu"),
    ("సహస్ర", "Dvigu"),
    ("సు", "Prādi / Karmadhāraya"),
    ("కు", "Prādi / Karmadhāraya"),
    ("అతి", "Avyayībhāva / Prādi"),
    ("ప్రతి", "Avyayībhāva"),
    ("యథా", "Avyayībhāva"),
    ("నిర్", "Avyayībhāva / Bahuvrīhi"),
    ("నిస్", "Bahuvrīhi"),
    ("దుర్", "Bahuvrīhi"),
    ("సద్", "Karmadhāraya"),
    ("పుణ్య", "Karmadhāraya"),
    ("దివ్య", "Karmadhāraya"),
    ("రత్న", "Tatpuruṣa"),
    ("కనక", "Tatpuruṣa"),
    ("సువర్ణ", "Karmadhāraya"),
    ("నీల", "Karmadhāraya / Bahuvrīhi"),
    ("శ్వేత", "Karmadhāraya"),
    ("కమల", "Bahuvrīhi / Upamita"),
    ("పద్మ", "Bahuvrīhi / Upamita"),
    ("శ్రీ", "Karmadhāraya"),
    ("ఆది", "Karmadhāraya / Tatpuruṣa"),
    ("సహ", "Bahuvrīhi (sahārtha)"),
    ("అసత్", "Naña-tatpuruṣa"),
    ("సత్", "Karmadhāraya"),
    ("ప్రియ", "Karmadhāraya / Tatpuruṣa"),
    ("హేమ", "Tatpuruṣa"),
    ("కాంచన", "Tatpuruṣa"),
    ("మణి", "Tatpuruṣa"),
    ("ముక్తా", "Tatpuruṣa"),
    ("భూ", "Tatpuruṣa"),
    ("జల", "Tatpuruṣa"),
    ("వన", "Tatpuruṣa"),
    ("గిరి", "Tatpuruṣa"),
    ("నగ", "Tatpuruṣa"),
    ("సాగర", "Tatpuruṣa"),
    ("నర", "Tatpuruṣa"),
    ("నృప", "Tatpuruṣa"),
    ("భూప", "Tatpuruṣa"),
    ("సుర", "Tatpuruṣa"),
    ("అమర", "Tatpuruṣa"),
    ("అసుర", "Tatpuruṣa"),
    ("దానవ", "Tatpuruṣa"),
    ("రాక్షస", "Tatpuruṣa"),
    ("ఋషి", "Tatpuruṣa"),
    ("ముని", "Tatpuruṣa"),
    ("యతి", "Tatpuruṣa"),
    ("బ్రహ్మ", "Tatpuruṣa"),
    ("వేద", "Tatpuruṣa"),
    ("శాస్త్ర", "Tatpuruṣa"),
    ("కావ్య", "Tatpuruṣa"),
    ("కవి", "Tatpuruṣa"),
    ("విద్యా", "Tatpuruṣa"),
    ("జ్ఞాన", "Tatpuruṣa"),
    ("భక్తి", "Tatpuruṣa"),
    ("కీర్తి", "Tatpuruṣa"),
    ("యశో", "Tatpuruṣa"),
    ("ధన", "Tatpuruṣa"),
    ("ధాన్య", "Tatpuruṣa"),
    ("గో", "Tatpuruṣa"),
    ("అశ్వ", "Tatpuruṣa"),
    ("గజ", "Tatpuruṣa"),
    ("మృగ", "Tatpuruṣa"),
    ("విహగ", "Tatpuruṣa"),
    ("ఖగ", "Tatpuruṣa"),
    ("హంస", "Tatpuruṣa"),
    ("మయూర", "Tatpuruṣa"),
    ("మధుర", "Karmadhāraya"),
    ("మనోహర", "Karmadhāraya"),
    ("సుందర", "Karmadhāraya"),
    ("సరస", "Karmadhāraya"),
    ("ఘన", "Karmadhāraya / Upamita"),
    ("కాల", "Karmadhāraya / Tatpuruṣa"),
    ("అంబుజ", "Bahuvrīhi / Upamita"),
    ("అరవింద", "Bahuvrīhi / Upamita"),
    ("నీరజ", "Bahuvrīhi / Upamita"),
    ("పంకజ", "Bahuvrīhi / Upamita"),
    ("సరోజ", "Bahuvrīhi / Upamita"),
    ("ఇందు", "Bahuvrīhi / Upamita"),
    ("శశి", "Bahuvrīhi / Upamita"),
    ("మీన", "Bahuvrīhi / Upamita"),
    ("కుసుమ", "Tatpuruṣa"),
    ("పుష్ప", "Tatpuruṣa"),
    ("కాంతా", "Tatpuruṣa"),
]

SAMASA_HEADS: List[Tuple[str, str]] = [
    ("నాథుడు", "Tatpuruṣa / Bahuvrīhi"),
    ("నాథ", "Tatpuruṣa"),
    ("పతి", "Tatpuruṣa"),
    ("రాజు", "Tatpuruṣa"),
    ("రాజ", "Tatpuruṣa"),
    ("ఈశ్వరుడు", "Tatpuruṣa"),
    ("ఈశుడు", "Tatpuruṣa"),
    ("దేవుడు", "Tatpuruṣa"),
    ("దేవి", "Tatpuruṣa"),
    ("కమలము", "Rūpaka / Karmadhāraya"),
    ("పద్మము", "Rūpaka / Karmadhāraya"),
    ("లోచన", "Bahuvrīhi"),
    ("నయన", "Bahuvrīhi"),
    ("వదన", "Bahuvrīhi"),
    ("ముఖ", "Bahuvrīhi"),
    ("పాణి", "Bahuvrīhi"),
    ("ధర", "Upapada Tatpuruṣa"),
    ("కరుడు", "Upapada Tatpuruṣa"),
    ("నందనుడు", "Tatpuruṣa"),
    ("పుత్రుడు", "Tatpuruṣa"),
    ("సుతుడు", "Tatpuruṣa"),
    ("తనయుడు", "Tatpuruṣa"),
    ("మయము", "Taddhita / Tatpuruṣa"),
    ("రూపము", "Karmadhāraya"),
    ("సాగరము", "Rūpaka / Tatpuruṣa"),
    ("నిలయము", "Tatpuruṣa"),
    ("మందిరము", "Tatpuruṣa"),
    ("పురము", "Tatpuruṣa"),
    ("నగరము", "Tatpuruṣa"),
    ("వనము", "Tatpuruṣa"),
    ("వరుడు", "Tatpuruṣa"),
    ("శ్రేష్ఠుడు", "Tatpuruṣa"),
    ("శిఖామణి", "Rūpaka / Tatpuruṣa"),
    ("మణి", "Rūpaka / Tatpuruṣa"),
    ("వల్లభుడు", "Tatpuruṣa"),
    ("వల్లభ", "Tatpuruṣa"),
    ("కాంత", "Tatpuruṣa / Bahuvrīhi"),
    ("కాంతుడు", "Tatpuruṣa"),
    ("కామిని", "Tatpuruṣa"),
    ("ప్రియుడు", "Tatpuruṣa"),
    ("ప్రియ", "Tatpuruṣa"),
    ("సఖుడు", "Tatpuruṣa"),
    ("సఖి", "Tatpuruṣa"),
    ("బంధువు", "Tatpuruṣa"),
    ("బాంధవుడు", "Tatpuruṣa"),
    ("వంశ", "Tatpuruṣa"),
    ("కులము", "Tatpuruṣa"),
    ("కుల", "Tatpuruṣa"),
    ("తిలకుడు", "Rūpaka / Tatpuruṣa"),
    ("తిలక", "Rūpaka / Tatpuruṣa"),
    ("భూషణుడు", "Tatpuruṣa"),
    ("భూషణ", "Tatpuruṣa"),
    ("ధారి", "Upapada Tatpuruṣa / Bahuvrīhi"),
    ("ధరుడు", "Upapada Tatpuruṣa"),
    ("హస్తుడు", "Bahuvrīhi"),
    ("హస్త", "Bahuvrīhi"),
    ("పాద", "Bahuvrīhi / Tatpuruṣa"),
    ("చరణ", "Bahuvrīhi / Tatpuruṣa"),
    ("బాహు", "Bahuvrīhi"),
    ("భుజ", "Bahuvrīhi"),
    ("కంధర", "Bahuvrīhi"),
    ("కంఠ", "Bahuvrīhi"),
    ("కుచ", "Bahuvrīhi"),
    ("వక్షస్సు", "Bahuvrīhi"),
    ("వక్షము", "Bahuvrīhi"),
    ("కేశ", "Bahuvrīhi"),
    ("కుంతల", "Bahuvrīhi"),
    ("వేణి", "Bahuvrīhi"),
    ("అక్షి", "Bahuvrīhi"),
    ("అక్షుడు", "Bahuvrīhi"),
    ("కర్ణ", "Bahuvrīhi"),
    ("శ్రవణ", "Bahuvrīhi"),
    ("అధర", "Bahuvrīhi"),
    ("దశన", "Bahuvrīhi"),
    ("మౌళి", "Bahuvrīhi / Tatpuruṣa"),
    ("శేఖరుడు", "Bahuvrīhi / Tatpuruṣa"),
    ("శేఖర", "Bahuvrīhi / Tatpuruṣa"),
    ("వాహనుడు", "Bahuvrīhi"),
    ("వాహన", "Bahuvrīhi / Tatpuruṣa"),
    ("ధ్వజుడు", "Bahuvrīhi"),
    ("ధ్వజ", "Bahuvrīhi"),
    ("కేతనుడు", "Bahuvrīhi"),
    ("కేతన", "Bahuvrīhi"),
    ("సారథి", "Tatpuruṣa"),
    ("సూతుడు", "Tatpuruṣa"),
    ("ఆత్మజుడు", "Tatpuruṣa"),
    ("ఆత్మజ", "Tatpuruṣa"),
    ("తనూజ", "Tatpuruṣa"),
    ("తనూజుడు", "Tatpuruṣa"),
    ("కుమారుడు", "Tatpuruṣa"),
    ("కుమారి", "Tatpuruṣa"),
    ("కన్యక", "Tatpuruṣa"),
    ("నందన", "Tatpuruṣa"),
    ("నందిని", "Tatpuruṣa"),
    ("సంభవుడు", "Upapada Tatpuruṣa"),
    ("సంభవ", "Upapada Tatpuruṣa"),
    ("భవుడు", "Upapada Tatpuruṣa"),
    ("జాతుడు", "Upapada Tatpuruṣa"),
    ("జాత", "Upapada Tatpuruṣa"),
    ("జుడు", "Upapada Tatpuruṣa"),
    ("కారుడు", "Upapada Tatpuruṣa"),
    ("కర్త", "Upapada Tatpuruṣa"),
    ("దాత", "Upapada Tatpuruṣa"),
    ("ప్రదుడు", "Upapada Tatpuruṣa"),
    ("ప్రద", "Upapada Tatpuruṣa"),
    ("హరుడు", "Upapada Tatpuruṣa"),
    ("హర", "Upapada Tatpuruṣa"),
    ("నాశనుడు", "Upapada Tatpuruṣa"),
    ("నాశన", "Upapada Tatpuruṣa"),
    ("సూదనుడు", "Upapada Tatpuruṣa"),
    ("సూదన", "Upapada Tatpuruṣa"),
    ("హంత", "Upapada Tatpuruṣa"),
    ("ఘ్న", "Upapada Tatpuruṣa"),
    ("జిత్తు", "Upapada Tatpuruṣa"),
    ("జిత్", "Upapada Tatpuruṣa"),
    ("విజేత", "Upapada Tatpuruṣa"),
    ("జయుడు", "Tatpuruṣa"),
    ("విక్రముడు", "Tatpuruṣa"),
    ("పరాక్రముడు", "Tatpuruṣa"),
    ("వీరుడు", "Tatpuruṣa"),
    ("వీర", "Tatpuruṣa"),
    ("సింహము", "Rūpaka / Upamita"),
    ("సింహ", "Rūpaka / Upamita"),
    ("శార్దూలము", "Rūpaka / Upamita"),
    ("కుంజరము", "Rūpaka / Upamita"),
    ("గజము", "Rūpaka / Upamita"),
    ("మత్తేభము", "Rūpaka / Upamita"),
    ("భ్రమరము", "Rūpaka / Upamita"),
    ("హంసము", "Rūpaka / Upamita"),
    ("చంద్రుడు", "Rūpaka / Upamita"),
    ("చంద్ర", "Rūpaka / Upamita"),
    ("ఇందుబింబము", "Rūpaka / Upamita"),
    ("బింబము", "Rūpaka / Upamita"),
    ("లత", "Rūpaka / Upamita"),
    ("వల్లరి", "Rūpaka / Upamita"),
    ("మంజరి", "Rūpaka / Upamita"),
    ("కుసుమము", "Rūpaka / Upamita"),
    ("పుష్పము", "Rūpaka / Upamita"),
    ("ఖండము", "Tatpuruṣa"),
    ("ఖండన", "Tatpuruṣa"),
    ("సమూహము", "Tatpuruṣa"),
    ("సంఘాతము", "Tatpuruṣa"),
    ("వ్రాతము", "Tatpuruṣa"),
    ("నికరము", "Tatpuruṣa"),
    ("నివహము", "Tatpuruṣa"),
    ("కదంబము", "Tatpuruṣa"),
    ("జాలము", "Tatpuruṣa"),
    ("రాశి", "Tatpuruṣa"),
    ("సముదాయము", "Tatpuruṣa"),
    ("పుంజము", "Tatpuruṣa"),
]

# ---------------------------------------------------------------------------
# 7. Etymology: Tatsama, Tadbhava, Dēśya, Anyadēśya, Archaic Forms
# ---------------------------------------------------------------------------

# Format: tadbhava / variant form -> source form (tatsama, with IAST)
# Only widely accepted derivations are kept here; contested / pure-tatsama /
# native-Dravidian entries are separated into ETYMOLOGY_FLAGGED below so
# automated etymology classification stays accurate.
TADBHAVA_DICT: Dict[str, str] = {
    "కప్పురము": "కర్పూరము (karpūra)",
    "కప్పురంబు": "కర్పూరము (karpūra)",
    "కప్పుర": "కర్పూరము (karpūra)",
    "అగ్గి": "అగ్ని (agni)",
    "నిద్దుర": "నిద్రా (nidrā)",
    "నిదుర": "నిద్రా (nidrā)",
    "మొగము": "ముఖము (mukha)",
    "మొగం": "ముఖము (mukha)",
    "కజ్జము": "కార్యము (kārya)",
    "జన్నము": "యజ్ఞము (yajña)",
    "రతనము": "రత్నము (ratna)",
    "పున్నెము": "పుణ్యము (puṇya)",
    "పున్నమి": "పూర్ణిమా (pūrṇimā)",
    "దిక్కు": "దిశ (diśā)",
    "రాజు": "రాజన్ (rājan)",
    "రేడు": "రాజన్ (rājan)",
    "రాణి": "రాజ్ఞీ (rājñī)",
    "సందడి": "సమ్మర్ద (sammarda)",
    "సంద్రము": "సముద్ర (samudra)",
    "అముదము": "అమృత (amṛta)",
    "సెజ్జ": "శయ్యా (śayyā)",
    "వెన్నెల": "జ్యోత్స్నా (jyotsnā)",
    "ఆకసము": "ఆకాశ (ākāśa)",
    "కైత": "కవితా (kavitā)",
    "తపసి": "తపస్వీ (tapasvin)",
    "సిరి": "శ్రీ (śrī)",
    "జోగి": "యోగి (yogin)",
    "జోగులు": "యోగులు (yogin)",
    "జోదు": "యోధ (yodha)",
    "బంటు": "భట (bhaṭa)",
    "పట్టణము": "పత్తన (pattana)",
    "పట్నము": "పత్తన (pattana)",
    "లచ్చి": "లక్ష్మీ (lakṣmī)",
    "గారవము": "గౌరవము (gaurava)",
    "మానిసి": "మనుష్య (manuṣya)",
    "మనిషి": "మనుష్య (manuṣya)",
    "మది": "మతి (mati)",
    "దెస": "దిశ (diśā)",
    # Well-attested Sanskrit/Prakrit -> Telugu developments
    "అద్దము": "ఆదర్శ (ādarśa)",
    "అద్దం": "ఆదర్శ (ādarśa)",
    "ఒజ్జ": "ఉపాధ్యాయ (upādhyāya)",
    "కంబము": "స్తంభ (stambha)",
    "చదరము": "చతురస్ర (caturasra)",
    "చవితి": "చతుర్థి (caturthī)",
    "నగరు": "నగర (nagara)",
    "నిచ్చెన": "నిశ్రేణి (niśreṇi)",
    "పడగ": "స్ఫట / ఫణ (sphaṭa / phaṇa)",
    "ముత్యము": "ముక్తా (muktā)",
    "ముత్తెము": "ముక్తా (muktā)",
    "సందు": "సంధి (sandhi)",
    "సింగము": "సింహ (siṃha)",
    "కత": "కథా (kathā)",
    "జాతర": "యాత్రా (yātrā)",
    "జాము": "యామ (yāma)",
    "జోస్యము": "జ్యౌతిష (jyautiṣa)",
    "దివ్వె": "దీప (dīpa)",
    "దీవి": "ద్వీప (dvīpa)",
    "పలక": "ఫలక (phalaka)",
    "బాస": "భాషా (bhāṣā)",
    "రాయ": "రాజ (rāja)",
    "రాయడు": "రాజ (rāja)",
    "వడ్డి": "వృద్ధి (vṛddhi)",
    "సుద్ది": "శుద్ధి (śuddhi)",
    "సెట్టి": "శ్రేష్ఠి (śreṣṭhi)",
    "సామి": "స్వామి (svāmi)",
    "ఆరము": "హార (hāra)",
    "రచ్చ": "రథ్యా (rathyā)",
    "కదలి": "కదళీ (kadalī)",
    "బావి": "వాపీ (vāpī)",
}

# Disputed / folk-etymology / pure-tatsama / native-Dravidian notes kept for
# scholarly transparency; excluded from automated TADBHAVA_DICT classification.
ETYMOLOGY_FLAGGED: Dict[str, str] = {
    "కన్ను": "Native Dravidian (PDr *kaṇ); NOT from అక్షి. Excluded from tadbhava list.",
    "తిరు": "Dravidian honorific (cf. Tamil tiru); NOT derived from శ్రీ though semantically parallel.",
    "పగలు": "Native Dravidian; connection to ప్రగల్భ is unsupported.",
    "పండు": "Native Dravidian (PDr *paḻam 'ripe fruit'); NOT derived from Sanskrit phala.",
    "పస": "Origin debated; derivation from రస is speculative.",
    "చదువు": "Dravidian root; no Sanskrit śabda source.",
    "వారణాసి": "Place-name; tatsama (vārāṇasī) — not a tadbhava.",
    "బొమ్మ": "Frequently linked to బ్రహ్మ in folk etymology; modern lexicons treat it as native Dravidian (cf. Tamil poṃmai).",
    "ఆకాశము": "Pure tatsama (ākāśa); only ఆకసము is a tadbhava.",
    "సముద్రము": "Pure tatsama (samudra); only సంద్రము is a tadbhava.",
    "అమృతం": "Pure tatsama (amṛta); only అముదము is a tadbhava.",
    "అబ్బురము": "Origin uncertain (Dravidian?); not safely linked to ఆశ్చర్య.",
    "గోడ": "Likely Dravidian / Prakrit; do not link to కుడ్య without evidence.",
    "నెల": "Dravidian (cf. Tamil nilā 'moon, month'); NOT from māsa.",
    "గొడ్డలి": "Dravidian; derivation from కుఠార is contested.",
    "కాపురము": "Origin uncertain; derivation from కర్పర is speculative.",
    "రాజు": "Tatsama-derived (rāju ← rājan) — listed for stem-tracking; not a regular sound-change case.",
    "సులభము": "Pure Sanskrit tatsama (sulabha) — NOT a Persian/Anyadēśya loanword.",
    "అమ్మ": "Core Pan-Dravidian kinship term — NOT an Anyadēśya loanword.",
    "బడి": "Native Dravidian / Telugu-Kannada shared lexical item.",
    "నాయకుడు": "Pure Sanskrit tatsama (nāyaka), though prominent in Nayaka-era polity.",
}

ANYADESYA_DICT: Dict[str, Tuple[str, str]] = {
    # word: (source_language, historical_period)
    "దర్బారు": ("Persian/Urdu", "Vijayanagara/Qutb Shahi (15th-17th c.)"),
    "కచేరీ": ("Hindi/Urdu", "Nayaka/Colonial (17th-19th c.)"),
    "ఖజానా": ("Arabic/Persian", "Qutb Shahi/Asaf Jahi (16th-18th c.)"),
    "హుకుం": ("Arabic/Urdu", "Qutb Shahi/Asaf Jahi (16th-18th c.)"),
    "దివాను": ("Persian", "Vijayanagara/Qutb Shahi (15th-17th c.)"),
    "జమీను": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "సిపాయి": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "తారీఖు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "నవాబు": ("Arabic/Persian", "Qutb Shahi/Asaf Jahi (16th-18th c.)"),
    "సుల్తాను": ("Arabic", "Vijayanagara/Bahmani (14th-16th c.)"),
    "ఫౌజు": ("Arabic/Urdu", "Qutb Shahi (16th-18th c.)"),
    "బజారు": ("Persian", "Vijayanagara/Nayaka (15th-17th c.)"),
    "సలాము": ("Arabic", "Qutb Shahi (16th-18th c.)"),
    "అసలు": ("Arabic", "Nayaka/Modern (17th-19th c.)"),
    "నకలు": ("Arabic", "Nayaka/Modern (17th-19th c.)"),
    "ఖర్చు": ("Persian", "Nayaka/Modern (17th-19th c.)"),
    "కాయితము": ("Persian", "Vijayanagara/Nayaka (15th-17th c.)"),
    "కాగితము": ("Persian", "Vijayanagara/Nayaka (15th-17th c.)"),
    "తుపాకి": ("Turkish/Persian", "Vijayanagara/Nayaka (16th-17th c.)"),
    "మేజా": ("Portuguese", "Colonial (17th-19th c.)"),
    "అలమార": ("Portuguese", "Colonial (17th-19th c.)"),
    "తాళము": ("Tamil/Prakrit", "Classical (Pre-14th c.)"),
    "అప్ప": ("Kannada/Dravidian", "Classical (Pre-14th c.)"),
    "బసవ": ("Kannada", "Classical/Kakatiya (12th-14th c.)"),
    "పల్లకి": ("Marathi/Prakrit", "Vijayanagara (15th-16th c.)"),
    "జోడు": ("Hindi/Marathi", "Nayaka (17th-18th c.)"),
    "బంగారు": ("Kannada/Dravidian", "Classical (Pre-14th c.)"),
    # Persian / Arabic / Urdu administrative & courtly vocabulary
    "ఇనాము": ("Arabic/Persian", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "ఇలాకా": ("Arabic/Urdu", "Asaf Jahi (18th-19th c.)"),
    "ఇమారతు": ("Arabic", "Qutb Shahi (16th-18th c.)"),
    "ఇజారా": ("Arabic", "Asaf Jahi/Colonial (18th-19th c.)"),
    "కైఫియతు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "కులాసా": ("Arabic/Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "ఖిల్లా": ("Arabic/Persian", "Qutb Shahi (16th-18th c.)"),
    "కవాతు": ("Arabic/Persian", "Colonial (18th-19th c.)"),
    "గులాము": ("Arabic", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "జాగీరు": ("Persian", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "జిల్లా": ("Arabic", "Colonial (18th-19th c.)"),
    "తాలూకా": ("Arabic", "Asaf Jahi/Colonial (18th-19th c.)"),
    "తహశీలు": ("Arabic", "Colonial (18th-19th c.)"),
    "దస్తూరి": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "దావా": ("Arabic", "Qutb Shahi/Colonial (16th-19th c.)"),
    "పరగణా": ("Persian", "Qutb Shahi/Colonial (16th-19th c.)"),
    "పట్టా": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "పహరా": ("Persian/Hindi", "Nayaka/Colonial (17th-19th c.)"),
    "ఫర్మానా": ("Persian", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "బాకీ": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "బేగము": ("Turkish/Persian", "Qutb Shahi (16th-18th c.)"),
    "మనసబు": ("Arabic", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "మసీదు": ("Arabic", "Qutb Shahi (16th-18th c.)"),
    "రయితు": ("Arabic", "Qutb Shahi/Colonial (16th-19th c.)"),
    "రివాజు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "వకీలు": ("Arabic", "Colonial (18th-19th c.)"),
    "వజీరు": ("Arabic", "Qutb Shahi (16th-18th c.)"),
    "శిస్తు": ("Persian", "Qutb Shahi/Colonial (16th-19th c.)"),
    "సరిహద్దు": ("Persian", "Qutb Shahi/Colonial (16th-19th c.)"),
    "సర్కారు": ("Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "సవారీ": ("Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "సలహా": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "సుబేదారు": ("Arabic/Persian", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "హాజరు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "హోదా": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "హిసాబు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "ఖైదు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "ఖబరు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "ఖరీదు": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "ఖుషి": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "గుమాస్తా": ("Persian", "Colonial (18th-19th c.)"),
    "చాకరి": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "జవాబు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "జులుము": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "జమ": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "జరీ": ("Persian", "Vijayanagara/Nayaka (15th-18th c.)"),
    "జేబు": ("Arabic", "Colonial (18th-19th c.)"),
    "తమాషా": ("Arabic/Persian", "Nayaka/Colonial (17th-19th c.)"),
    "తయారు": ("Arabic", "Nayaka/Colonial (17th-19th c.)"),
    "దగా": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "దాఖలు": ("Arabic", "Colonial (18th-19th c.)"),
    "దుకాణము": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "దస్తావేజు": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "నమూనా": ("Persian", "Colonial (18th-19th c.)"),
    "నౌకరు": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "పైసా": ("Hindi", "Colonial (18th-19th c.)"),
    "పరదా": ("Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "ఫిర్యాదు": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "బంగళా": ("Hindi/Gujarati", "Colonial (18th-19th c.)"),
    "బేరము": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "బందరు": ("Persian", "Qutb Shahi (16th-18th c.)"),
    "మైదానము": ("Arabic/Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "మిఠాయి": ("Hindi", "Nayaka/Colonial (17th-19th c.)"),
    "రుమాలు": ("Persian", "Vijayanagara/Nayaka (15th-18th c.)"),
    "రంగు": ("Persian", "Vijayanagara/Nayaka (15th-18th c.)"),
    "రోజు": ("Persian", "Nayaka/Colonial (17th-19th c.)"),
    "సరాయి": ("Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "సరంజామా": ("Persian", "Qutb Shahi/Nayaka (16th-18th c.)"),
    "ముల్కీ": ("Arabic", "Qutb Shahi/Asaf Jahi (16th-19th c.)"),
    "మజుందారు": ("Persian", "Qutb Shahi (16th-18th c.)"),
    "షరా": ("Arabic", "Qutb Shahi (16th-18th c.)"),
    # Portuguese / English (colonial)
    "సబ్బు": ("Portuguese", "Colonial (16th-18th c.)"),
    "బటాణి": ("Portuguese/Hindi", "Colonial (18th-19th c.)"),
    "బొప్పాయి": ("Portuguese (papaya, via Taíno)", "Colonial (16th-18th c.)"),
    "పాదిరి": ("Portuguese (padre)", "Colonial (16th-18th c.)"),
    "ఆయా": ("Portuguese (aia)", "Colonial (16th-19th c.)"),
    "బాల్చీ": ("Portuguese (balde)", "Colonial (17th-19th c.)"),
    "మేస్త్రి": ("Portuguese (mestre)", "Colonial (16th-19th c.)"),
    "కమీజు": ("Portuguese/Arabic (camisa)", "Colonial (16th-18th c.)"),
    "కప్తాను": ("Portuguese (capitão)", "Colonial (16th-18th c.)"),
    "కలెక్టరు": ("English", "Colonial (18th-19th c.)"),
    "కోర్టు": ("English", "Colonial (18th-19th c.)"),
    "ఇంజను": ("English", "Colonial (19th c.)"),
    "రైలు": ("English", "Colonial (19th c.)"),
    "స్టేషను": ("English", "Colonial (19th c.)"),
    "ఆఫీసు": ("English", "Colonial (19th c.)"),
    # Kannada / Tamil / Marathi regional loans
    "చావడి": ("Marathi/Prakrit", "Nayaka (17th-18th c.)"),
    "శెట్టి": ("Prakrit/Kannada form of śreṣṭhi", "Classical/Kakatiya (12th-14th c.)"),
    "గౌడ": ("Kannada (gauḍa)", "Classical/Kakatiya (12th-14th c.)"),
    "అయ్యవారు": ("Kannada/Telugu hybrid honorific", "Vijayanagara (15th-16th c.)"),
}

TATSAMA_COMMON_STEMS: Set[str] = {
    "ధర్మ", "కర్మ", "సత్య", "నిత్య", "పుణ్య", "పాప", "జ్ఞాన", "విద్య", "కళ",
    "దేవ", "సుర", "అసుర", "ముని", "ఋషి", "యోగి", "గురు", "శిష్య", "భక్త", "భక్తి",
    "రాజ", "నృప", "భూప", "మంత్రి", "సేన", "యుద్ధ", "శస్త్ర", "అస్త్ర", "బాణ", "ఖడ్గ",
    "కవి", "కావ్య", "పద్య", "గద్య", "భాష", "వాణి", "శబ్ద", "అర్థ", "రస", "భావ",
    "లోక", "విశ్వ", "జగత్", "భూమి", "గగన", "సూర్య", "చంద్ర", "తార", "వాయు", "అగ్ని",
    "జల", "నది", "పర్వత", "గిరి", "వన", "పుష్ప", "కమల", "పద్మ", "వృక్ష", "ఫల",
    "మనసు", "హృదయ", "చిత్త", "బుద్ధి", "ఆత్మ", "ప్రాణ", "దేహ", "శరీర", "ముఖ", "నయన",
    "కీర్తి", "యశస్సు", "తేజస్సు", "బల", "వీర్య", "శౌర్య", "దయ", "కరుణ", "శాంతి", "క్రోధ",
    "మోహ", "లోభ", "మద", "మాత్సర్య", "ఆనంద", "సుఖ", "దుఃఖ", "శోక", "భయ", "ప్రేమ",
    "ధన", "కనక", "రత్న", "మణి", "వస్త్ర", "భూషణ", "గృహ", "పుర", "నగర", "రాజ్య",
    "కాల", "యుగ", "దిన", "రాత్రి", "సంధ్య", "వసంత", "వర్ష", "శరత్", "హేమంత",
    "శ్రీ", "హరి", "హర", "శివ", "విష్ణు", "బ్రహ్మ", "ఇంద్ర", "రామ", "కృష్ణ", "నారాయణ",
    "మహిమ", "కథ", "చరిత్ర", "పురాణ", "వేద", "శాస్త్ర", "నీతి", "సజ్జన", "దుర్జన",
    "మిత్ర", "శత్రు", "బంధి", "పుత్ర", "మిత్రుడు", "దాత", "యాచక", "పండిత", "మూర్ఖ",
    "జన", "మానవ", "నర", "నారీ", "కాంత", "సతి", "పతి", "గుణ", "దోష", "రూప",
    "అంబుజ", "అంబుధి", "అంబరము", "అంగన", "అంగ", "అలంకార", "అమరావతి", "అధిపతి", "అధికార", "అధర",
    "అనుజ", "అగ్రజ", "అప్సరస", "అభిమాన", "అభిషేక", "అమృత", "అర్చన", "అవతార", "ఆకాశ", "ఆజ్ఞ",
    "ఆశ్రమ", "ఆశ్రయ", "ఆయుధ", "ఆసనము", "ఆలయ", "ఆభరణ", "ఇందు", "ఈశ్వర", "ఉత్సవ", "ఉద్యాన",
    "ఉపవన", "ఉపదేశ", "ఉదయ", "ఊర్మి", "ఏకాంత", "ఓషధి", "కంఠ", "కన్య", "కపోత", "కర", "కర్ణ",
    "కళత్ర", "కాంచన", "కామ", "కాముక", "కార్య", "కుమార", "కుమారి", "కుసుమ", "కుటుంబ", "కులము",
    "కేసరి", "కోకిల", "కోశ", "క్షత్రియ", "క్షేత్ర", "క్షమ", "ఖగ", "ఖేచర", "గజ", "గంగ", "గణ",
    "గాత్ర", "గాన", "గీత", "గుహ", "గృహిణి", "గోపుర", "గోవు", "ఘటన", "చక్ర", "చక్రవర్తి", "చరణ",
    "చామర", "చిత్ర", "చూడ", "ఛత్ర", "జనని", "జనక", "జయ", "జ్యోతి", "జ్వాల", "తనయ", "తనూ",
    "తపస్సు", "తరంగ", "తరుణి", "తీర్థ", "తురగ", "తృణ", "త్యాగ", "దండ", "దర్శన", "దాన", "దాస",
    "దిక్", "దీప", "దుర్గ", "దూత", "దృష్టి", "ద్వార", "ద్వీప", "ధనుస్సు", "ధాన్య", "ధ్యాన", "ధ్వజ",
    "నక్షత్ర", "నటన", "నందన", "నాట్య", "నాద", "నారద", "నిధి", "నివాస", "నిశ", "నీరజ", "నృత్య",
    "న్యాయ", "పంకజ", "పక్ష", "పక్షి", "పట్టణ", "పథ", "పద", "పల్లవ", "పవన", "పశు", "పాద", "పాత్ర",
    "పాలన", "పితృ", "పురుష", "పుష్కర", "పూజ", "పౌరుష", "ప్రజ", "ప్రభు", "ప్రభ", "ప్రసాద",
    "ప్రాసాద", "ప్రియ", "ఫణి", "బంధు", "బాల", "బాలిక", "భటుడు", "భర్త", "భాగ్య", "భార్య",
    "భారత", "భూమిజ", "భూతల", "భోగ", "భ్రమర", "మంత్ర", "మందిర", "మకుట", "మత్త", "మదన", "మయూర",
    "మరణ", "మహీ", "మాత", "మాల", "మాస", "మిథున", "ముక్తి", "ముఖ్య", "మూర్తి", "మృగ", "మేఘ",
    "మోక్ష", "యజ్ఞ", "యవన", "యశ", "యామిని", "యోధ", "రణ", "రథ", "రమణి", "రవి", "రాగ", "రాత్రి",
    "రాసి", "రుద్ర", "రూపక", "రోగ", "లక్ష్మి", "లక్షణ", "లతా", "లలన", "లావణ్య", "లోచన",
    "వంశ", "వచన", "వజ్ర", "వదన", "వధూ", "వనిత", "వరుణ", "వర్ణ", "వల్లి", "వసుధ", "వస్తు",
    "వాక్కు", "వాహన", "వాసన", "విజయ", "వితరణ", "విధి", "విపిన", "వియత్తు", "విరహ", "విలాస",
    "విహంగ", "వీణ", "వీధి", "వృద్ధ", "వేగ", "వేణు", "వైభవ", "వ్యాపార", "శంఖ", "శక్తి", "శబ్ద", "శయ్య",
    "శర", "శశి", "శాపము", "శిఖ", "శిల", "శిల్ప", "శిష్ట", "శీల", "శుక", "శుద్ధ", "శూర", "శృంగార",
    "శేష", "శ్రమ", "శ్రవణ", "శ్రేష్ఠ", "షట్", "సంగీత", "సంపద", "సంభోగ", "సంసార", "సభ", "సమర",
    "సమీర", "సముద్ర", "సరసి", "సరస్సు", "సరోజ", "సర్ప", "సఖి", "సాగర", "సాధువు", "సామ్రాజ్య", "సింహ",
    "సింహాసన", "సీమ", "సుందర", "సుత", "సుమ", "సులభ", "సువర్ణ", "సేవ", "సైనిక", "సౌధ", "సౌభాగ్య",
    "స్తుతి", "స్త్రీ", "స్థల", "స్నేహ", "స్వర", "స్వర్గ", "స్వామి", "హంస", "హయ", "హస్త", "హస్తి",
    "హారము", "హిమ", "హృది", "హేమ", "క్షితి", "క్షీర", "క్షోణి", "నాయక", "అన్నము", "జాతి",
}

DESYA_CORE_WORDS: Set[str] = {
    "ఇల్లు", "ఊరు", "నీరు", "నిప్పు", "గాలి", "నేల", "కొండ", "చెట్టు", "పూవు", "ఆకు",
    "కాయ", "పండు", "తల", "కన్ను", "చెవి", "ముక్కు", "నోరు", "చెయ్యి", "కాలు", "గుండె",
    "తల్లి", "తండ్రి", "అన్న", "తమ్ముడు", "అక్క", "చెల్లి", "కొడుకు", "కూతురు", "బిడ్డ",
    "మంచి", "చెడ్డ", "పెద్ద", "చిన్న", "కొత్త", "పాత", "తెల్ల", "నల్ల", "ఎఱ్ఱ", "ఎర్ర",
    "పచ్చ", "పసుపు", "తీపి", "చేదు", "పులుపు", "ఉప్పు", "వేడి", "చలి", "వెలుగు", "చీకటి",
    "పగలు", "రేయి", "నేడు", "నిన్న", "రేపు", "మాట", "పాట", "ఆట", "కూడు", "గుడ్డ",
    "పని", "బాట", "తోట", "ఏరు", "చెరువు", "బావి", "పొలము", "వడ్లు", "పాలు", "నెయ్యి",
    "తెలుగు", "తెనుగు", "ఆంధ్ర", "వేమన", "సుమతి", "నెల", "చుక్క", "మబ్బు", "వాన",
    "పులి", "ఆవు", "గుఱ్ఱము", "గుర్రము", "ఏనుగు", "పాము", "పిట్ట", "నెమలి", "చిలుక",
    "నెయ్యము", "చెలిమి", "కలిమి", "లేమి", "నమ్మకము", "తలపు", "వలపు", "అలపు", "గెలుపు",
    # Body
    "కాలి", "చేయి", "వేలు", "గోరు", "వెంట్రుక", "కురులు", "నుదురు", "చెంప", "పెదవి", "నాలుక", "పంటి", "పల్లు",
    "మెడ", "భుజము", "వీపు", "రొమ్ము", "పొట్ట", "కడుపు", "నడుము", "తొడ", "మోకాలు", "అరచేయి", "అరికాలు",
    "ఎముక", "నెత్తురు", "రక్తము", "చర్మము", "తోలు", "మేను", "ఒడలు", "ఒడల", "కనుబొమ", "రెప్ప", "ఱెప్ప", "కనుపాప",
    # Kinship
    "అమ్మ", "నాన్న", "అవ్వ", "తాత", "అత్త", "మామ", "బావ", "మరది", "వదిన", "తోడికోడలు", "అల్లుడు", "కోడలు",
    "మనుమడు", "మనుమరాలు", "పిన్ని", "పెద్దమ్మ", "చిన్నాన్న", "పెదనాన్న", "అత్తగారు", "మామగారు", "పెనిమిటి", "ఆలి",
    "మగడు", "భార్య", "పెండ్లాము", "పుట్టిల్లు", "అత్తిల్లు", "తోబుట్టువు", "చుట్టము", "బంధువు",
    # Nature / geography
    "అడవి", "ఎడారి", "గుట్ట", "లోయ", "ఏటి", "వాగు", "వంక", "ఒడ్డు", "తీరము", "దరి", "కాలువ", "కొలను", "చెలమ", "బురద",
    "ఇసుక", "రాయి", "ఱాయి", "మట్టి", "బూడిద", "పొగ", "నిప్పులు", "మంట", "కొరివి", "పొద్దు", "ప్రొద్దు", "తెల్లవారు",
    "ఉదయము", "సాయంత్రము", "సంజ", "రాత్రి", "అర్ధరాత్రి", "వేకువ", "తెల్లవారుజాము", "తూర్పు", "పడమర", "ఉత్తరము",
    "దక్షిణము", "ఎడమ", "కుడి", "ముందు", "వెనుక", "పైన", "కింద", "లోపల", "బయట", "దగ్గర",
    # Plants / fruit / grain
    "మామిడి", "అరటి", "పనస", "జామ", "దానిమ్మ", "నేరేడు", "చింత", "వేప", "రావి", "మర్రి", "తుమ్మ", "తాటి", "కొబ్బరి",
    "ఈత", "వెదురు", "జొన్న", "సజ్జ", "రాగి", "వరి", "గోధుమ", "కందులు", "పెసలు", "మినుములు", "శనగలు", "ఆవాలు",
    "నువ్వులు", "ఉల్లి", "వెల్లుల్లి", "మిరపకాయ", "పచ్చిమిర్చి", "చెఱకు", "చెరకు", "బెల్లము", "చక్కెర", "పెరుగు", "మజ్జిగ",
    "వెన్న", "నూనె", "పిండి", "పప్పు", "చారు", "పచ్చడి", "కూర", "పులుసు", "పిండివంట", "పొంగల్",
    # Animals / birds / insects
    "ఎద్దు", "దున్న", "బఱ్ఱె", "గేదె", "మేక", "గొఱ్ఱె", "గొర్రె", "కుక్క", "పిల్లి", "ఎలుక", "పందికొక్కు", "కోతి", "ఎలుగు",
    "నక్క", "తోడేలు", "జింక", "కుందేలు", "కాకి", "గుడ్లగూబ", "కొంగ", "హంస", "రామచిలుక", "పావురము", "గద్ద",
    "చేప", "కప్ప", "తాబేలు", "ఎండ్రకాయ", "తేలు", "పురుగు", "చీమ", "ఈగ", "దోమ", "తేనెటీగ", "తుమ్మెద", "సీతాకోక",
    # Household / tools / clothing
    "ఇంటి", "వాకిలి", "తలుపు", "గోడ", "కప్పు", "అరుగు", "పందిరి", "చావిడి", "కొట్టము", "పాక", "గుడిసె", "మంచము",
    "చాప", "దుప్పటి", "కంబళి", "చీర", "ధోవతి", "పంచె", "రవిక", "ఉత్తరీయము", "పాగా", "చెప్పులు", "గొడుగు",
    "కత్తి", "గొడ్డలి", "కొడవలి", "నాగలి", "గుత్త", "తాడు", "తీగ", "వల", "బుట్ట", "కుండ", "ముంత", "గంగాళము",
    "గిన్నె", "తెడ్డు", "గరిటె", "చేట", "రోలు", "రోకలి", "తిరగలి", "చీపురు", "దీపము", "దివ్వె", "కాగడా", "బడి",
    # Verbs of daily life (native)
    "తిను", "త్రాగు", "నిద్రపోవు", "నడువు", "ఎక్కు", "దిగు", "కొను", "అమ్ము", "ఇచ్చు", "తెచ్చు", "పెట్టు", "తీయు",
    "కట్టు", "విప్పు", "కోయు", "నరుకు", "దంచు", "రుబ్బు", "పిసుకు", "పోయు", "కాల్చు", "వండు", "ఉడుకు", "వేగు",
    "చూచు", "వినుము", "మాటాడు", "అడుగు", "అనుము", "రమ్ము", "పొమ్ము", "కూర్చుండుము", "లెమ్ము", "చదువు", "మొక్కు",
    # Numerals (native)
    "ఒకటి", "రెండు", "మూడు", "నాలుగు", "ఐదు", "ఆరు", "ఏడు", "ఎనిమిది", "తొమ్మిది", "పది", "నూరు", "వెయ్యి", "వేయి",
    # Adjectives / abstract
    "ఎత్తు", "పల్లము", "పొడవు", "పొట్టి", "లావు", "సన్న", "బరువు", "తేలిక", "గట్టి", "మెత్తని", "వాడి", "మొద్దు",
    "ఎండ", "నీడ", "ఉక్క", "పొడి", "తడి", "చెమ్మ", "కఱువు", "కరువు", "వరద", "ఉప్పెన", "గాలివాన", "ఉఱుము", "ఉరుము",
    "మెఱుపు", "మెరుపు", "పిడుగు", "మంచు", "తుంపర", "జల్లు", "ముసురు", "కొలువు", "వేడుక", "వరస", "అబ్బురము", "కాపురము", "తిరు",
}

ARCHAIC_LEXICON: Dict[str, str] = {
    "ఏను": "నేను (I - archaic 1st person singular)",
    "ఎఱుగు": "ఎరుగు (to know - śakaṭarēpha)",
    "కొఱకు": "కొరకు (for - śakaṭarēpha)",
    "మఱియు": "మరియు (and - śakaṭarēpha)",
    "మఱి": "మరి (moreover - śakaṭarēpha)",
    "అఱుగు": "అరుగు / వెళ్ళు (to go - classical)",
    "ఎఱ్ఱ": "ఎర్ర (red - śakaṭarēpha)",
    "తఱి": "తరి / సమయము (time/occasion)",
    "నేఱుచు": "నేర్చు (to learn)",
    "పొఱుగు": "పొరుగు (neighbor)",
    "కఱువు": "కరువు (famine)",
    "గుఱ్ఱము": "గుర్రము (horse)",
    "చేయుదున్": "చేస్తాను (archaic habitual with druta)",
    "అనియె": "అనెను (said - classical past)",
    "చెప్పె": "చెప్పెను (told - classical past)",
    "ఆయె": "అయ్యెను (became - classical past)",
    "కలిగె": "కలిగెను (occurred - classical past)",
    "పలికె": "పలికెను (spoke - classical past)",
    "చూచె": "చూసెను (saw - classical past)",
    "వచ్చె": "వచ్చెను (came - classical past)",
    "పోయె": "పోయెను (went - classical past)",
    "వెలసె": "వెలసెను (shone/appeared - classical past)",
    "తెనుగు": "తెలుగు (Telugu - classical form)",
    "నెయ్యము": "స్నేహము (friendship - classical)",
    "కలిమి": "సంపద (wealth - classical)",
    "లేమి": "దారిద్ర్యము (poverty - classical)",
    "మాడ్కి": "వలె (like/manner - archaic simile marker)",
    "కైవడి": "వలె (like/manner - archaic simile marker)",
    "కరణి": "రీతి (manner - classical)",
    "నెమ్మనము": "మంచి మనస్సు (gentle mind)",
    "చెలిమి": "స్నేహము (friendship)",
    "తలపు": "ఆలోచన (thought)",
    "వెలది": "స్త్రీ (woman - classical)",
    "మగువ": "స్త్రీ (woman - classical)",
    "కొమరుడు": "కుమారుడు (son - classical)",
    "రేడు": "రాజు (king - classical)",
    "వడి": "వేగము (speed - classical)",
    # Śakaṭarēpha (ఱ) classical spellings -> modern ర
    "ఱేడు": "రేడు / రాజు (king - classical, with śakaṭarēpha)",
    "ఎఱుక": "ఎరుక (knowledge, awareness)",
    "చెఱువు": "చెరువు (tank, pond)",
    "చెఱకు": "చెరకు (sugarcane)",
    "తఱచు": "తరచు (often)",
    "మెఱుగు": "మెరుగు (polish, lustre)",
    "మెఱుపు": "మెరుపు (lightning)",
    "మెఱయు": "మెరయు (to shine)",
    "మఱుగు": "మరుగు (concealment)",
    "మఱల": "మరల (again)",
    "వఱకు": "వరకు (until)",
    "కొఱత": "కొరత (deficiency)",
    "కొఱ్ఱ": "కొర్ర (foxtail millet)",
    "బఱ్ఱె": "బర్రె (buffalo)",
    "ఏఱు": "ఏరు (river, stream)",
    "తేఱు": "తేరు (to clear up)",
    "ఱెక్క": "రెక్క (wing)",
    "ఱొమ్ము": "రొమ్ము (chest, breast)",
    "ఱాయి": "రాయి (stone)",
    "ఱేపు": "రేపు (tomorrow)",
    "ఱెప్ప": "రెప్ప (eyelid)",
    "నెఱి": "నెరి (manner, fashion)",
    "నెఱ": "నెర (full, complete)",
    "పఱచు": "పరచు (to spread)",
    "వఱడు": "వరడు (dry, parched)",
    "కఱి": "కరి (black/charcoal)",
    "కఱకు": "కరకు (hard, harsh)",
    "తఱుగు": "తరుగు (to diminish)",
    "అఱుత": "అరుత (neck-ornament, necklace tie)",
    "గఱి": "గరి (spear tip)",
    "నాఱు": "నారు (to smell / seedling)",
    "కూఱు": "కూరు (to sit; to love)",
    "చిఱు": "చిరు (small)",
    "చిఱుత": "చిరుత (small / leopard)",
    "తెఱవ": "తెరవ / స్త్రీ (woman - classical)",
    "తెఱగు": "తెరగు (manner, way)",
    "పొఱి": "పొరి (layer)",
    "మిఱ్ఱు": "మిర్రు (a hill)",
    "ఱంకె": "రంకె (bellow)",
    # Classical past/finite endings contracted for metre (-e / -ె)
    "ఏగె": "ఏగెను (went - classical past)",
    "నుడివె": "నుడివెను (said - classical past)",
    "కాంచె": "కాంచెను (saw - classical past)",
    "వినియె": "వినియెను (heard - classical past)",
    "కనియె": "కనియెను (saw - classical past)",
    "తెచ్చె": "తెచ్చెను (brought - classical past)",
    "ఇచ్చె": "ఇచ్చెను (gave - classical past)",
    "పెట్టె": "పెట్టెను (put - classical past)",
    "కొనియె": "కొనియెను (took - classical past)",
    "ఏతెంచె": "ఏతెంచెను (came - classical past)",
    "చనుదెంచె": "చనుదెంచెను (came - classical past)",
    "కూలె": "కూలెను (collapsed - classical past)",
    "మడిసె": "మడిసెను (died - classical past)",
    "తొలగె": "తొలగెను (departed - classical past)",
    "వెలిగె": "వెలిగెను (shone - classical past)",
    "నవ్వె": "నవ్వెను (laughed - classical past)",
    "ఏడ్చె": "ఏడ్చెను (wept - classical past)",
    "నిలిచె": "నిలిచెను (stood - classical past)",
    "లేచె": "లేచెను (rose - classical past)",
    "కూర్చె": "కూర్చెను (composed/seated - classical past)",
    "పొడమె": "పొడమెను (arose - classical past)",
    "ఒప్పె": "ఒప్పెను (befitted/shone - classical past)",
    "మెఱసె": "మెఱసెను (flashed - classical past)",
    # Classical nouns / adjectives / particles
    "పుడమి": "భూమి (earth - classical)",
    "నింగి": "ఆకాశము (sky - classical dēśya)",
    "అలుక": "కోపము (sulking-anger - classical)",
    "కినుక": "కోపము (anger - classical)",
    "తమి": "కోరిక (desire - classical)",
    "వేడుక": "సంతోషము / ఉత్సాహము (delight)",
    "సొంపు": "అందము (charm)",
    "ఇంపు": "మనోజ్ఞత (pleasantness)",
    "కొమ్మ": "స్త్రీ (woman - classical poetic)",
    "ముద్దియ": "యువతి (young woman - classical)",
    "ఇంతి": "స్త్రీ (woman - classical)",
    "పడతి": "స్త్రీ (woman - classical)",
    "కలకంఠి": "స్త్రీ (woman, sweet-voiced - classical)",
    "నెచ్చెలి": "చెలికత్తె (female companion)",
    "తొయ్యలి": "స్త్రీ (woman - classical)",
    "ముదిత": "స్త్రీ (woman - classical)",
    "కడు": "మిక్కిలి (very - archaic intensifier)",
    "మిగుల": "అధికముగా (exceedingly)",
    "మెండు": "అధికము (abundance)",
    "పెక్కు": "అనేకము (many)",
    "ఒక్కింత": "కొంచెము (a little)",
    "ఇంచుక": "కొంచెము (a little)",
    "అనిశము": "ఎల్లప్పుడు (always)",
    "వెస": "వేగముగా (swiftly)",
    "కనుదోయి": "రెండు కన్నులు (pair of eyes)",
    "కూరిమి": "ప్రేమ (affection)",
    "ఒగి": "క్రమముగా / చక్కగా (in order, properly)",
    "చెంగట": "దగ్గర (near)",
    "ఆతఁడు": "అతడు (he)",
    "ఈతఁడు": "ఇతడు (this man)",
    "వాఁడు": "వాడు (he - arasunna form)",
    "మీఁద": "మీద (on, upon - arasunna form)",
    "క్రిందన్": "కింద (below - classical locative)",
    "నెలత": "స్త్రీ (woman - classical)",
    "వెలఁది": "స్త్రీ (woman - classical)",
    "పొలఁతి": "స్త్రీ (woman - classical)",
    "అతివ": "స్త్రీ (woman - classical)",
    "అంగన": "స్త్రీ (woman - tatsama, poetic)",
    "జోదు": "యోధుడు (warrior - classical)",
    "బవరము": "యుద్ధము (battle - classical dēśya)",
    "పోరు": "యుద్ధము (fight - classical)",
    "రణము": "యుద్ధము (war - tatsama, poetic)",
    "మొఱ": "ఆర్తనాదము (outcry for help)",
    "కొలువు": "సభ / సేవ (court; service)",
    "అంబుజము": "కమలము (lotus - classical tatsama)",
    "కైత": "కవిత్వము (poetry - tadbhava)",
    "పద్దె": "పద్యము (verse - colloquial classical)",
    "నుడి": "మాట (word, speech - classical)",
    "నుడువు": "పలుకు (to speak)",
    "పలుకు": "మాట / మాటాడు (word; to speak)",
    "ఏలిక": "ప్రభువు (lord, ruler)",
    "ఏలికసాని": "రాణి (queen - classical)",
    "ఒజ్జ": "ఉపాధ్యాయుడు (teacher - tadbhava)",
    "జాణ": "నేర్పరి (clever person)",
    "నేర్పరి": "నైపుణ్యము గలవాడు (skilful person)",
    "నెర": "పూర్ణము (full, complete)",
    "నెఱజాణ": "అత్యంత నేర్పరి / చతుర (very clever woman)",
    "అనుడు": "అనగా (when [he] said)",
    "అనఁగ": "అనగా (that is to say)",
    "అనిన": "అన్నచో (if said)",
    "అనియెదన్": "అంటాను (I shall say)",
    "ఇంపార": "ఇంపుగా (pleasantly - classical adverb)",
    "చెలువ": "అందము (beauty; woman)",
    "చెలువము": "అందము (beauty)",
    "సొబగు": "సౌందర్యము (beauty)",
    "సొగసు": "అందము (charm)",
    "బెడగు": "అందము (beauty - dēśya)",
    "బెడంగు": "అందము (beauty - dēśya)",
    "పొలుపు": "చక్కదనము (elegance)",
    "తళుకు": "మెఱుపు (glitter)",
    "తొడవు": "ఆభరణము (ornament)",
    "కడియము": "ఆభరణము (bracelet)",
    "పచ్చ": "మరకతము (emerald; green)",
    "ముత్తెము": "ముత్యము (pearl)",
    "కెంపు": "మాణిక్యము (ruby)",
    "వజ్రము": "వజ్రము (diamond - tatsama)",
    "నీలము": "ఇంద్రనీలము (sapphire - tatsama)",
}

# ---------------------------------------------------------------------------
# 8. Named Entities & Alias Resolution Clusters
# ---------------------------------------------------------------------------

ENTITY_ALIASES: Dict[str, Dict[str, object]] = {
    "Kṛṣṇa (కృష్ణుడు)": {
        "type": "DEITY/CHARACTER",
        "aliases": [
            "కృష్ణ", "కృష్ణుడు", "కృష్ణు", "మాధవ", "మాధవుడు", "గోవింద", "గోవిందుడు",
            "ముకుంద", "కేశవ", "అచ్యుత", "దామోదర", "వాసుదేవ", "జనార్దన", "మురారి",
            "శౌరి", "హరి", "చక్రపాణి", "యదునందన", "దేవకీసుత", "గోపాల", "శ్యామ",
            "నందనందన", "యశోదానందన", "గోపీనాథ", "గోపికావల్లభ", "రాధావల్లభ", "వేణుగోపాల",
            "మురళీధర", "మురళీమనోహర", "నవనీతచోర", "వెన్నదొంగ", "యాదవ", "యాదవేంద్ర", "కంసారి",
            "ద్వారకానాథ", "పార్థసారథి", "హృషీకేశ", "పీతాంబర", "పీతాంబరుడు", "జగన్మోహన",
            "కృష్ణమూర్తి", "కృష్ణయ్య", "కన్నయ్య", "కన్హయ్య",
        ],
    },
    "Rāma (రాముడు)": {
        "type": "DEITY/CHARACTER",
        "aliases": [
            "రామ", "రాముడు", "రాము", "రఘురామ", "రఘునాథ", "రఘువీర", "దాశరథి",
            "రాఘవ", "కోదండరామ", "జానకీపతి", "సీతాపతి", "కౌసల్యానందన", "శ్రీరామ",
            "రామచంద్ర", "రామభద్ర", "రఘుపతి", "రఘుకులతిలక", "రఘుకులేశ", "కకుత్స్థ", "అయోధ్యారామ",
            "సీతారామ", "రాజీవలోచన", "కోసలేంద్ర", "దశరథనందన", "సౌమిత్రిపూర్వజ", "తారకరామ",
            "శ్రీరామచంద్ర", "రామయ్య", "రామచంద్రమూర్తి",
        ],
    },
    "Śiva (శివుడు)": {
        "type": "DEITY",
        "aliases": [
            "శివ", "శివుడు", "శంకర", "మహేశ్వర", "ఈశ్వర", "హర", "రుద్ర", "శంభు",
            "నీలకంఠ", "చంద్రశేఖర", "గంగాధర", "ధూర్జటి", "కాళహస్తీశ్వర", "త్రిపురారి",
            "పశుపతి", "విశ్వనాథ", "మల్లికార్జున", "భవ", "ఉమాపతి", "పరమేశ్వర",
            "శూలి", "శూలపాణి", "ఫాలాక్ష", "ఫాలనేత్ర", "త్రినేత్ర", "త్రయంబక", "భూతనాథ", "భూతేశ",
            "మృత్యుంజయ", "కైలాసనాథ", "శ్మశానవాసి", "సదాశివ", "నటరాజ", "అర్ధనారీశ్వర", "వామదేవ",
            "ఈశాన", "భర్గ", "స్థాణు", "కపర్ది", "హరుడు", "శంకరుడు", "శంభుడు", "రుద్రుడు",
            "శ్రీశైలమల్లికార్జున", "భీమేశ్వర", "ద్రాక్షారామభీమేశ్వర", "రామలింగేశ్వర", "సిద్ధేశ్వర",
        ],
    },
    "Viṣṇu (విష్ణువు)": {
        "type": "DEITY",
        "aliases": [
            "విష్ణు", "విష్ణువు", "నారాయణ", "నారాయణుడు", "శ్రీమన్నారాయణ", "లక్ష్మీపతి",
            "పద్మనాభ", "జగన్నాథ", "వైకుంఠ", "పురుషోత్తమ", "నరసింహ", "నృసింహ",
            "వెంకటేశ", "శ్రీనివాస", "కమలాక్ష", "శ్రీపతి",
            "శ్రీహరి", "హృషీకేశ", "వైకుంఠవాసి", "క్షీరాబ్ధిశాయి", "శేషశాయి", "అనంతశాయి", "గరుడవాహన",
            "శ్రీధర", "చక్రధర", "శార్ఙ్గి", "శంఖచక్రధర", "కౌస్తుభధర", "మాధవ", "కేశవ", "దామోదర",
            "ఉపేంద్ర", "వామన", "త్రివిక్రమ", "బలిబంధన", "వరాహ", "కూర్మ", "మత్స్య", "పరశురామ", "కల్కి",
            "వేంకటేశ్వర", "తిరుమలేశ", "ఏడుకొండలవాడు", "బాలాజీ", "అహోబిలేశ", "సింహాద్రినాథ", "రంగనాథ", "శ్రీరంగనాథ",
        ],
    },
    "Brahmā (బ్రహ్మ)": {
        "type": "DEITY",
        "aliases": [
            "బ్రహ్మ", "విధాత", "చతుర్ముఖ", "పద్మభవ", "కమలాసన", "స్రష్ట", "బొమ్మ",
            "పితామహ", "హిరణ్యగర్భ", "స్వయంభు", "ప్రజాపతి", "అబ్జభవ", "అజ", "వాగీశ్వర", "వేధ", "ధాత",
        ],
    },
    "Sarasvatī (సరస్వతి)": {
        "type": "DEITY",
        "aliases": [
            "సరస్వతి", "వాణి", "శారద", "భారతి", "వాగ్దేవి", "వీణాపాణి",
            "బ్రాహ్మి", "గీర్దేవి", "వాగ్వాదిని", "హంసవాహిని", "శ్వేతపద్మాసన", "వాక్కుల తల్లి", "శారదాంబ", "శారదాదేవి",
        ],
    },
    "Lakṣmī (లక్ష్మి)": {
        "type": "DEITY",
        "aliases": [
            "లక్ష్మి", "లక్ష్మీ", "శ్రీదేవి", "కమల", "పద్మ", "ఇందిర", "సిరి", "రమ",
            "పద్మాలయ", "పద్మావతి", "హరిప్రియ", "విష్ణుపత్ని", "క్షీరాబ్ధికన్య", "జలధికన్య", "భార్గవి", "లచ్చి", "లక్ష్మీదేవి",
        ],
    },
    "Pārvatī (పార్వతి)": {
        "type": "DEITY",
        "aliases": [
            "పార్వతి", "ఉమ", "గౌరి", "భవాని", "అంబిక", "దుర్గ", "శక్తి", "గిరిజ", "హైమవతి",
            "అపర్ణ", "కాత్యాయని", "కాళి", "చండిక", "చాముండి", "మహిషాసురమర్దని", "శివానీ", "శర్వాణి",
            "అంబ", "అంబా", "జగదంబ", "భ్రమరాంబ", "మీనాక్షి", "కామాక్షి",
        ],
    },
    "Indra (ఇంద్రుడు)": {
        "type": "DEITY",
        "aliases": [
            "ఇంద్ర", "ఇంద్రుడు", "దేవేంద్ర", "సురేంద్ర", "శక్ర", "పురందర", "వజ్రపాణి", "మఘవ",
            "శతమఖ", "శచీపతి", "వృత్రహ", "దివస్పతి", "వాసవ", "సహస్రాక్ష", "పాకశాసన", "హరివాహన", "అమరపతి", "త్రిదశపతి",
        ],
    },
    "Arjuna (అర్జునుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "అర్జున", "అర్జునుడు", "పార్థ", "పార్థుడు", "ఫల్గున", "ధనంజయ",
            "కిరీటి", "సవ్యసాచి", "విజయ", "గాండీవి", "కౌంతేయ", "గుడాకేశ", "జిష్ణు",
            "శ్వేతవాహన", "భీభత్సు", "కృష్ణసఖ", "నరుడు", "పాండవమధ్యమ", "బృహన్నల", "ఫాల్గుని", "ఇంద్రనందన",
        ],
    },
    "Dharmarāja / Yudhiṣṭhira (ధర్మరాజు)": {
        "type": "CHARACTER",
        "aliases": [
            "ధర్మరాజు", "ధర్మజ", "ధర్మనందన", "యుధిష్ఠిర", "అజాతశత్రు", "కుంతీసుత",
            "ధర్మపుత్ర", "ధర్మసుత", "కుంతీనందన", "కౌంతేయ", "ధర్మనందనుడు", "యమసూనుడు", "యమనందన", "అజాతరిపు",
        ],
    },
    "Bhīma (భీముడు)": {
        "type": "CHARACTER",
        "aliases": [
            "భీమ", "భీముడు", "భీమసేన", "వృకోదర", "వాయుపుత్ర", "పవనసుత",
            "భీమసేనుడు", "వాయునందన", "పవమానసుత", "బకాసురసంహారి", "కీచకాంతక", "హిడింబాపతి", "వల్లవ", "గదాధర",
        ],
    },
    "Nakula & Sahadeva (నకులసహదేవులు)": {
        "type": "CHARACTER",
        "aliases": ["నకుల", "నకులుడు", "సహదేవ", "సహదేవుడు", "మాద్రేయ", "మాద్రీసుత", "అశ్వినేయ", "గ్రంథిక", "తంత్రిపాల"],
    },
    "Draupadī (ద్రౌపది)": {
        "type": "CHARACTER",
        "aliases": [
            "ద్రౌపది", "పాంచాలి", "యాజ్ఞసేని", "కృష్ణ", "సైరంధ్రి",
            "ద్రుపదసుత", "ద్రుపదనందిని", "అయోనిజ", "పాంచాలరాజపుత్రి", "నిత్యయౌవన", "పాండవపత్ని",
        ],
    },
    "Kuntī (కుంతి)": {
        "type": "CHARACTER",
        "aliases": ["కుంతి", "పృథ", "కుంతీదేవి", "పాండుపత్ని", "కౌంతేయమాత", "శూరసుత"],
    },
    "Gāndhārī & Dhṛtarāṣṭra (గాంధారీ ధృతరాష్ట్రులు)": {
        "type": "CHARACTER",
        "aliases": ["గాంధారి", "సౌబల", "ధృతరాష్ట్ర", "ధృతరాష్ట్రుడు", "అంబికేయ", "కురువృద్ధ", "అంధనృపతి"],
    },
    "Abhimanyu (అభిమన్యుడు)": {
        "type": "CHARACTER",
        "aliases": ["అభిమన్యు", "అభిమన్యుడు", "సౌభద్ర", "సుభద్రాసుత", "అర్జునతనయ", "పార్థనందన"],
    },
    "Droṇa & Aśvatthāman (ద్రోణుడు, అశ్వత్థామ)": {
        "type": "CHARACTER",
        "aliases": ["ద్రోణ", "ద్రోణుడు", "భారద్వాజ", "కుంభసంభవ", "ద్రోణాచార్య", "అశ్వత్థామ", "ద్రౌణి", "ద్రోణసుత", "గురుపుత్ర"],
    },
    "Śakuni (శకుని)": {
        "type": "CHARACTER",
        "aliases": ["శకుని", "సౌబల", "గాంధారరాజు", "సుబలపుత్ర", "కైతవ", "ద్యూతవేత్త"],
    },
    "Vidura & Sañjaya (విదురుడు, సంజయుడు)": {
        "type": "CHARACTER",
        "aliases": ["విదుర", "విదురుడు", "క్షత్త", "క్షత్తృ", "సంజయ", "సంజయుడు", "గావల్గణి", "సూతనందన"],
    },
    "Sītā (సీత)": {
        "type": "CHARACTER",
        "aliases": [
            "సీత", "జానకి", "మైథిలి", "వైదేహి", "భూమిజ",
            "సీతాదేవి", "జనకతనయ", "జనకనందిని", "రాఘవప్రియ", "రామపత్ని", "రామప్రియ", "అయోనిజ", "భూసుత", "విదేహరాజపుత్రి",
        ],
    },
    "Lakṣmaṇa (లక్ష్మణుడు)": {
        "type": "CHARACTER",
        "aliases": ["లక్ష్మణ", "లక్ష్మణుడు", "సౌమిత్రి", "సుమిత్రానందన", "రామానుజ", "శేషావతార", "లక్ష్మణస్వామి", "ఊర్మిళాపతి"],
    },
    "Bharata & Śatrughna (భరతుడు, శత్రుఘ్నుడు)": {
        "type": "CHARACTER",
        "aliases": ["భరత", "భరతుడు", "కైకేయీసుత", "శత్రుఘ్న", "శత్రుఘ్నుడు", "సౌమిత్రి", "కైకేయి", "కైక", "కైకేయీనందన"],
    },
    "Daśaratha & Kausalyā (దశరథుడు, కౌసల్య)": {
        "type": "CHARACTER",
        "aliases": ["దశరథ", "దశరథుడు", "అజనందన", "కౌసల్య", "సుమిత్ర", "కైక", "అయోధ్యాధిపతి", "రఘువంశజ"],
    },
    "Hanumān (హనుమంతుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "హనుమ", "హనుమంతుడు", "ఆంజనేయ", "మారుతి", "పవనజ", "వాయునందన", "కపీంద్ర",
            "అంజనీసుత", "అంజనాసుత", "కేసరినందన", "పవనసుత", "వాయుతనయ", "రామదూత", "మహాబలి", "బజరంగబలి", "సుందరుడు", "హనుమాన్", "హనుమయ్య",
        ],
    },
    "Sugrīva, Vālin & Vānaras (వానరులు)": {
        "type": "CHARACTER",
        "aliases": ["సుగ్రీవ", "సుగ్రీవుడు", "వాలి", "వాలీ", "తార", "అంగద", "అంగదుడు", "జాంబవంత", "జాంబవంతుడు", "నల", "నీల", "కపిరాజు", "వానరేంద్ర", "ఋక్షరాజు"],
    },
    "Rāvaṇa (రావణుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "రావణ", "రావణుడు", "దశకంఠ", "దశముఖ", "లంకాధిపతి", "లంకేశ",
            "దశగ్రీవ", "పౌలస్త్య", "రాక్షసరాజు", "రాక్షసేంద్ర", "లంకేశ్వర", "వైశ్రవణానుజ", "పులస్త్యనందన",
            "కుంభకర్ణ", "ఇంద్రజిత్", "మేఘనాద", "విభీషణ", "శూర్పణఖ", "మండోదరి",
        ],
    },
    "Viśvāmitra, Vasiṣṭha & Sages (మహర్షులు)": {
        "type": "AUTHOR/SAGE",
        "aliases": [
            "విశ్వామిత్ర", "కౌశిక", "వసిష్ఠ", "అగస్త్య", "కుంభజ", "భరద్వాజ", "అత్రి", "గౌతమ", "జమదగ్ని",
            "పరాశర", "మార్కండేయ", "వ్యాఘ్రపాద", "దధీచి", "దూర్వాస", "వాల్మీకి", "నారద", "శుక", "సనక", "సనందన", "సనత్కుమార",
        ],
    },
    "Duryōdhana (దుర్యోధనుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "దుర్యోధన", "సుయోధన", "కురుపతి", "కౌరవ", "ధార్తరాష్ట్ర",
            "కౌరవేంద్ర", "కురురాజు", "కురునాథ", "గాంధారేయ", "సుయోధనుడు", "దుశ్శాసన", "కర్ణసఖ", "ధృతరాష్ట్రతనయ",
        ],
    },
    "Karṇa (కర్ణుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "కర్ణ", "కర్ణుడు", "రాధేయ", "సూతపుత్ర", "అంగరాజు", "వసుషేణ",
            "కౌంతేయాగ్రజ", "సూర్యనందన", "దానశూర", "రవిసుత", "అంగాధిపతి", "కవచకుండలధర", "రాధానందన",
        ],
    },
    "Bhīṣma (భీష్ముడు)": {
        "type": "CHARACTER",
        "aliases": [
            "భీష్మ", "భీష్ముడు", "గాంగేయ", "శాంతనవ", "పితామహ",
            "దేవవ్రత", "గంగాసుత", "గంగానందన", "ఇచ్ఛామృత్యు", "కురువృద్ధ", "భీష్మాచార్య",
        ],
    },
    "Vyāsa (వ్యాసుడు)": {
        "type": "CHARACTER",
        "aliases": [
            "వ్యాస", "వ్యాసుడు", "వేదవ్యాస", "బాదరాయణ", "కృష్ణద్వైపాయన",
            "పారాశర్య", "సత్యవతీసుత", "ద్వైపాయన", "వేదవిభాగకర్త", "పరాశరనందన",
        ],
    },
    "Gaṇapati (గణపతి)": {
        "type": "DEITY",
        "aliases": [
            "గణపతి", "వినాయక", "విఘ్నేశ్వర", "గజానన", "లంబోదర", "హేరంబ", "ఏకదంత", "విఘ్నరాజ",
            "గణేశ", "గణనాథ", "శూర్పకర్ణ", "భాలచంద్ర", "సిద్ధివినాయక", "మూషికవాహన", "పార్వతీనందన",
            "గౌరీపుత్ర", "విఘ్నహర", "వక్రతుండ", "గజముఖుడు", "బొజ్జగణపయ్య",
        ],
    },
    "Skanda (స్కందుడు)": {
        "type": "DEITY",
        "aliases": [
            "స్కంద", "కుమారస్వామి", "కుమార", "షణ్ముఖ", "కార్తికేయ", "సుబ్రహ్మణ్య", "గుహ", "శరవణభవ",
            "మయూరవాహన", "వేలాయుధ", "తారకారి", "మురుగ", "శక్తిధర", "కృత్తికాసుత", "ఆరుముగ",
            "సుబ్బారాయుడు", "శివసుత", "గౌరీనందన",
        ],
    },
    "Lōkapālas (లోకపాలకులు)": {
        "type": "DEITY",
        "aliases": [
            "వాయు", "పవన", "మారుత", "సమీరణ", "అగ్ని", "అనల", "పావక", "వహ్ని", "హుతాశన", "జాతవేద",
            "వరుణ", "పాశి", "జలేశ", "యమ", "ధర్మరాజ", "కాల", "కృతాంత", "దండధర", "కుబేర", "ధనద",
            "వైశ్రవణ", "యక్షరాజ", "నిరృతి", "ఈశాన", "లోకపాలుడు", "దిక్పాలకుడు", "అష్టదిక్పాలకులు",
        ],
    },
    "Sūrya & Candra (సూర్యచంద్రులు)": {
        "type": "DEITY",
        "aliases": [
            "సూర్య", "రవి", "భాస్కర", "దినకర", "భానుడు", "ఆదిత్య", "మార్తాండ", "సవిత", "పూష", "అర్క",
            "ప్రభాకర", "తరణి", "చంద్ర", "శశి", "ఇందు", "సోమ", "రజనీకర", "నిశాకర", "సుధాకర", "హిమకర",
            "కళానిధి", "శశాంక", "చంద్రమ", "జాబిల్లి", "చందమామ",
        ],
    },
    "Nṛsiṃha & Prahlāda (నరసింహ ప్రహ్లాదులు)": {
        "type": "CHARACTER",
        "aliases": ["ప్రహ్లాద", "ప్రహ్లాదుడు", "హిరణ్యకశిపుడు", "హిరణ్యాక్ష", "నరహరి", "నరసింహుడు", "నృసింహుడు", "అహోబిల", "లక్ష్మీనరసింహ", "స్తంభోద్భవ", "ఉగ్రనృసింహ"],
    },
    "Bali, Vāmana & Gajendra, Ambarīṣa (భాగవత పాత్రలు)": {
        "type": "CHARACTER",
        "aliases": ["బలి", "వామన", "త్రివిక్రమ", "శుక్రాచార్య", "గజేంద్ర", "మకరి", "అంబరీష", "ధ్రువ", "ధ్రువుడు", "పరీక్షిత్తు", "పరీక్షిన్మహారాజు", "శుకమహర్షి", "కుచేల", "సుదాముడు", "అక్రూర", "ఉద్ధవ"],
    },
    "Yaśodā, Nanda, Rādhā & Gopīs (వ్రజవాసులు)": {
        "type": "CHARACTER",
        "aliases": ["యశోద", "నంద", "నందుడు", "రాధ", "రాధిక", "రాధా", "గోపిక", "గోపికలు", "గోపబాలుడు", "గోపకుమారులు", "గోపీజన", "వ్రజవాసులు", "చంద్రావళి", "లలిత", "విశాఖ", "పూతన", "కంస", "కంసుడు", "చాణూరుడు", "శిశుపాల", "జరాసంధ"],
    },
    "Rukmiṇī & Satyabhāmā (రుక్మిణి, సత్యభామ)": {
        "type": "CHARACTER",
        "aliases": ["రుక్మిణి", "రుక్మిణీదేవి", "వైదర్భి", "భీష్మకనందిని", "సత్యభామ", "సత్రాజితి", "జాంబవతి", "కాళింది", "మిత్రవింద", "నాగ్నజితి", "భద్ర", "లక్షణ", "అష్టభార్యలు", "పట్టమహిషి"],
    },
    "Śakuntala, Duṣyanta & Bharata (శకుంతలా దుష్యంతులు)": {
        "type": "CHARACTER",
        "aliases": ["శకుంతల", "శకుంతలా", "దుష్యంత", "దుష్యంతుడు", "కణ్వ", "కణ్వమహర్షి", "మేనక", "విశ్వామిత్ర", "సర్వదమన", "భరత", "భారతవంశ", "పౌరవ"],
    },
    "Nala, Damayantī, Hariścandra, Sāvitrī (పౌరాణిక గాథలు)": {
        "type": "CHARACTER",
        "aliases": ["నళ", "నలుడు", "దమయంతి", "వైదర్భి", "హరిశ్చంద్ర", "చంద్రమతి", "లోహితాశ్వ", "విశ్వామిత్ర", "సావిత్రి", "సత్యవంతుడు", "అశ్వపతి", "ద్యుమత్సేన", "మార్కండేయ", "శిబి", "దధీచి", "రంతిదేవ", "మాంధాత", "హరిశ్చంద్రుడు"],
    },
    "Nannaya / Poets (కవులు)": {
        "type": "AUTHOR/SAGE",
        "aliases": ["నన్నయ", "తిక్కన", "ఎఱ్ఱన", "ఎర్రన", "పోతన", "వేమన", "ధూర్జటి", "పెద్దన", "వాల్మీకి", "నారద", "శుక"],
    },
    "Telugu Poets (Kavitrayam to Prabandha era)": {
        "type": "AUTHOR",
        "aliases": [
            "నన్నయభట్టు", "నన్నయ్య", "ఆదికవి", "వాగనుశాసన", "తిక్కనసోమయాజి", "తిక్కన్న", "కవిబ్రహ్మ", "ఉభయకవిమిత్ర",
            "ఎఱ్ఱప్రగడ", "ఎఱ్ఱాప్రెగడ", "శంభుదాస", "ప్రబంధపరమేశ్వర", "బమ్మెర పోతన", "పోతనామాత్య", "సహజపాండిత్య", "భాగవతకర్త",
            "శ్రీనాథ", "శ్రీనాథుడు", "కవిసార్వభౌమ", "శ్రీనాథకవి", "నంది తిమ్మన", "ముక్కు తిమ్మన", "ముక్కుతిమ్మన", "పారిజాతాపహరణకర్త",
            "అల్లసాని పెద్దన", "ఆంధ్రకవితాపితామహ", "మనుచరిత్రకర్త", "రామరాజభూషణ", "భట్టుమూర్తి", "రామభద్రకవి", "పింగళి సూరన", "సూరన", "ధూర్జటి", "ధూర్జటికవి",
            "తెనాలి రామకృష్ణ", "తెనాలి రామలింగ", "రామకృష్ణకవి", "వికటకవి", "మొల్ల", "మొల్లమాంబ", "ముద్దుపళని", "కృష్ణదేవరాయ", "కృష్ణరాయ", "ఆంధ్రభోజ", "సాహితీసమరాంగణసార్వభౌమ",
            "అన్నమయ్య", "తాళ్లపాక అన్నమాచార్య", "క్షేత్రయ్య", "రామదాసు", "కంచర్ల గోపన్న", "త్యాగరాజ", "శ్యామశాస్త్రి", "ముత్తుస్వామి దీక్షితులు",
            "పాల్కురికి సోమన", "పాల్కురికి సోమనాథ", "నన్నెచోడ", "మల్లికార్జునభట్టు", "మంచన", "గోన బుద్ధారెడ్డి", "రంగనాథ", "భాస్కర", "మారన", "కేతన", "కేతనామాత్య", "ఎర్రాప్రగడ", "అథర్వణ", "బద్దెన", "సుమతీ శతకకర్త", "వేమ", "వేమన", "యోగి వేమన",
        ],
    },
    "Patrons & Dynasties (రాజవంశాలు)": {
        "type": "PLACE/DYNASTY",
        "aliases": [
            "కాకతీయ", "గణపతిదేవ", "రుద్రమదేవి", "ప్రతాపరుద్ర", "చాళుక్య", "రాజరాజనరేంద్ర", "కుళోత్తుంగ", "విజయనగర", "హరిహర", "బుక్క", "దేవరాయ", "సాళువ నరసింహ", "తుళువ", "వీరనరసింహ", "అచ్యుతరాయ", "సదాశివరాయ", "అరవీటి", "రామరాయ", "అళియ రామరాయ",
            "రెడ్డిరాజులు", "ప్రోలయ వేమారెడ్డి", "అనవేమారెడ్డి", "కుమారగిరిరెడ్డి", "అల్లాడ రెడ్డి", "వెలమ", "రేచర్ల", "సింగభూపాల", "గజపతి", "కపిలేశ్వర", "ప్రతాపరుద్ర గజపతి", "కుతుబ్షాహి", "నాయక", "రఘునాథ నాయక", "విజయరాఘవ నాయక", "చెవ్వప్ప నాయక", "తంజావూరు", "మధుర నాయక", "కళింగ", "తూర్పు చాళుక్య", "పల్లవ", "శాతవాహన", "ఇక్ష్వాకు", "విష్ణుకుండి", "ఆనందగోత్ర",
        ],
    },
    "Hastināpura (హస్తినాపురము)": {
        "type": "PLACE",
        "aliases": ["హస్తిన", "హస్తినాపుర", "గజపుర", "కురుక్షేత్ర", "కురుజాంగల", "కురుదేశ", "నాగసాహ్వయ"],
    },
    "Ayōdhyā (అయోధ్య)": {
        "type": "PLACE",
        "aliases": [
            "అయోధ్య", "సాకేత", "కోసల", "మిథిల", "లంక", "కిష్కింధ",
            "సరయూ", "సరయు", "చిత్రకూట", "దండకారణ్య", "పంచవటి", "జనస్థాన", "ఋష్యమూక", "అశోకవన", "రామసేతు", "సేతు", "మహేంద్రగిరి", "మైనాక", "గంధమాదన",
        ],
    },
    "Dvārakā (ద్వారక)": {
        "type": "PLACE",
        "aliases": [
            "ద్వారక", "మధుర", "బృందావన", "గోకుల", "ఇంద్రప్రస్థ",
            "వ్రజ", "గోవర్ధన", "యమునాతీర", "మథుర", "కుశస్థలి", "ద్వారావతి", "ప్రభాస", "ఉజ్జయిని", "అవంతి", "హస్తినా", "విరాటనగర", "కాంపిల్య", "మాహిష్మతి", "ఏకచక్రపుర", "వారణావత", "ద్వైతవన", "కామ్యక",
        ],
    },
    "Andhra Kṣētras & Towns (ఆంధ్ర క్షేత్రాలు)": {
        "type": "PLACE",
        "aliases": [
            "శ్రీకాకుళ", "శ్రీకాకుళాంధ్ర", "అమరావతి", "ధాన్యకటకము", "వరంగల్లు", "ఓరుగల్లు", "ఏకశిలానగర", "రాజమహేంద్రవరము", "రాజమండ్రి", "వేంగి", "కొండవీడు", "కొండపల్లి", "విజయనగరము", "హంపి", "పంపాక్షేత్ర", "అనంతపురము", "పెనుగొండ", "చంద్రగిరి", "తిరుపతి", "తిరుమల", "అహోబిలము", "శ్రీశైలము", "శ్రీకాళహస్తి", "కాళహస్తి", "ద్రాక్షారామము", "సామర్లకోట", "భీమవరము", "అమరారామము", "కుమారారామము", "క్షీరారామము", "పంచారామములు", "సింహాచలము", "శ్రీకూర్మము", "మంగళగిరి", "అన్నవరము", "భద్రాచలము", "యాదగిరి", "వేములవాడ", "కాళేశ్వరము", "హనుమకొండ", "పాలకుర్తి", "ఒంటిమిట్ట", "ఏకశిలానగరము",
        ],
    },
    "Sacred Rivers & Mountains": {
        "type": "PLACE",
        "aliases": [
            "గంగ", "భాగీరథి", "గోదావరి", "యమున", "కృష్ణవేణి", "కావేరి", "మేరు", "కైలాస", "హిమాలయ", "శ్రీశైల", "కాళహస్తి", "వేంకటాద్రి",
            "జాహ్నవి", "మందాకిని", "అలకనంద", "నర్మద", "తుంగభద్ర", "పినాకిని", "పెన్న", "వంశధార", "నాగావళి", "శబరి", "ప్రాణహిత", "మంజీర", "సరస్వతి", "తామ్రపర్ణి", "క్షిప్ర", "శోణ", "సింధు", "గండకి",
            "వింధ్య", "మందర", "మలయ", "మహేంద్ర", "సహ్య", "హేమకూట", "నిషధ", "నీల", "శ్వేత", "గంధమాదన", "మాల్యవంత", "చిత్రకూట", "అరుణాచల", "శేషాచల", "అంజనాద్రి", "నారాయణాద్రి", "సింహాద్రి", "అహోబిల", "మహేంద్రాద్రి",
        ],
    },
    "Cosmic geography (భువనకోశము)": {
        "type": "PLACE",
        "aliases": [
            "స్వర్గ", "అమరావతి", "అలకాపురి", "వైకుంఠ", "కైలాస", "బ్రహ్మలోక", "సత్యలోక", "తపోలోక", "జనోలోక", "మహర్లోక", "స్వర్లోక", "భువర్లోక", "భూలోక",
            "పాతాళ", "రసాతల", "తలాతల", "మహాతల", "సుతల", "వితల", "అతల", "నరక", "రౌరవ", "యమలోక", "పితృలోక",
            "క్షీరసాగర", "లవణసముద్ర", "జంబూద్వీప", "ప్లక్షద్వీప", "శాల్మలి", "కుశద్వీప", "క్రౌంచద్వీప", "శాకద్వీప", "పుష్కరద్వీప",
            "భరతఖండ", "భరతవర్ష", "ఆర్యావర్త", "దక్షిణాపథ", "మహావిష్ణులోక",
        ],
    },
}

# Aliases that map to more than one entity or common noun (disambiguate with context windows)
AMBIGUOUS_ALIASES: Dict[str, List[str]] = {
    "కృష్ణ": ["Kṛṣṇa (కృష్ణుడు)", "Draupadī (ద్రౌపది)", "Kṛṣṇā river (కృష్ణవేణి)", "adjective 'black/dark'"],
    "హరి": ["Kṛṣṇa (కృష్ణుడు)", "Viṣṇu (విష్ణువు)", "Indra / horse / lion / monkey (common word)"],
    "హర": ["Śiva (శివుడు)", "Upapada suffix 'remover' (e.g. భయహర)"],
    "రామ": ["Rāma (రాముడు)", "Paraśurāma", "Balarāma", "'woman' (tatsama రామ)"],
    "కమల": ["Lakṣmī (లక్ష్మి)", "lotus (common word)", "personal name"],
    "పద్మ": ["Lakṣmī (లక్ష్మి)", "lotus (common word)", "Padma Purāṇa"],
    "విజయ": ["Arjuna (అర్జునుడు)", "victory (common word)", "Vijayanagara", "Vijayā (Durgā/Pārvatī)"],
    "కౌంతేయ": ["Arjuna (అర్జునుడు)", "Dharmarāja / Yudhiṣṭhira (ధర్మరాజు)", "Bhīma (భీముడు)", "Karṇa (కర్ణుడు)"],
    "సౌమిత్రి": ["Lakṣmaṇa (లక్ష్మణుడు)", "Śatrughna"],
    "పితామహ": ["Brahmā (బ్రహ్మ)", "Bhīṣma (భీష్ముడు)"],
    "మాధవ": ["Kṛṣṇa (కృష్ణుడు)", "Viṣṇu (విష్ణువు)", "vasanta (spring)"],
    "కేశవ": ["Kṛṣṇa (కృష్ణుడు)", "Viṣṇu (విష్ణువు)"],
    "దామోదర": ["Kṛṣṇa (కృష్ణుడు)", "Viṣṇu (విష్ణువు)"],
    "హృషీకేశ": ["Kṛṣṇa (కృష్ణుడు)", "Viṣṇu (విష్ణువు)"],
    "శక్తి": ["Pārvatī (పార్వతి)", "power (common word)", "spear (Skanda's weapon)"],
    "భవ": ["Śiva (శివుడు)", "existence/birth (common word)"],
    "ఉమ": ["Pārvatī (పార్వతి)", "flax (common word)"],
    "వాణి": ["Sarasvatī (సరస్వతి)", "speech (common word)"],
    "తార": ["star (common word)", "Tārā (Bṛhaspati's wife)", "Tārā (Vālin's wife)"],
    "కాల": ["Yama", "time (common word)", "black"],
    "యమ": ["Yama", "restraint (yoga: yama-niyama)"],
    "నీల": ["blue/dark (common word)", "Nīla (Vānara)", "Nīla mountain"],
    "శ్రీ": ["Lakṣmī (లక్ష్మి)", "honorific prefix 'Śrī'", "auspiciousness (common word)"],
    "మధుర": ["Mathurā (ద్వారక group)", "sweet (common word)"],
    "లంక": ["Laṅkā (Ayōdhyā group)", "island (common word)"],
    "సరస్వతి": ["Sarasvatī (deity)", "river Sarasvatī"],
    "గంగ": ["Gaṅgā river", "Gaṅgā (goddess)", "Bhīṣma's mother"],
    "భారతి": ["Sarasvatī (సరస్వతి)", "'Bhāratī' - of Bharata / India", "personal name"],
    "శారద": ["Sarasvatī (సరస్వతి)", "autumn (śarad, common word)"],
    "కుమార": ["Skanda (స్కందుడు)", "boy/prince (common word)", "Kumāra Sambhava"],
    "గుహ": ["Skanda (స్కందుడు)", "Guha (Niṣāda chief, Rāmāyaṇa)", "cave (common word)"],
    "నారద": ["Nārada (sage)", "Nārada Purāṇa"],
    "బలి": ["Bali (demon king)", "offering (common word)", "Vālin (variant)"],
    "అంబిక": ["Pārvatī (పార్వతి)", "Ambikā (Dhṛtarāṣṭra's mother)"],
    "ద్రోణ": ["Droṇa (ఆచార్య)", "measure (droṇa)"],
    "వ్యాస": ["Vyāsa (వ్యాసుడు)", "Vyāsa (compiler / diameter)"],
}

# ---------------------------------------------------------------------------
# 9. Semantic Fields, Navarasa, Numerals, Calendar & Kinship Lexicons
# ---------------------------------------------------------------------------

SEMANTIC_FIELDS: Dict[str, List[str]] = {
    "Flora (వృక్ష-పుష్ప)": [
        "కమల", "పద్మ", "పుష్ప", "పూవు", "పూల", "చెట్టు", "వృక్ష", "వన", "తోట", "ఆకు",
        "లత", "తీగ", "మల్లి", "జాజి", "చంపక", "ఉత్పల", "కలువ", "తామర", "ఫల", "పండు",
        "కాయ", "తుళసి", "తులసి", "గంధ", "చందన", "అశోక", "మామిడి", "మారేడు",
        "పొన్న", "పున్నాగ", "నాగకేసర", "మందార", "కుంద", "పారిజాత", "కల్పవృక్ష", "కల్పతరు", "సురపొన్న", "గోరంట", "సంపెంగ", "సంపంగి",
        "మొల్ల", "మాలతి", "కేతకి", "మొగలి", "బంతి", "గన్నేరు", "కనకాంబరము", "చామంతి", "గులాబి", "తిలక", "బిల్వ", "రావి", "మర్రి", "వేప",
        "తాటి", "కొబ్బరి", "ఖర్జూర", "అరటి", "కదళి", "పనస", "నారికేళ", "ద్రాక్ష", "దానిమ్మ", "జంబు", "నేరేడు", "వెదురు", "వెదుళ్ళు", "తుమ్మ",
        "మొగ్గ", "మకరంద", "మధువు", "పుప్పొడి", "రేకు", "దళము", "కొమ్మ", "శాఖ", "చిగురు", "చివురు", "పల్లవ", "కిసలయ", "కుసుమ", "ప్రసూనము", "సుమము", "విరి",
        "వనము", "ఉద్యానవనము", "ఆరామము", "ఉపవనము", "కుంజము", "నికుంజము", "లతాగృహము", "పొదరిల్లు", "తోపు", "అడవి", "అరణ్యము",
    ],
    "Fauna (ప్రాణి-జంతు)": [
        "సింహ", "పులి", "ఏనుగు", "గజ", "కరి", "గుఱ్ఱ", "గుర్ర", "అశ్వ", "హయ", "ఆవు",
        "గోవు", "పాము", "సర్ప", "నాగ", "హంస", "నెమలి", "మయూర", "చిలుక", "శుక", "కోకిల",
        "పిక", "తుమ్మెద", "భ్రమర", "మృగ", "లేడి", "పక్షి", "పిట్ట", "గరుడ", "మీన", "చేప",
        "శార్దూల", "వ్యాఘ్ర", "భల్లూక", "ఎలుగు", "వరాహ", "పంది", "మహిష", "దున్న", "ఎద్దు", "వృషభ", "కుక్క", "శునక", "నక్క", "జంబుక",
        "కోతి", "కపి", "వానర", "మర్కట", "ఒంటె", "ఉష్ట్ర", "జింక", "హరిణ", "కృష్ణసార", "కస్తూరిమృగ", "కురంగ", "సారంగ",
        "చక్రవాక", "చక్రవాకము", "కొంగ", "బక", "చాతక", "చకోర", "కపోత", "పావురము", "గృధ్ర", "గద్ద", "డేగ", "శ్యేన", "కాకి", "కాక", "వాయస", "గుడ్లగూబ", "ఉలూక",
        "మత్స్య", "కూర్మ", "తాబేలు", "మకర", "మొసలి", "నక్ర", "కప్ప", "మండూక", "తేలు", "వృశ్చిక", "చీమ", "తేనెటీగ", "మధుకర", "షట్పద", "ఈగ", "దోమ", "సీతాకోకచిలుక", "మిణుగురు",
        "గోపుచ్ఛ", "అహి", "భుజంగ", "ఫణి", "ఉరగ", "కాళియ", "శేష", "వాసుకి", "తక్షక", "పన్నగ",
    ],
    "Weapons & Warfare (ఆయుధ-యుద్ధ)": [
        "యుద్ధ", "సమర", "రణ", "సంగ్రామ", "బాణ", "శర", "ధనుస్సు", "విల్లు", "ఖడ్గ", "కత్తి",
        "గద", "చక్ర", "శూల", "వజ్ర", "అస్త్ర", "శస్త్ర", "కవచ", "రథ", "సేన", "సైన్య",
        "వీర", "యోధ", "జోదు", "శత్రు", "విజయ", "జయ", "పరాక్రమ", "శౌర్య", "వధ", "సంహార",
        "పోరు", "పోరాటము", "బవరము", "కయ్యము", "ఆహవ", "రణరంగము", "కదనము", "సమరాంగణ", "కురుక్షేత్ర", "అక్షౌహిణి", "చతురంగబలము", "పదాతి", "రథికుడు", "గజసైన్యము", "తురగబలము",
        "తోమరము", "పరశు", "ముసలము", "భల్లము", "శక్తి", "కుంతము", "ఈటె", "భల్లెము", "కృపాణము", "కరవాలము", "అసి", "చర్మ", "డాలు", "ఖేటకము", "శిరస్త్రాణము", "తూణీరము", "అమ్ములపొది", "జ్యా", "అల్లెత్రాడు", "నారి", "శింజిని",
        "బ్రహ్మాస్త్రము", "పాశుపతాస్త్రము", "నారాయణాస్త్రము", "ఆగ్నేయాస్త్రము", "వారుణాస్త్రము", "వాయవ్యాస్త్రము", "నాగాస్త్రము", "గాండీవము", "శార్ఙ్గము", "సుదర్శనము", "కౌమోదకి", "పాంచజన్యము", "నందకము",
        "పరాజయము", "ఓటమి", "గెలుపు", "ఓడిపోవు", "వధించు", "చంపు", "రూపుమాపు", "సంహరించు", "కూల్చు", "తెగటార్చు", "నరకు", "ఖండించు", "ఛేదించు",
    ],
    "Emotions & Rasa (భావ-రస)": [
        "ప్రేమ", "అనురాగ", "శృంగార", "వలపు", "మోహ", "ఆనంద", "సంతోష", "హర్ష", "సుఖ",
        "నవ్వు", "హాస", "శోక", "దుఃఖ", "కరుణ", "దయ", "జాలి", "ఏడుపు", "కన్నీరు",
        "కోప", "క్రోధ", "రౌద్ర", "భయ", "వెఱపు", "భీతి", "అద్భుత", "ఆశ్చర్య", "శాంతి",
        "వైరాగ్య", "భక్తి", "గర్వ", "మద", "అసూయ", "చింత", "మనసు", "హృదయ",
        "ఉత్సాహము", "ఔత్సుక్యము", "వ్రీడ", "సిగ్గు", "లజ్జ", "జుగుప్స", "ఈర్ష్య", "అసహనము", "విషాదము", "వ్యథ", "తాపము", "విరహము", "వియోగము", "ఎడబాటు",
        "ఆశ", "నిరాశ", "కాంక్ష", "కోరిక", "తమి", "వేడుక", "మురిపెము", "ముద్దు", "ఆదరము", "ఆప్యాయత", "వాత్సల్యము", "అభిమానము", "గౌరవము", "మర్యాద", "కృతజ్ఞత",
        "ధైర్యము", "సాహసము", "పట్టుదల", "ఓర్పు", "సహనము", "క్షమ", "తృప్తి", "సంతృప్తి", "అసంతృప్తి", "అలుక", "కినుక", "ఉడుకుమోత", "రోషము", "ఆగ్రహము",
        "ఆవేదన", "ఆక్రందన", "విలాపము", "పరితాపము", "పశ్చాత్తాపము", "చింతన", "సంశయము", "భ్రాంతి", "భ్రమ", "మూర్ఛ", "ఉన్మాదము", "ఆవేశము",
    ],
    "Royalty & Polity (రాజ్య-సభ)": [
        "రాజు", "రాజ", "రేడు", "నృప", "భూప", "చక్రవర్తి", "రాణి", "మంత్రి", "సభ", "కొలువు",
        "సింహాసన", "కిరీట", "మకుట", "ఛత్ర", "చామర", "రాజ్య", "పుర", "నగర", "కోట", "దుర్గ",
        "ధన", "కనక", "రత్న", "మణి", "ముత్య", "సంపద", "కలిమి", "దాన", "నీతి", "ధర్మ", "న్యాయ",
        "ప్రభువు", "ఏలిక", "పాలకుడు", "రాజేంద్ర", "మహీపతి", "భూపాల", "అధిపతి", "దండనాయక", "సేనాని", "సేనాపతి", "ప్రధాని", "అమాత్య", "సచివ", "పురోహిత", "రాజగురు", "దూత", "చారుడు", "గూఢచారి",
        "రాజధాని", "రాజభవనము", "అంతఃపురము", "అంతఃపుర", "కొలువుకూటము", "ఆస్థానము", "సభాభవనము", "మంటపము", "ద్వారపాలకుడు", "ప్రతీహార", "కంచుకి", "వందిమాగధులు", "బందీలు", "సూత", "మాగధ", "వైతాళికుడు",
        "సామ", "దాన", "భేద", "దండ", "షడ్గుణములు", "సప్తాంగము", "చతురుపాయములు", "కోశము", "బలము", "మిత్రము", "అమాత్యము", "జనపదము", "రాజసూయ", "అశ్వమేధ", "పట్టాభిషేకము", "పట్టము", "అభిషేకము", "కిరీటధారణ",
        "సామంత", "మండలేశ్వర", "మహామండలేశ్వర", "నాయకుడు", "పాలెగాడు", "దేశాధిపతి", "పరిపాలన", "శాసనము", "ఆజ్ఞ", "ఆనతి", "కట్టడ", "పన్ను", "సుంకము", "కప్పము", "శిస్తు",
    ],
    "Nature & Cosmos (ప్రకృతి-గ్రహ)": [
        "సూర్య", "రవి", "భాస్కర", "చంద్ర", "శశి", "ఇందు", "నెల", "వెన్నెల", "తార", "చుక్క",
        "ఆకాశ", "గగన", "నింగి", "భూమి", "ధర", "నేల", "కొండ", "గిరి", "పర్వత", "నది", "ఏరు",
        "సముద్ర", "సాగర", "సంద్ర", "జల", "నీరు", "అగ్ని", "నిప్పు", "వాయు", "గాలి", "మేఘ",
        "మబ్బు", "వాన", "వర్ష", "మెరుపు", "వెలుగు", "కాంతి", "తేజ", "చీకటి", "తిమిర",
        "అంబరము", "ఖము", "వియత్తు", "అంతరిక్షము", "నభము", "దివి", "స్వర్గము", "నక్షత్రము", "తారక", "గ్రహము", "ధూమకేతువు", "ఉల్క", "తోకచుక్క", "రాహువు", "కేతువు", "శని", "కుజ", "బుధ", "గురు", "శుక్ర",
        "ఉదయము", "సంధ్య", "ప్రభాతము", "అరుణోదయము", "సాయంసంధ్య", "మధ్యాహ్నము", "అపరాహ్ణము", "రాత్రి", "నిశ", "నిశీథము", "యామిని", "రజని", "అమావాస్య", "పున్నమి", "పూర్ణిమ", "శుక్లపక్షము", "కృష్ణపక్షము",
        "తరంగము", "అల", "కెరటము", "సుడి", "వరద", "ప్రవాహము", "జలధి", "వారిధి", "అంబుధి", "పయోధి", "కాసారము", "సరోవరము", "తటాకము", "కొలను", "చెరువు", "బావి", "కాలువ", "జలపాతము", "నిర్ఝరము", "ఝరి", "సెలయేరు",
        "ఉరుము", "పిడుగు", "తుపాను", "వడగళ్ళు", "మంచు", "హిమము", "తుహినము", "కుంభవృష్టి", "ముసురు", "జల్లు", "చినుకు", "ఇంద్రధనుస్సు", "హరివిల్లు", "కాంతిరేఖ", "కిరణము", "అంశువు", "మయూఖము",
        "ఋతువు", "వసంతము", "గ్రీష్మము", "వర్షము", "శరత్తు", "హేమంతము", "శిశిరము", "ఎండ", "వేసవి", "చలి", "ఉష్ణము", "శీతము", "మలయమారుతము", "చల్లగాలి", "దక్షిణానిలము",
    ],
    "Sacred & Philosophy (ధర్మ-భక్తి)": [
        "దేవ", "దైవ", "భగవ", "పరమ", "ఆత్మ", "బ్రహ్మ", "వేద", "శాస్త్ర", "పురాణ", "మంత్ర",
        "తపస్సు", "తపసి", "యోగ", "ధ్యాన", "పూజ", "అర్చన", "స్తుతి", "నమస్కార", "మొక్కు",
        "పుణ్య", "పాప", "మోక్ష", "ముక్తి", "స్వర్గ", "నరక", "జ్ఞాన", "సత్య", "నిత్య", "గురు",
        "ముని", "ఋషి", "భక్త", "దాస", "కృప", "వర", "శరణు", "తీర్థ", "క్షేత్ర",
        "అద్వైతము", "విశిష్టాద్వైతము", "ద్వైతము", "మాయ", "అవిద్య", "జీవుడు", "జీవాత్మ", "పరమాత్మ", "పరబ్రహ్మము", "ఈశ్వరుడు", "సగుణ", "నిర్గుణ", "సంసారము", "కర్మబంధము", "పునర్జన్మ", "జన్మ", "మృత్యువు", "కైవల్యము", "అపవర్గము", "నిర్వాణము",
        "ఉపనిషత్తు", "గీత", "భాగవతము", "రామాయణము", "మహాభారతము", "స్మృతి", "శ్రుతి", "ఇతిహాసము", "ఆగమము", "తంత్రము", "సూత్రము", "భాష్యము", "వ్యాఖ్య", "కీర్తన", "భజన", "నామస్మరణ", "జపము", "అష్టాక్షరి", "పంచాక్షరి", "ఓంకారము", "ప్రణవము",
        "యజ్ఞము", "యాగము", "హోమము", "అగ్నిహోత్రము", "అభిషేకము", "ఆరతి", "నైవేద్యము", "ప్రసాదము", "వ్రతము", "నోము", "ఉపవాసము", "దీక్ష", "సంకల్పము", "ప్రదక్షిణము", "సాష్టాంగము", "నమస్సు",
        "ధర్మము", "అధర్మము", "అర్థము", "కామము", "మోక్షము", "పురుషార్థము", "చతుర్విధ", "వర్ణాశ్రమ", "ఆశ్రమము", "బ్రహ్మచర్యము", "గృహస్థాశ్రమము", "వానప్రస్థము", "సన్యాసము", "వైరాగ్యము", "విరక్తి", "శమము", "దమము", "సమాధి", "సాధన", "సిద్ధి",
        "అవతారము", "ఆవిర్భావము", "శరణాగతి", "ప్రపత్తి", "భక్తిమార్గము", "జ్ఞానమార్గము", "కర్మమార్గము", "రాజయోగము", "హఠయోగము", "శివభక్తి", "హరిభక్తి", "వైష్ణవము", "శైవము", "శాక్తేయము", "స్మార్తము", "వీరశైవము", "లింగధారణము",
    ],
    "Body & Poetic Beauty (అంగ-సౌందర్య)": [
        "ముఖ", "మొగ", "వదన", "కన్ను", "నయన", "లోచన", "నేత్ర", "చూపు", "కటాక్ష", "కురులు",
        "వేణి", "నుదురు", "అధర", "పెదవి", "నవ్వు", "దరహాస", "కంఠ", "హస్త", "కర", "చెయ్యి",
        "పాద", "చరణ", "అడుగు", "తనువు", "మేను", "దేహ", "శరీర", "అంద", "సౌందర్య", "లావణ్య",
        "కపోలము", "చెక్కిలి", "చుబుకము", "నాసిక", "ముక్కు", "శ్రవణము", "చెవి", "కర్ణము", "కుండలము", "దంతము", "పలువరుస", "రదనము", "జిహ్వ", "కంఠము", "కంబుకంఠము",
        "భుజము", "బాహువు", "అంసము", "వక్షము", "కుచము", "స్తనము", "నాభి", "ఉదరము", "మధ్యము", "నడుము", "కటి", "జఘనము", "ఊరువు", "తొడ", "జంఘ", "పిక్క", "పాదపద్మము", "అంగుళి", "వ్రేలు", "గోరు", "నఖము", "అరచేయి", "కరతలము", "కంకణము",
        "ముంగురులు", "కుంతలము", "శిరోజము", "అలకము", "కేశపాశము", "జడ", "జటాజూటము", "సిగ", "కొప్పు", "ధమ్మిల్లము", "తిలకము", "బొట్టు", "కాటుక", "కజ్జలము", "అంజనము", "సింధూరము", "కనుబొమ", "భ్రూలత", "భ్రూయుగళి", "కనుదోయి", "కన్నులు", "చూపులు",
        "చెలువ", "చెలువము", "సొగసు", "సొబగు", "బెడగు", "అందము", "ఒయ్యారము", "ఒయ్యారి", "వయ్యారి", "హొయలు", "విలాసము", "లాలిత్యము", "మార్దవము", "కోమలము", "కాంతి", "కళ", "తళుకు", "మెఱుగు", "మెరుగు", "నిగ్గు", "నిగనిగ",
        "ఆభరణము", "తొడవు", "భూషణము", "హారము", "ముత్యాలసరము", "ఒడ్డాణము", "మేఖల", "కాంచి", "అందెలు", "మంజీరము", "నూపురము", "గజ్జెలు", "కడియము", "వంకి", "ఉంగరము", "ముద్రిక", "పతకము", "కంఠహారము", "కిరీటము", "ముకుటము", "కర్ణాభరణము", "కమ్మలు", "జుంకాలు", "ముక్కెర", "నత్తు", "బులాకి",
    ],
    "Time, Seasons & Festivals (కాల-ఋతు-పర్వ)": [
        "ఋతు", "వసంత", "గ్రీష్మ", "వర్ష", "శరత్", "హేమంత", "శిశిర", "మాస", "పక్ష", "తిథి", "వార", "నక్షత్ర", "యోగ", "కరణ", "దినము", "రేయి", "పగలు", "సంధ్య", "ప్రాతః", "సాయం",
        "యుగ", "కృతయుగము", "త్రేతాయుగము", "ద్వాపరయుగము", "కలియుగము", "కల్ప", "మన్వంతర", "సంవత్సరము", "వత్సరము", "హాయనము", "అయనము", "ఉత్తరాయణము", "దక్షిణాయనము", "నిమిషము", "క్షణము", "ఘడియ", "ముహూర్తము", "యామము", "ఝాము", "జాము", "ప్రహరము",
        "ఉగాది", "శ్రీరామనవమి", "వరలక్ష్మీవ్రతము", "వినాయకచవితి", "దసరా", "విజయదశమి", "నవరాత్రులు", "దీపావళి", "కార్తీకపున్నమి", "సంక్రాంతి", "భోగి", "కనుమ", "శివరాత్రి", "హోలీ", "కామదహనము", "రథసప్తమి", "వసంతపంచమి", "శ్రావణము", "రాఖీ", "కృష్ణాష్టమి", "జన్మాష్టమి", "వైకుంఠఏకాదశి", "ముక్కోటి", "అక్షయతృతీయ", "మహాలయ", "పితృపక్షము",
    ],
    "Kinship & Social Roles (బంధు-వృత్తి)": [
        "తల్లి", "తండ్రి", "అమ్మ", "అయ్య", "కొడుకు", "కూతురు", "పుత్ర", "పుత్రి", "సుత", "సుతుడు", "తనయ", "తనయుడు", "బిడ్డ", "శిశువు", "బాలుడు", "బాల", "కన్య", "కన్యక",
        "అన్న", "తమ్ముడు", "అక్క", "చెల్లి", "అగ్రజ", "అనుజ", "సోదరుడు", "సోదరి", "భ్రాత", "మేనమామ", "మామ", "అత్త", "బావ", "మరదలు", "వదిన", "అల్లుడు", "కోడలు", "పిన్ని", "పెద్దమ్మ", "తాత", "అవ్వ", "మనుమడు",
        "భర్త", "భార్య", "పతి", "సతి", "ఆలి", "మగడు", "ప్రాణేశ", "ప్రియుడు", "ప్రియురాలు", "కాంతుడు", "కాంత", "వధువు", "వరుడు", "వివాహము", "పెండ్లి", "కల్యాణము", "స్వయంవరము", "గాంధర్వవివాహము",
        "గురువు", "శిష్యుడు", "ఆచార్యుడు", "ఉపాధ్యాయుడు", "ఒజ్జ", "విద్యార్థి", "బ్రహ్మచారి", "పురోహితుడు", "వైద్యుడు", "కవి", "పండితుడు", "విద్వాంసుడు", "గాయకుడు", "నటుడు", "నర్తకి", "వేశ్య", "గణిక", "దాసి", "దాసుడు", "సేవకుడు", "భటుడు", "కాపలాదారు", "రైతు", "కర్షకుడు", "వర్తకుడు", "వైశ్యుడు", "శెట్టి", "కమ్మరి", "కుమ్మరి", "చాకలి", "మంగలి", "కంసాలి", "వడ్రంగి", "సాలె", "జాలరి", "గొల్ల", "కాపు", "బోయ", "ఎఱుకల", "చెంచు",
        "స్నేహితుడు", "మిత్రుడు", "సఖుడు", "సఖి", "చెలి", "చెలికత్తె", "నెచ్చెలి", "చెలికాడు", "బంధువు", "చుట్టము", "జ్ఞాతి", "శత్రువు", "విరోధి", "వైరి", "అరి", "అతిథి", "పొరుగువాడు",
    ],
    "Colours & Gems (వర్ణ-రత్న)": [
        "తెల్ల", "తెలుపు", "శ్వేత", "ధవళ", "శుక్ల", "నల్ల", "నలుపు", "కృష్ణ", "శ్యామ", "నీల", "నీలి", "ఎఱ్ఱ", "ఎర్ర", "అరుణ", "రక్త", "లోహిత", "కెంపు", "పచ్చ", "హరిత", "ఆకుపచ్చ", "పసుపు", "పీత", "కనక", "హేమ", "స్వర్ణ", "బంగారు", "వెండి", "రజత", "తామ్ర", "రాగి", "ఇనుము", "కాంస్య",
        "పగడము", "ప్రవాళము", "ముత్యము", "ముక్తా", "మరకతము", "వజ్రము", "హీరము", "మాణిక్యము", "పద్మరాగము", "నీలము", "ఇంద్రనీలము", "వైడూర్యము", "గోమేధికము", "పుష్యరాగము", "స్ఫటికము", "శంఖము", "శుక్తి", "చంద్రకాంతము", "సూర్యకాంతము", "కౌస్తుభము", "చింతామణి", "శమంతకము", "స్యమంతకము", "నవరత్నములు",
    ],
    "Music, Dance & Arts (సంగీత-నాట్య-కళ)": [
        "సంగీత", "గాన", "గీత", "రాగ", "తాళ", "లయ", "శ్రుతి", "స్వర", "సప్తస్వరములు", "షడ్జము", "ఋషభము", "గాంధారము", "మధ్యమము", "పంచమము", "ధైవతము", "నిషాదము", "వీణ", "వేణువు", "మురళి", "తంబుర", "మృదంగము", "డోలు", "భేరి", "దుందుభి", "శంఖము", "కాహళి", "నాదస్వరము",
        "నాట్య", "నృత్య", "నటన", "అభినయము", "భంగిమ", "నర్తకి", "పేరణి", "కూచిపూడి", "లాస్యము", "తాండవము", "ముద్ర", "హస్తము", "చిత్రలేఖనము", "చిత్ర", "శిల్ప", "శిల్పి", "వాస్తు", "ఆలయ", "గోపుర", "మంటపము", "స్తంభము",
        "కావ్యము", "ప్రబంధము", "శతకము", "నాటకము", "ప్రహసనము", "యక్షగానము", "హరికథ", "బుర్రకథ", "జానపదము", "కీర్తన", "పదము", "జావళి", "తిల్లాన", "వర్ణము", "ఆలాపన", "సరిగమ", "పల్లవి", "అనుపల్లవి", "చరణము",
    ],
    "Food, Agriculture & Village Life (ఆహార-వ్యవసాయ-గ్రామీణ)": [
        "పొలము", "చేను", "పంట", "వరి", "ధాన్యము", "వడ్లు", "బియ్యము", "అన్నము", "కూడు", "కూర", "పప్పు", "పులుసు", "చారు", "పచ్చడి", "పాలు", "పెరుగు", "మజ్జిగ", "వెన్న", "నెయ్యి", "తేనె", "బెల్లము", "చక్కెర", "పంచదార", "ఉప్పు", "పులుపు", "తీపి", "చేదు", "కారము", "వగరు", "ఒగరు", "ఉప్పదనము",
        "నాగలి", "కొడవలి", "గొడ్డలి", "గంప", "బుట్ట", "కుండ", "కుమ్మరి", "చెరువు", "బావి", "కాలువ", "మడి", "గట్టు", "కళ్ళము", "ధాన్యరాశి", "కొట్టము", "పాక", "ఊరు", "పల్లె", "గ్రామము", "వాడ", "రచ్చబండ", "చావడి", "సంత", "అంగడి", "బజారు", "వీధి", "సందు", "దారి", "బాట",
        "కరువు", "కఱవు", "క్షామము", "వర్షాభావము", "వరద", "ఉప్పెన", "తుఫాను", "మహమ్మారి", "అనావృష్టి", "అతివృష్టి", "సుభిక్షము", "సస్యశ్యామల", "సిరిసంపదలు",
    ],
    "Death, War-dead & Afterlife (మరణ-పరలోక)": [
        "మరణ", "చావు", "మృత్యు", "మృతి", "యమ", "యమపాశము", "యమదూత", "యమలోకము", "నరకము", "వైతరణి", "రౌరవము", "కాలము", "అంతకుడు", "కృతాంతుడు", "శవము", "కళేబరము", "శ్మశానము", "చితి", "దహనము", "అంత్యక్రియలు", "పిండప్రదానము", "తర్పణము", "శ్రాద్ధము", "పితృదేవతలు", "పితరులు", "ప్రేతము", "భూతము", "పిశాచము", "డాకిని", "శాకిని", "బేతాళము",
        "వీరమరణము", "వీరస్వర్గము", "స్వర్గప్రాప్తి", "అమరత్వము", "మోక్షప్రాప్తి", "సద్గతి", "దుర్గతి", "పునర్జన్మ", "జన్మరాహిత్యము", "కైవల్యము",
    ],
    "Learning, Language & Poetics (విద్య-భాష-అలంకార)": [
        "విద్య", "విద్వత్తు", "పాండిత్యము", "కవిత్వము", "కవిత", "కావ్యము", "పద్యము", "గద్యము", "చంపువు", "ప్రబంధము", "శతకము", "ఛందస్సు", "వ్యాకరణము", "నిఘంటువు", "అలంకారము", "రసము", "ధ్వని", "రీతి", "గుణము", "దోషము", "అర్థము", "శబ్దము", "పదము", "వాక్యము", "భాష", "తెనుగు", "తెలుగు", "సంస్కృతము", "ప్రాకృతము", "ద్రావిడము",
        "లిపి", "అక్షరము", "వర్ణము", "స్వరము", "వ్యంజనము", "సంధి", "సమాసము", "విభక్తి", "ప్రత్యయము", "ధాతువు", "క్రియ", "నామవాచకము", "సర్వనామము", "విశేషణము", "అవ్యయము", "ఉపసర్గ", "తద్ధితము", "కృదంతము",
        "ఆశువు", "అవధానము", "సమస్యాపూరణము", "దత్తపది", "నిషిద్ధాక్షరి", "వర్ణన", "ఉపమ", "రూపకము", "ఉత్ప్రేక్ష", "శ్లేష", "యమకము", "అనుప్రాసము", "ముక్తపదగ్రస్తము", "చిత్రకవిత్వము", "గోమూత్రికాబంధము", "నాగబంధము", "ఖడ్గబంధము",
    ],
    "Cities, Architecture & Material Culture (నగర-నిర్మాణ)": [
        "పురము", "నగరము", "పట్టణము", "రాజధాని", "కోట", "దుర్గము", "ప్రాకారము", "కందకము", "ఖాతిక", "గోపురము", "తోరణము", "వాకిలి", "ద్వారము", "కవాటము", "తలుపు", "కిటికీ", "గవాక్షము", "వాతాయనము", "అరుగు", "అరమరిక", "మేడ", "సౌధము", "హర్మ్యము", "ప్రాసాదము", "మందిరము", "భవనము", "సదనము", "నిలయము", "గృహము", "కుటీరము", "పర్ణశాల", "ఆశ్రమము", "మఠము", "దేవాలయము", "గుడి", "కోవెల", "మంటపము", "ప్రాంగణము", "అంగణము", "వీథి", "రాజమార్గము", "చౌరస్తా", "సంత", "బజారు", "ఆపణము", "వాణిజ్యము",
        "రథము", "శకటము", "బండి", "పల్లకి", "శిబిక", "అంబారి", "నావ", "పడవ", "ఓడ", "తెప్ప", "వంతెన", "సేతువు", "రేవు", "ఘట్టము", "సోపానము", "మెట్లు", "తటాకము", "దీర్ఘిక", "పుష్కరిణి", "బావి", "వావి",
    ],
}

NAVARASA_LEXICON: Dict[str, List[str]] = {
    "Śṛṅgāra (శృంగార - Love/Beauty)": [
        "ప్రేమ", "వలపు", "మోహ", "శృంగార", "అనురాగ", "చెలి", "కాంత", "మగువ", "వెలది",
        "అంద", "లావణ్య", "వెన్నెల", "మల్లి", "కటాక్ష", "నవ్వు", "చెంత", "కౌగిలి", "మధుర", "ప్రియు",
        "విరహము", "విరహిణి", "సంభోగము", "సంగమము", "కూడిక", "కలయిక", "తమి", "వేడుక", "మురిపెము", "ముద్దు", "చుంబనము", "ఆలింగనము", "కౌగిలింత",
        "నాయిక", "నాయకుడు", "అభిసారిక", "వాసకసజ్జిక", "స్వాధీనపతిక", "ఖండిత", "కలహాంతరిత", "విప్రలబ్ధ", "ప్రోషితభర్తృక", "విరహోత్కంఠిత", "సఖి", "దూతిక", "సంకేతము", "ప్రణయము", "అనురాగము", "మన్మథుడు", "మదనుడు", "కాముడు", "పుష్పబాణము", "రతి", "వసంతుడు",
        "సొగసు", "సొబగు", "చెలువ", "హొయలు", "ఒయ్యారము", "విలాసము", "లాలిత్యము", "కులుకు", "మెఱుగు", "తళుకు", "కనుసన్న", "కనుదోయి", "చూపు", "సిగ్గు", "వ్రీడ", "లజ్జ", "ఊసులు", "ముచ్చట", "సరసము", "సరసోక్తి", "పరిహాసము",
    ],
    "Hāsya (హాస్య - Humor/Wit)": [
        "నవ్వు", "హాస", "పరిహాస", "నగవు", "వేళాకోళ", "వింత", "చిత్ర", "మూర్ఖ", "బేల", "విదూషక",
        "వేళాకోళము", "చమత్కారము", "చతురోక్తి", "హాస్యము", "పరిహాసోక్తి", "అపహాస్యము", "వికటము", "వినోదము", "విడ్డూరము", "తమాషా", "కులాసా", "చెణుకు", "చురక", "ఎత్తిపొడుపు", "ఆటపట్టు", "వెక్కిరించు", "ఎగతాళి", "నగుబాటు", "నవ్వులాట", "వికటకవి", "విదూషకుడు", "అతిశయోక్తి", "ఘటనాటకము",
    ],
    "Karuṇa (కరుణ - Compassion/Pathos)": [
        "కరుణ", "దయ", "జాలి", "శోక", "దుఃఖ", "కన్నీరు", "ఏడుపు", "విలాప", "దీన", "ఆర్త",
        "బాధ", "వ్యథ", "వియోగ", "ఎడబాటు", "కృప", "లేమి", "పేద",
        "విలాపము", "రోదనము", "ఆక్రందనము", "హాహాకారము", "ఆర్తనాదము", "శోకించు", "విలపించు", "దుఃఖించు", "కుమిలి", "కుంగు", "కన్నీళ్ళు", "అశ్రువులు", "బాష్పములు", "నేత్రజలము", "మూర్ఛ", "మూర్ఛిల్లు", "కూలు", "నేలబడు",
        "ఓదార్పు", "సాంత్వన", "అనాథ", "అభాగ్యుడు", "దురదృష్టము", "దౌర్భాగ్యము", "విధివైపరీత్యము", "కర్మఫలము", "హృదయవిదారకము", "హృదయభేదకము", "కంటతడి", "శోకసంద్రము", "శోకార్ణవము", "వైధవ్యము", "విధవ", "అనాథలు",
    ],
    "Raudra (రౌద్ర - Fury/Wrath)": [
        "కోప", "క్రోధ", "రౌద్ర", "ఆగ్రహ", "కనల", "మండు", "అగ్ని", "నిప్పు", "దహన", "నాశన",
        "భస్మ", "గద్దించు", "గర్జించు", "రుద్ర", "ఉగ్ర", "ప్రళయ",
        "కోపము", "క్రోధము", "ఆగ్రహము", "రోషము", "ఉద్రేకము", "కినుక", "అలుక", "ఆవేశము", "మండిపడు", "ఉడికిపోవు", "కనులెర్ర", "కన్నులెర్రజేయు", "భ్రుకుటి", "కనుబొమముడి", "పండ్లు కొరుకు", "దంతములు కొరుకు", "ఊగిపోవు", "భీషణ", "ఘోర", "ప్రచండ", "భయంకర",
        "శపించు", "శాపము", "దండించు", "శిక్షించు", "ప్రతిజ్ఞ", "శపథము", "ప్రతీకారము", "పగ", "వైరము", "కక్ష", "రక్తపాతము", "సంహారము", "మారణకాండ", "ప్రళయకాలము", "కాలరుద్రుడు", "తాండవము",
    ],
    "Vīra (వీర - Heroism/Valor)": [
        "వీర", "శౌర్య", "పరాక్రమ", "ధైర్య", "బల", "యుద్ధ", "రణ", "సమర", "జయ", "విజయ",
        "ధను", "బాణ", "ఖడ్గ", "సింహ", "తేజ", "కీర్తి", "ప్రతాప", "యోధ", "దాన", "ధర్మ",
        "వీరుడు", "శూరుడు", "పరాక్రమము", "విక్రమము", "శౌర్యము", "సాహసము", "ధైర్యము", "పౌరుషము", "ఉత్సాహము", "జైత్రయాత్ర", "దిగ్విజయము", "రణరంగము", "సమరాంగణము", "కదనము", "కయ్యము", "పోరు", "అభిమానధనుడు", "మానధనుడు", "ప్రతిజ్ఞ", "శపథము", "వీరగాథ", "వీరాలాపము", "వీరమాత", "వీరపత్ని", "వీరస్వర్గము",
        "దానవీర", "దయావీర", "ధర్మవీర", "యుద్ధవీర", "దానశీలుడు", "త్యాగి", "త్యాగము", "మహాత్ముడు", "మహానుభావుడు", "ఘనుడు", "ధీరుడు", "ధీరోదాత్తుడు", "ధీరలలితుడు", "ధీరోద్ధతుడు", "ధీరశాంతుడు",
    ],
    "Bhayānaka (భయానక - Terror/Fear)": [
        "భయ", "భీతి", "వెఱపు", "వణుకు", "కంపించు", "ఘోర", "భయంకర", "చీకటి", "రాక్షస",
        "పిశాచ", "మరణ", "చావు", "యమ", "నరక", "ఆపద", "కష్ట",
        "భయము", "వెరపు", "వెఱచు", "హడలు", "భీతిల్లు", "జడియు", "జంకు", "కలవరము", "తల్లడము", "దిగులు", "ఆందోళన", "దిగ్భ్రమ", "గగుర్పాటు", "రోమాంచము", "చెమటలు", "స్వేదము", "గజగజ", "గడగడ", "వణకు", "కంపము",
        "భయానకము", "భీకరము", "భీషణము", "భీమము", "దారుణము", "ఘోరము", "అఘోరము", "విపత్తు", "ఉత్పాతము", "దుశ్శకునము", "అపశకునము", "దుర్నిమిత్తము", "కాళరాత్రి", "అమావాస్య", "శ్మశానము", "ప్రేతము", "బేతాళము", "భూతము", "డాకిని", "శాకిని", "ఉగ్రము", "ప్రళయము", "మహాప్రళయము", "ఘర్జన", "అట్టహాసము",
    ],
    "Bībhatsa (బీభత్స - Disgust)": [
        "రోత", "అసహ్య", "మలిన", "మురికి", "కుళ్ళు", "దుర్గంధ", "శవ", "రక్త", "నెత్తురు", "దుష్ట", "నీచ",
        "కంపు", "కంపుకొట్టు", "దుర్వాసన", "దుర్గంధము", "వాంతి", "ఉమ్ము", "చీము", "చీమిడి", "మలము", "మూత్రము", "పురుగులు", "క్రిములు", "కళేబరము", "శవము", "శవాలు", "కపాలము", "ఎముకలు", "అస్థికలు", "మాంసము", "రక్తప్రవాహము", "రక్తసిక్తము", "నెత్తుటి", "నెత్తురుకూడు", "గృధ్రములు", "కాకులు", "నక్కలు", "శ్మశానము", "చితి", "పొగ", "కుళ్లు", "కుళ్లిన", "ఏవగింపు", "ఏవగించు", "అసహ్యించు", "జుగుప్స", "అసహ్యము", "అపవిత్రము", "అమేధ్యము", "అశుచి", "అపరిశుభ్రము", "మైల",
    ],
    "Adbhuta (అద్భుత - Wonder/Awe)": [
        "అద్భుత", "ఆశ్చర్య", "వింత", "మహిమ", "దివ్య", "విశ్వరూప", "అపురూప", "విచిత్ర",
        "రమ్య", "మనోహర", "మెరుపు", "తేజస్సు", "కల్ప", "మాయ",
        "అద్భుతము", "ఆశ్చర్యము", "విస్మయము", "విడ్డూరము", "అబ్బురము", "అబ్బురపడు", "ఆశ్చర్యపడు", "నివ్వెరపోవు", "నివ్వెరపాటు", "దిగ్భ్రమ", "చకితుడు", "స్తంభించు", "మ్రాన్పడు", "ఇంద్రజాలము", "మాయాజాలము", "మహేంద్రజాలము", "కనికట్టు", "చమత్కృతి", "అలౌకికము", "అతిమానుషము", "మానవాతీతము", "దైవికము", "అవతారము", "విశ్వరూపదర్శనము", "అనంతము", "అపారము", "అగాధము", "అద్వితీయము", "అనన్యసామాన్యము", "అనుపమానము",
        "ఐరావతము", "కల్పవృక్షము", "కామధేనువు", "అమృతము", "పారిజాతము", "చింతామణి", "మందరగిరి", "క్షీరసాగరమథనము", "హాలాహలము", "కాలకూటము", "సుదర్శనచక్రము", "పుష్పకవిమానము", "గాండీవము", "కౌస్తుభము", "శ్యమంతకమణి",
    ],
    "Śānta (శాంత - Serenity/Devotion)": [
        "శాంతి", "శాంత", "భక్తి", "ధ్యాన", "యోగ", "మోక్ష", "ముక్తి", "వైరాగ్య", "జ్ఞాన",
        "సత్య", "నిత్య", "తపస్సు", "ముని", "గురు", "శరణు", "స్తోత్ర", "నమస్కార", "పరమాత్మ", "విరక్తి",
        "శాంతము", "ప్రశాంతత", "నిశ్చలము", "నిర్మలము", "నిష్కళంకము", "నిర్వికారము", "సమదృష్టి", "సమత్వము", "ఉపశమనము", "శమము", "దమము", "తితిక్ష", "ఉపరతి", "శ్రద్ధ", "సమాధానము", "సమాధి", "సాధన", "తత్త్వచింతన", "ఆత్మావలోకనము", "బ్రహ్మానందము", "పరమానందము", "చిదానందము", "సచ్చిదానందము", "కైవల్యము", "నిర్వాణము", "అపవర్గము",
        "శరణాగతి", "ప్రపత్తి", "నామస్మరణము", "కీర్తన", "భజన", "హరిభజన", "శివార్చన", "రామనామము", "ఓంకారము", "ప్రణవము", "జపమాల", "తులసీమాల", "రుద్రాక్ష", "విభూతి", "చందనము", "తిలకము", "పంచాక్షరి", "అష్టాక్షరి", "ద్వాదశాక్షరి", "సహస్రనామము", "స్తవము", "స్తుతి", "స్తోత్రము", "మంగళము", "మంగళాశాసనము", "ఆశీర్వచనము", "శుభాకాంక్ష",
    ],
}

TELUGU_NUMERALS: Dict[str, int] = {
    "సున్న": 0, "శూన్యము": 0, "ఒకటి": 1, "ఒక్క": 1, "ఏకము": 1, "రెండు": 2, "ఇరు": 2, "ద్వి": 2, "జంట": 2, "మూడు": 3, "త్రి": 3,
    "నాలుగు": 4, "నాల్గు": 4, "చతుర్": 4, "ఐదు": 5, "అయిదు": 5, "పంచ": 5, "ఆరు": 6, "షట్": 6, "షడ్": 6, "ఏడు": 7, "సప్త": 7,
    "ఎనిమిది": 8, "అష్ట": 8, "తొమ్మిది": 9, "నవ": 9, "పది": 10, "దశ": 10, "పదకొండు": 11, "పండ్రెండు": 12, "పన్నెండు": 12, "ద్వాదశ": 12,
    "పదమూడు": 13, "పదునాలుగు": 14, "చతుర్దశ": 14, "పదునైదు": 15, "పదహారు": 16, "షోడశ": 16, "పదునేడు": 17, "పద్దెనిమిది": 18, "అష్టాదశ": 18, "పంతొమ్మిది": 19,
    "ఇరువది": 20, "ఇరవై": 20, "ముప్పది": 30, "ముప్పై": 30, "నలువది": 40, "నలభై": 40, "ఏబది": 50, "యాభై": 50, "అరువది": 60, "అరవై": 60,
    "డెబ్బది": 70, "డెబ్బై": 70, "ఎనుబది": 80, "ఎనభై": 80, "తొంబది": 90, "తొంభై": 90, "నూరు": 100, "వంద": 100, "శత": 100, "వేయి": 1000, "వెయ్యి": 1000, "సహస్ర": 1000,
    "లక్ష": 100000, "నూరువేలు": 100000, "కోటి": 10000000,
}

TELUGU_CALENDAR: Dict[str, List[str]] = {
    "Months (మాసములు)": ["చైత్రము", "వైశాఖము", "జ్యేష్ఠము", "ఆషాఢము", "శ్రావణము", "భాద్రపదము", "ఆశ్వయుజము", "కార్తీకము", "మార్గశిరము", "పుష్యము", "మాఘము", "ఫాల్గుణము"],
    "Seasons (ఋతువులు)": ["వసంతము", "గ్రీష్మము", "వర్షము", "శరత్తు", "హేమంతము", "శిశిరము"],
    "Pakṣas (పక్షములు)": ["శుక్లపక్షము", "కృష్ణపక్షము", "బహుళపక్షము", "శుద్ధపక్షము"],
    "Tithis (తిథులు)": ["పాడ్యమి", "విదియ", "తదియ", "చవితి", "పంచమి", "షష్ఠి", "సప్తమి", "అష్టమి", "నవమి", "దశమి", "ఏకాదశి", "ద్వాదశి", "త్రయోదశి", "చతుర్దశి", "పౌర్ణమి", "పున్నమి", "అమావాస్య"],
    "Vāras (వారములు)": ["ఆదివారము", "సోమవారము", "మంగళవారము", "బుధవారము", "గురువారము", "శుక్రవారము", "శనివారము", "భానువారము", "ఇందువారము", "భౌమవారము", "సౌమ్యవారము", "బృహస్పతివారము", "భృగువారము", "స్థిరవారము"],
    "Nakṣatras (నక్షత్రములు)": ["అశ్విని", "భరణి", "కృత్తిక", "రోహిణి", "మృగశిర", "ఆర్ద్ర", "పునర్వసు", "పుష్యమి", "ఆశ్లేష", "మఖ", "పుబ్బ", "ఉత్తర", "హస్త", "చిత్త", "స్వాతి", "విశాఖ", "అనూరాధ", "జ్యేష్ఠ", "మూల", "పూర్వాషాఢ", "ఉత్తరాషాఢ", "శ్రవణము", "ధనిష్ఠ", "శతభిషము", "పూర్వాభాద్ర", "ఉత్తరాభాద్ర", "రేవతి"],
    "Rāśis (రాశులు)": ["మేషము", "వృషభము", "మిథునము", "కర్కాటకము", "సింహము", "కన్య", "తుల", "వృశ్చికము", "ధనుస్సు", "మకరము", "కుంభము", "మీనము"],
    "Navagrahas (నవగ్రహములు)": ["సూర్యుడు", "చంద్రుడు", "కుజుడు", "బుధుడు", "గురుడు", "శుక్రుడు", "శని", "రాహువు", "కేతువు"],
    "Saṃvatsaras (60-year cycle; first 12)": ["ప్రభవ", "విభవ", "శుక్ల", "ప్రమోదూత", "ప్రజోత్పత్తి", "అంగీరస", "శ్రీముఖ", "భావ", "యువ", "ధాత", "ఈశ్వర", "బహుధాన్య"],
    "Directions (దిక్కులు)": ["తూర్పు", "పడమర", "ఉత్తరము", "దక్షిణము", "ఈశాన్యము", "ఆగ్నేయము", "నైరృతి", "వాయవ్యము", "ప్రాచి", "ప్రతీచి", "ఉదీచి", "అవాచి"],
}

KINSHIP_TERMS: Dict[str, str] = {
    "తల్లి": "mother", "అమ్మ": "mother (informal)", "జనని": "mother (tatsama)", "తండ్రి": "father", "నాన్న": "father (informal)", "జనకుడు": "father (tatsama)",
    "కొడుకు": "son", "తనయుడు": "son (tatsama)", "కూతురు": "daughter", "తనయ": "daughter (tatsama)", "అన్న": "elder brother", "తమ్ముడు": "younger brother",
    "అక్క": "elder sister", "చెల్లి": "younger sister", "తాత": "grandfather", "అవ్వ": "grandmother", "మనుమడు": "grandson", "మనుమరాలు": "granddaughter",
    "మామ": "father-in-law / maternal uncle", "అత్త": "mother-in-law / paternal aunt", "బావ": "brother-in-law / cousin (elder)", "మరది": "younger brother-in-law", "వదిన": "elder brother's wife",
    "అల్లుడు": "son-in-law", "కోడలు": "daughter-in-law", "భర్త": "husband", "భార్య": "wife", "పెనిమిటి": "husband (colloquial classical)", "ఆలి": "wife (classical)", "మగడు": "husband (classical)",
    "పతి": "husband / lord", "సతి": "wife / chaste woman", "ప్రాణేశ": "beloved lord", "ప్రాణేశ్వరి": "beloved lady", "చెలి": "female friend", "సఖుడు": "male friend", "మిత్రుడు": "friend",
}

RASA_NAMES_TE: Dict[str, str] = {
    "Śṛṅgāra": "శృంగార రసము", "Hāsya": "హాస్య రసము", "Karuṇa": "కరుణ రసము", "Raudra": "రౌద్ర రసము",
    "Vīra": "వీర రసము", "Bhayānaka": "భయానక రసము", "Bībhatsa": "బీభత్స రసము", "Adbhuta": "అద్భుత రసము",
    "Śānta": "శాంత రసము", "Vātsalya": "వాత్సల్య రసము", "Bhakti": "భక్తి రసము",
}

# ---------------------------------------------------------------------------
# 10. Alaṅkāra (Figure of Speech) Cues
# ---------------------------------------------------------------------------

UPAMA_MARKERS: Set[str] = {
    "వలె", "వలెన్", "బోలి", "పోలి", "పోలు", "పోలును", "వంటి", "అట్లు", "అట్ల",
    "రీతి", "రీతిన్", "భంగి", "భంగిన్", "మాడ్కి", "మాడ్కిన్", "కరణి", "కైవడి",
    "కైవడిన్", "యట్లు", "తుల్య", "సదృశ", "సమాన", "సమము", "సముడు", "ఓలె",
    "తీరున", "తీరు", "తెఱంగున", "తెఱగున", "పగిది", "పగిదిన్", "పగిదిని", "పాగిడి",
    "మాదిరి", "మాదిరిని", "చందమున", "చందంబున", "చాడ్పున", "చాడ్పు", "రీతిని",
    "సాటి", "సాటియైన", "సమానమైన", "సమానుడు", "అట్లుగ", "ఇట్లుగ", "రీతిగ", "మాడ్కిగ",
    "వోలె", "వలెనె", "వలెనే", "వోలెన్", "ఓలిని", "ఓలి", "పోలిక", "పోలికగ",
    "సన్నిభ", "సంకాశ", "నిభ",
}

UTPREKSHA_MARKERS: Set[str] = {
    "అనన్", "అనగ", "అనగా", "అన్నట్లు", "ఏమో", "కాబోలు", "పోలునె", "ఎన్నగ", "తలప",
    "అన్నట్టు", "అన్నట్లుగ", "అనునట్లు", "అనునట్లుగ", "అనవచ్చు", "అనదగు",
    "కాబోలును", "కాబోలునన", "కాబోలునను", "నేమో", "నేమొ", "ఏమొ",
    "అనుకొనెడు", "తోచెడు", "తలపగ", "తలపన్", "తలంపగ", "తలంచగ",
    "ఊహింప", "ఊహింపగ", "భావింప", "భావింపగ", "అగునో", "అగునేమో",
    "అయ్యెనో", "అయ్యెనేమో", "ఎన్ననగు",
}

RUPAKA_HEADS: List[str] = [
    "కమల", "పద్మ", "నీరజ", "అరవింద", "సాగర", "సముద్ర", "అగ్ని", "అనల",
    "దీప", "రత్న", "మణి", "చంద్ర", "సూర్య", "లత", "వల్లి", "సింహ", "వృక్ష", "సరోవర",
    "కల్పవృక్ష", "కల్పతరు", "చింతామణి", "కామధేను", "అమృత", "సుధ", "పీయూష", "తేనె", "మధు",
    "చంద్రిక", "జ్యోత్స్న", "కౌముది", "వెన్నెల", "మేఘ", "ఘన", "జలధర", "తరంగ",
    "భ్రమర", "తుమ్మెద", "హంస", "కోకిల", "మయూర", "శుక", "చకోర", "చక్రవాక",
    "అంబుజ", "కువలయ", "కైరవ", "ఉత్పల", "పంకజ", "సరసిజ", "సరోరుహ", "తామరస",
    "నళిన", "వనజ", "జలజ", "అంభోజ", "శతపత్ర", "సహస్రపత్ర", "చంద్రబింబ", "ఇందుబింబ",
    "మకరందము", "పుష్పము", "కుసుమము", "మాలిక", "హారము", "పల్లవ", "కిసలయ", "చిగురు",
    "సంసారసాగర", "భవార్ణవ", "భవసాగర", "అజ్ఞానతిమిర", "మోహాంధకారము", "కామాగ్ని",
    "శోకాగ్ని", "విరహాగ్ని", "క్రోధాగ్ని", "తపోధన", "కీర్తిలత", "యశోలత", "ధర్మవృక్ష",
    "విద్యాధనము", "విద్యాదీపము", "జ్ఞానదీపము", "జ్ఞానభాను", "జ్ఞానసూర్యుడు", "భక్తిసుధ",
    "భక్తిసాగరము", "కరుణాసముద్రము", "కృపాసాగరుడు", "దయాసింధువు", "శాంతిసుధ", "వైరాగ్యఖడ్గము",
]

ALANKARA_CUES: Dict[str, Dict[str, object]] = {
    "Upamā (ఉపమ)": {
        "def": "Explicit comparison of a subject (upamēya) with a standard (upamāna) via a marker (vācaka) and common property (sādhāraṇa dharma)",
        "markers": sorted(UPAMA_MARKERS),
        "type": "arthālaṅkāra",
    },
    "Utprēkṣā (ఉత్ప్రేక్ష)": {
        "def": "Poet's fancy: the subject is imagined to be something else, marked by 'as if'",
        "markers": sorted(UTPREKSHA_MARKERS),
        "type": "arthālaṅkāra",
    },
    "Rūpaka (రూపక)": {
        "def": "Identification of subject and standard without a marker (often a compound: ముఖకమలము 'face-lotus')",
        "markers": [],
        "heads": RUPAKA_HEADS,
        "type": "arthālaṅkāra",
    },
    "Vyatirēka (వ్యతిరేక)": {
        "def": "Subject said to surpass the standard of comparison",
        "markers": ["మించు", "మిన్న", "అధిక", "కంటె మేటి", "కన్నను", "ఘనమైన", "అతిశయించు", "ఓడించు", "గెల్చు", "జయించు", "తిరస్కరించు", "మీఱు", "మీరు", "మెండు"],
        "type": "arthālaṅkāra",
    },
    "Apahnuti (అపహ్నుతి)": {
        "def": "Denial of the real subject, asserting the fancied one in its place",
        "markers": ["కాదు", "గాదు", "కాదె", "కాక", "ఇదికాదు", "కాదనగ", "వట్టి", "నిజమ్ము కాదు", "మిథ్య"],
        "type": "arthālaṅkāra",
    },
    "Arthāntaranyāsa (అర్థాంతరన్యాస)": {
        "def": "Particular statement supported by a general truth (or vice-versa)",
        "markers": ["కావున", "కావునన్", "అట్లు గావున", "ఏలనన", "ఏలయనిన", "లోకమున", "లోకంబున", "అందుచేత", "తగునె", "సామెత", "నానుడి"],
        "type": "arthālaṅkāra",
    },
    "Dṛṣṭānta (దృష్టాంత)": {
        "def": "Illustration by a parallel example (bimba-pratibimba bhāva)",
        "markers": ["ఉదాహరణ", "దృష్టాంతము", "ఏ రీతి", "ఆ రీతి", "అట్లు కదా", "తదుపమ"],
        "type": "arthālaṅkāra",
    },
    "Atiśayōkti (అతిశయోక్తి)": {
        "def": "Hyperbole",
        "markers": ["బ్రహ్మాండము", "సప్తసముద్రములు", "ఏడులోకములు", "పదునాలుగులోకములు", "దిగ్దంతులు", "ఆకాశమంటు", "నింగినంటు", "కులపర్వతములు", "అష్టదిగ్గజములు", "ముజ్జగములు", "త్రిజగములు", "జగత్త్రయము"],
        "type": "arthālaṅkāra",
    },
    "Virōdhābhāsa (విరోధాభాస)": {
        "def": "Apparent contradiction reconciled on reflection",
        "markers": ["అయినను", "అయ్యును", "అయ్యు", "కాకున్న", "ఐనను", "అయినన్", "విడ్డూరము", "శ్లేషార్థము"],
        "type": "arthālaṅkāra",
    },
    "Śleṣa (శ్లేష)": {
        "def": "Double meaning in a single expression (śabdaśleṣa/arthaśleṣa)",
        "markers": ["శ్లేష", "ద్వ్యర్థి", "ద్వ్యర్థికావ్యము", "ద్వ్యర్థ", "ఉభయార్థ", "రాఘవపాండవీయము", "శ్లేషార్థము"],
        "type": "ubhayālaṅkāra",
    },
    "Yamaka (యమక)": {
        "def": "Repetition of identical sound-groups with different meanings",
        "markers": ["యమకము", "యమకాలంకారము", "ద్విరుక్తి", "అవృత్తి"],
        "type": "śabdālaṅkāra",
    },
    "Anuprāsa (అనుప్రాస)": {
        "def": "Repetition of consonants/syllables for sound effect (chēkānuprāsa, vṛtyanuprāsa, lāṭānuprāsa etc.)",
        "markers": ["అనుప్రాసము", "ఛేకానుప్రాసము", "వృత్త్యనుప్రాసము", "లాటానుప్రాసము", "శ్రుత్యనుప్రాసము", "అంత్యానుప్రాసము", "ముక్తపదగ్రస్తము", "ముక్తపదగ్రస్త", "ప్రాసయతి"],
        "type": "śabdālaṅkāra",
    },
    "Tulyayōgitā / Dīpaka (దీపక)": {
        "def": "Single verb or attribute governs many items",
        "markers": ["దీపకము", "తుల్యయోగిత", "అందఱును", "ఎల్లరును"],
        "type": "arthālaṅkāra",
    },
    "Parisaṅkhya (పరిసంఖ్య)": {
        "def": "Restriction: A and none other",
        "markers": ["మాత్రమే", "తప్ప", "కేవల", "కేవలము", "ఒకటే", "వినా", "తక్క", "అన్యము లేదు", "అన్యము గాదు"],
        "type": "arthālaṅkāra",
    },
    "Svabhāvōkti (స్వభావోక్తి)": {
        "def": "Direct, faithful description of a thing's nature",
        "markers": ["స్వభావము", "స్వభావోక్తి", "స్వరూపము", "వర్ణనము"],
        "type": "arthālaṅkāra",
    },
    "Ananvaya (అనన్వయ)": {
        "def": "Subject compared only to itself (no equal exists)",
        "markers": ["తనకు తానె", "తనకుం దానె సాటి", "తనకు సాటి", "సాటి లేదు", "సాటిలేని", "అనన్యసామాన్యము", "అద్వితీయ", "అనుపమ", "నిరుపమ", "అప్రతిమ", "తనవంటి"],
        "type": "arthālaṅkāra",
    },
    "Pratīpa (ప్రతీప)": {
        "def": "Reversal: the standard is made to resemble or serve the subject",
        "markers": ["ప్రతీపము", "సరిపోలదు", "తిరస్కృత", "అవమానించు", "సాటిరాదు", "సరిరాదు", "తూగదు", "తూగజాలదు", "నిరసించు"],
        "type": "arthālaṅkāra",
    },
    "Sandēha (సందేహ)": {
        "def": "Doubt between two things that resemble each other",
        "markers": ["అయ్యెనో", "కాబోలు", "కాదో", "అయ్యెనొ", "ఇదియో", "అదియో", "సందేహము", "సంశయము"],
        "type": "arthālaṅkāra",
    },
    "Bhrāntimān (భ్రాంతిమాన్)": {
        "def": "Mistaking one thing for another because of resemblance",
        "markers": ["భ్రమసి", "భ్రమించి", "భ్రాంతి", "భ్రాంతిమ", "అని యెంచి", "అని తలచి", "అని భ్రమించి", "పొరబడి", "పొరబడు"],
        "type": "arthālaṅkāra",
    },
    "Samāsōkti (సమాసోక్తి)": {
        "def": "Description of one subject through another's attributes by implication",
        "markers": ["సమాసోక్తి", "సమాసోక్తిగా", "అన్యాపదేశము", "అప్రస్తుతప్రశంస"],
        "type": "arthālaṅkāra",
    },
    "Aprastutapraśaṃsa (అప్రస్తుత ప్రశంస)": {
        "def": "Praise/description of an irrelevant subject to convey the intended one",
        "markers": ["అప్రస్తుత", "అప్రస్తుతప్రశంస", "అన్యాపదేశము", "అన్యాపదేశోక్తి", "పరోక్షోక్తి", "కాకతాళీయము"],
        "type": "arthālaṅkāra",
    },
}

ALANKARA_NAMES_TE: Dict[str, str] = {
    "Upamā": "ఉపమాలంకారము", "Utprēkṣā": "ఉత్ప్రేక్షాలంకారము", "Rūpaka": "రూపకాలంకారము", "Vyatirēka": "వ్యతిరేకాలంకారము",
    "Apahnuti": "అపహ్నుత్యలంకారము", "Arthāntaranyāsa": "అర్థాంతరన్యాసాలంకారము", "Dṛṣṭānta": "దృష్టాంతాలంకారము",
    "Atiśayōkti": "అతిశయోక్త్యలంకారము", "Virōdhābhāsa": "విరోధాభాసాలంకారము", "Śleṣa": "శ్లేషాలంకారము", "Yamaka": "యమకాలంకారము",
    "Anuprāsa": "అనుప్రాసాలంకారము", "Dīpaka": "దీపకాలంకారము", "Parisaṅkhya": "పరిసంఖ్యాలంకారము", "Svabhāvōkti": "స్వభావోక్త్యలంకారము",
    "Ananvaya": "అనన్వయాలంకారము", "Pratīpa": "ప్రతీపాలంకారము", "Sandēha": "సందేహాలంకారము", "Bhrāntimān": "భ్రాంతిమదలంకారము",
    "Samāsōkti": "సమాసోక్త్యలంకారము", "Aprastutapraśaṃsa": "అప్రస్తుతప్రశంసాలంకారము",
}

# ---------------------------------------------------------------------------
# 11. Classical Works Catalogue (author, period, genre, metres)
# ---------------------------------------------------------------------------

CLASSICAL_WORKS: Dict[str, Dict[str, object]] = {
    "ఆంధ్రమహాభారతము (Āndhra Mahābhāratamu)": {
        "authors": ["నన్నయ (Nannaya)", "తిక్కన (Tikkana)", "ఎఱ్ఱన (Errana)"],
        "period": "c. 11th–14th c.", "genre": "Mahākāvya / Itihāsa (Campū)",
        "sections": "పర్వములు (18; Nannaya: 1–2 & part of 3; Tikkana: 4–18; Errana: rest of 3)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము", "వచనము"],
        "makutam": None,
    },
    "శ్రీమదాంధ్ర మహాభాగవతము (Āndhra Mahābhāgavatamu)": {
        "authors": ["బమ్మెర పోతన (Bammera Potana)"], "period": "c. 15th c.", "genre": "Purāṇa / Kāvya",
        "sections": "స్కంధములు (12)", "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము", "వచనము"],
        "makutam": None,
    },
    "రంగనాథ రామాయణము (Raṅganātha Rāmāyaṇamu)": {
        "authors": ["గోన బుద్ధారెడ్డి (Gona Buddha Reddy)"], "period": "c. 13th c.", "genre": "Rāmāyaṇa / Dvipada Kāvya",
        "sections": "కాండములు (7)", "metres": ["ద్విపద"], "makutam": None,
    },
    "మొల్ల రామాయణము (Molla Rāmāyaṇamu)": {
        "authors": ["మొల్ల (Molla)"], "period": "c. 16th c.", "genre": "Rāmāyaṇa / Kāvya",
        "sections": "కాండములు (6)", "metres": ["ఉత్పలమాల", "చంపకమాల", "కందము", "ఆటవెలది", "సీసము", "వచనము"], "makutam": None,
    },
    "శ్రీమదాంధ్ర వాల్మీకి రామాయణము (Bhāskara Rāmāyaṇamu)": {
        "authors": ["భాస్కరుడు (Bhāskara) & colleagues"], "period": "c. 13th–14th c.", "genre": "Rāmāyaṇa / Campū-like",
        "sections": "కాండములు", "metres": ["ద్విపద", "కందము", "సీసము", "వచనము"], "makutam": None,
    },
    "శృంగార నైషధము (Śṛṅgāra Naiṣadhamu)": {
        "authors": ["శ్రీనాథుడు (Śrīnātha)"], "period": "c. 15th c.", "genre": "Kāvya (Śṛṅgāra)", "sections": "ఆశ్వాసములు (7)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "సీసము"], "makutam": None,
    },
    "కాశీఖండము (Kāśīkhaṇḍamu)": {
        "authors": ["శ్రీనాథుడు (Śrīnātha)"], "period": "c. 15th c.", "genre": "Purāṇa translation / Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "భీమఖండము (Bhīmakhaṇḍamu)": {
        "authors": ["శ్రీనాథుడు (Śrīnātha)"], "period": "c. 15th c.", "genre": "Sthalapurāṇa / Kāvya", "sections": "ఆశ్వాసములు (6)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "మనుచరిత్రము (Manucaritramu / Svārōciṣa Sambhavamu)": {
        "authors": ["అల్లసాని పెద్దన (Allasani Peddana)"], "period": "c. 16th c.", "genre": "Prabandha", "sections": "ఆశ్వాసములు (6)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "ఆముక్తమాల్యద (Āmuktamālyada)": {
        "authors": ["శ్రీకృష్ణదేవరాయలు (Kṛṣṇadēvarāya)"], "period": "c. 16th c.", "genre": "Prabandha", "sections": "ఆశ్వాసములు (6)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "పారిజాతాపహరణము (Pārijātāpaharaṇamu)": {
        "authors": ["నంది తిమ్మన (Nandi Timmana)"], "period": "c. 16th c.", "genre": "Prabandha", "sections": "ఆశ్వాసములు (5)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "వసుచరిత్రము (Vasucaritramu)": {
        "authors": ["రామరాజభూషణుడు / భట్టుమూర్తి (Rāmarājabhūṣaṇuḍu)"], "period": "c. 16th c.", "genre": "Prabandha (Śleṣa-heavy)", "sections": "ఆశ్వాసములు (6)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "కళాపూర్ణోదయము (Kaḷāpūrṇōdayamu)": {
        "authors": ["పింగళి సూరన (Piṅgaḷi Sūrana)"], "period": "c. 16th c.", "genre": "Prabandha / Fiction", "sections": "ఆశ్వాసములు (8)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "ప్రభావతీ ప్రద్యుమ్నము (Prabhāvatī Pradyumnamu)": {
        "authors": ["పింగళి సూరన (Piṅgaḷi Sūrana)"], "period": "c. 16th c.", "genre": "Prabandha", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "రాఘవపాండవీయము (Rāghavapāṇḍavīyamu)": {
        "authors": ["పింగళి సూరన (Piṅgaḷi Sūrana)"], "period": "c. 16th c.", "genre": "Dvyarthi Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము"], "makutam": None,
    },
    "పాండురంగ మాహాత్మ్యము (Pāṇḍuraṅga Māhātmyamu)": {
        "authors": ["తెనాలి రామకృష్ణుడు (Tenāli Rāmakṛṣṇa)"], "period": "c. 16th c.", "genre": "Prabandha / Sthalapurāṇa", "sections": "ఆశ్వాసములు (5)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "శ్రీకాళహస్తి మాహాత్మ్యము (Śrīkāḷahasti Māhātmyamu)": {
        "authors": ["ధూర్జటి (Dhūrjaṭi)"], "period": "c. 16th c.", "genre": "Prabandha / Sthalapurāṇa", "sections": "ఆశ్వాసములు (4)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "ఆటవెలది", "తేటగీతి", "సీసము"], "makutam": None,
    },
    "శ్రీకాళహస్తీశ్వర శతకము (Śrīkāḷahastīśvara Śatakamu)": {
        "authors": ["ధూర్జటి (Dhūrjaṭi)"], "period": "c. 16th c.", "genre": "Śataka (Bhakti / Vairāgya)", "sections": "శతకము",
        "metres": ["మత్తేభము", "శార్దూలము"], "makutam": "శ్రీకాళహస్తీశ్వరా!",
    },
    "వేమన పద్యములు (Vēmana Śatakamu)": {
        "authors": ["వేమన (Vēmana) — attribution and date disputed (14th–17th c.)"], "period": "c. 14th–17th c. (disputed)", "genre": "Śataka (Nīti / Vairāgya)",
        "sections": "శతకము", "metres": ["ఆటవెలది"], "makutam": "విశ్వదాభిరామ వినుర వేమ!",
    },
    "సుమతీ శతకము (Sumati Śatakamu)": {
        "authors": ["బద్దెన (Baddena) — attribution traditional"], "period": "c. 13th–14th c. (traditional; disputed)", "genre": "Śataka (Nīti)",
        "sections": "శతకము", "metres": ["కందము"], "makutam": "సుమతీ!",
    },
    "దాశరథీ శతకము (Dāśarathī Śatakamu)": {
        "authors": ["కంచర్ల గోపన్న / భక్త రామదాసు (Kancharla Gopanna)"], "period": "c. 17th c.", "genre": "Śataka (Bhakti)",
        "sections": "శతకము", "metres": ["కందము", "మత్తేభము", "శార్దూలము", "ఉత్పలమాల", "చంపకమాల"], "makutam": "దాశరథీ! కరుణాపయోనిధీ!",
    },
    "నృసింహ శతకము (Nṛsiṃha Śatakamu)": {
        "authors": ["శేషప్ప కవి (Śēṣappa Kavi)"], "period": "c. 17th c.", "genre": "Śataka (Bhakti)",
        "sections": "శతకము", "metres": ["చంపకమాల", "ఉత్పలమాల", "శార్దూలము", "మత్తేభము"], "makutam": "భూషణ వికాస! శ్రీధర్మపుర నివాస! దుష్టసంహార! నరసింహ! దురితదూర!",
    },
    "కృష్ణ శతకము (Kṛṣṇa Śatakamu)": {
        "authors": ["నృసింహకవి (Nṛsiṃha Kavi)"], "period": "c. 17th–18th c.", "genre": "Śataka (Bhakti)",
        "sections": "శతకము", "metres": ["చంపకమాల", "ఉత్పలమాల"], "makutam": "కృష్ణా! నీ పాదపద్మములే కొలుతున్!",
    },
    "భాస్కర శతకము (Bhāskara Śatakamu)": {
        "authors": ["మారద వెంకయ్య (Māraḍa Veṅkayya) — traditional"], "period": "c. 14th–17th c. (uncertain)", "genre": "Śataka (Nīti)",
        "sections": "శతకము", "metres": ["ఉత్పలమాల", "చంపకమాల"], "makutam": "భాస్కరా!",
    },
    "నీతిశాస్త్ర ముక్తావళి (Nītiśāstra Muktāvaḷi)": {
        "authors": ["బద్దెన (Baddena)"], "period": "c. 13th c.", "genre": "Nīti", "sections": "శతకము", "metres": ["కందము"], "makutam": None,
    },
    "బసవపురాణము (Basavapurāṇamu)": {
        "authors": ["పాల్కురికి సోమనాథుడు (Pālkuriki Sōmanātha)"], "period": "c. 13th c.", "genre": "Purāṇa / Dvipada Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ద్విపద"], "makutam": None,
    },
    "పండితారాధ్య చరిత్ర (Paṇḍitārādhya Caritra)": {
        "authors": ["పాల్కురికి సోమనాథుడు (Pālkuriki Sōmanātha)"], "period": "c. 13th c.", "genre": "Caritra / Dvipada Kāvya", "sections": "పర్వములు",
        "metres": ["ద్విపద"], "makutam": None,
    },
    "కుమార సంభవము (Kumāra Sambhavamu)": {
        "authors": ["నన్నెచోడుడు (Nannechōḍa)"], "period": "c. 12th c. (disputed)", "genre": "Kāvya (Śaiva)", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "కందము", "సీసము", "ఆటవెలది"], "makutam": None,
    },
    "హరివంశము (Harivaṃśamu)": {
        "authors": ["ఎఱ్ఱన (Errana)"], "period": "c. 14th c.", "genre": "Purāṇa / Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "సీసము", "వచనము"], "makutam": None,
    },
    "నృసింహపురాణము (Nṛsiṃha Purāṇamu)": {
        "authors": ["ఎఱ్ఱన (Errana)"], "period": "c. 14th c.", "genre": "Purāṇa / Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "సీసము", "వచనము"], "makutam": None,
    },
    "నవనాథ చరిత్ర (Navanātha Caritra)": {
        "authors": ["గౌరన (Gaurana)"], "period": "c. 15th c.", "genre": "Caritra / Dvipada Kāvya", "sections": "ఆశ్వాసములు",
        "metres": ["ద్విపద"], "makutam": None,
    },
    "యయాతి చరిత్ర (Yayāti Caritra)": {
        "authors": ["పొన్నగంటి తెలగనార్యుడు (Ponnaganti Telaganārya)"], "period": "c. 16th–17th c.", "genre": "Prabandha", "sections": "ఆశ్వాసములు",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము"], "makutam": None,
    },
    "రాధికా సాంత్వనము (Rādhikā Sāntvanamu)": {
        "authors": ["ముద్దుపళని (Muddupaḷani)"], "period": "c. 18th c.", "genre": "Śṛṅgāra Prabandha", "sections": "ఆశ్వాసములు (2)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "కందము", "సీసము", "ఆటవెలది", "తేటగీతి"], "makutam": None,
    },
    "రఘునాథ రామాయణము (Raghunātha Rāmāyaṇamu)": {
        "authors": ["రఘునాథనాయకుడు (Raghunātha Nāyaka) & court poets"], "period": "c. 17th c.", "genre": "Rāmāyaṇa / Kāvya", "sections": "కాండములు",
        "metres": ["ద్విపద", "కందము", "సీసము"], "makutam": None,
    },
    "అన్నమయ్య సంకీర్తనలు (Annamayya Saṅkīrtanalu)": {
        "authors": ["తాళ్లపాక అన్నమాచార్యుడు (Tāḷḷapāka Annamācārya)"], "period": "c. 15th c.", "genre": "Padakavitā / Kīrtana", "sections": "పల్లవి–చరణములు",
        "metres": ["కీర్తన (rāga-tāḷa based)"], "makutam": "వేంకటేశా / శ్రీవేంకటేశ్వరా",
    },
    "క్షేత్రయ్య పదములు (Kṣētrayya Padamulu)": {
        "authors": ["క్షేత్రయ్య (Kṣētrayya)"], "period": "c. 17th c.", "genre": "Pada (Śṛṅgāra)", "sections": "పదములు",
        "metres": ["పదము (rāga-tāḷa based)"], "makutam": "మువ్వ గోపాలా",
    },
    "భక్త రామదాసు కీర్తనలు (Rāmadāsu Kīrtanalu)": {
        "authors": ["కంచర్ల గోపన్న (Kancherla Gopanna)"], "period": "c. 17th c.", "genre": "Kīrtana", "sections": "కీర్తనలు",
        "metres": ["కీర్తన (rāga-tāḷa based)"], "makutam": "రామదాసు",
    },
    "త్యాగరాజ కృతులు (Tyāgarāja Kṛtulu)": {
        "authors": ["త్యాగరాజు (Tyāgarāja)"], "period": "c. 18th–19th c.", "genre": "Kṛti", "sections": "కృతులు",
        "metres": ["కృతి (rāga-tāḷa based)"], "makutam": "త్యాగరాజ",
    },
    "ఆంధ్ర శబ్దచింతామణి (Āndhra Śabdacintāmaṇi)": {
        "authors": ["నన్నయ (Nannaya) — traditional attribution"], "period": "c. 11th c. (traditional)", "genre": "Vyākaraṇa (Sanskrit sūtras on Telugu)", "sections": "ఆశ్వాసములు (5)",
        "metres": ["సూత్రము", "కారికా"], "makutam": None,
    },
    "అప్పకవీయము (Appakavīyamu)": {
        "authors": ["కాకునూరి అప్పకవి (Kākunūri Appakavi)"], "period": "c. 17th c.", "genre": "Lakṣaṇa grantha (chandassu/vyākaraṇa)", "sections": "ఆశ్వాసములు (4)",
        "metres": ["ఉత్పలమాల", "చంపకమాల", "శార్దూలము", "మత్తేభము", "కందము", "సీసము"], "makutam": None,
    },
    "బాలవ్యాకరణము (Bālavyākaraṇamu)": {
        "authors": ["పరవస్తు చిన్నయసూరి (Paravastu Cinnayasūri)"], "period": "c. 19th c. (1855)", "genre": "Vyākaraṇa", "sections": "సంజ్ఞా, సంధి, అజంత, హలంత, క్రియా ప్రకరణములు",
        "metres": ["సూత్రము"], "makutam": None,
    },
    "నీతి చంద్రిక (Nīti Candrika)": {
        "authors": ["పరవస్తు చిన్నయసూరి (Paravastu Cinnayasūri)"], "period": "c. 19th c.", "genre": "Prose (Pañcatantra adaptation)", "sections": "మిత్రలాభము, మిత్రభేదము",
        "metres": ["వచనము"], "makutam": None,
    },
}

CLASSICAL_AUTHOR_PERIODS: Dict[str, str] = {
    "నన్నయ": "11th c.", "నన్నెచోడుడు": "12th c.", "పాల్కురికి సోమన": "13th c.", "తిక్కన": "13th c.", "గోన బుద్ధారెడ్డి": "13th c.", "బద్దెన": "13th c.",
    "ఎఱ్ఱన": "14th c.", "భాస్కర": "13th–14th c.", "శ్రీనాథ": "15th c.", "పోతన": "15th c.", "అన్నమయ్య": "15th c.", "గౌరన": "15th c.",
    "అల్లసాని పెద్దన": "16th c.", "కృష్ణదేవరాయలు": "16th c.", "నంది తిమ్మన": "16th c.", "ధూర్జటి": "16th c.", "రామరాజభూషణుడు": "16th c.", "పింగళి సూరన": "16th c.", "తెనాలి రామకృష్ణ": "16th c.", "మొల్ల": "16th c.",
    "కంచర్ల గోపన్న": "17th c.", "క్షేత్రయ్య": "17th c.", "అప్పకవి": "17th c.", "శేషప్ప": "17th c.", "రఘునాథనాయకుడు": "17th c.", "వేమన": "disputed (14th–17th c.)",
    "ముద్దుపళని": "18th c.", "త్యాగరాజ": "18th–19th c.", "చిన్నయసూరి": "19th c.",
}

# ---------------------------------------------------------------------------
# 12. Glossary Seed Meanings (Classical Telugu Scholarly Glosses)
# ---------------------------------------------------------------------------

GLOSSARY_SEEDS: Dict[str, str] = {
    "శ్రీ": "auspiciousness, prosperity, Goddess Lakṣmī",
    "వాణి": "speech, eloquence, Goddess Sarasvatī",
    "గిరిజ": "daughter of the mountain, Goddess Pārvatī",
    "ధర్మము": "righteousness, moral law, duty",
    "సత్యము": "truth, reality",
    "పుణ్యము": "merit, virtue, sacredness",
    "పాపము": "sin, demerit",
    "రాజు": "king, ruler, monarch",
    "కవి": "poet, sage, seer",
    "కావ్యము": "poetic composition, classical literary work",
    "పద్యము": "verse, metrical stanza",
    "లోకము": "world, universe, people",
    "మనసు": "mind, heart, inner faculty",
    "హృదయము": "heart, core, inner self",
    "భక్తి": "devotion, reverence",
    "జ్ఞానము": "knowledge, wisdom",
    "విద్య": "learning, education, sacred lore",
    "ధనము": "wealth, treasure",
    "కలిమి": "prosperity, wealth (classical dēśya)",
    "లేమి": "poverty, want, lack (classical dēśya)",
    "నెయ్యము": "friendship, affection (classical dēśya)",
    "చెలిమి": "companionship, friendship",
    "సుమతి": "O wise one / good-minded person (makuṭam)",
    "వేమ": "O Vemana (makuṭam of Vemana Śatakam)",
    "విశ్వదాభిరామ": "beloved of the giver of all / Viśvadābhirāma",
    "కాళహస్తీశ్వర": "Lord of Śrīkāḷahasti (Śiva)",
    "హరి": "Lord Viṣṇu / Kṛṣṇa",
    "హరుడు": "Lord Śiva",
    "నారాయణుడు": "Lord Nārāyaṇa (Viṣṇu)",
    "రాముడు": "Lord Rāma",
    "కృష్ణుడు": "Lord Kṛṣṇa",
    "అర్జునుడు": "Arjuna, Pāṇḍava hero",
    "తెలుగు": "the Telugu language and people",
    "తెనుగు": "Telugu (classical form)",
    "మాట": "word, speech, utterance",
    "పాట": "song, lyric",
    "నీరు": "water",
    "కొండ": "hill, mountain",
    "చెట్టు": "tree",
    "పూవు": "flower, blossom",
    "కన్ను": "eye",
    "వెన్నెల": "moonlight",
    "సూర్యుడు": "the sun",
    "చంద్రుడు": "the moon",
    "గురువు": "preceptor, spiritual teacher; long syllable (two mātrās) in prosody",
    "మిత్రుడు": "friend, ally",
    "శత్రువు": "enemy, adversary",
    "దానము": "charity, gift, generosity",
    "దయ": "compassion, mercy",
    "కరుణ": "grace, pity, tenderness",
    "శాంతి": "peace, tranquility",
    "కీర్తి": "fame, renown, glory",
    "యుద్ధము": "battle, war",
    "వీరుడు": "hero, warrior",
    "మంచి": "good, virtuous, fine",
    "చెడ్డ": "bad, wicked, harmful",
    "పెద్ద": "great, elder, large",
    "చిన్న": "small, young",
    "తల్లి": "mother",
    "తండ్రి": "father",
    "ఇల్లు": "house, home",
    "ఊరు": "village, town",
    "వలె": "like, similar to (simile marker)",
    "కొఱకు": "for the sake of (archaic postposition)",
    "మఱియు": "and, moreover (archaic conjunction)",
    "ఎఱుగు": "to know, recognize (archaic verb)",
    # Poetics & prosody
    "ఛందస్సు": "prosody, metrical science",
    "వృత్తము": "syllabic metre with fixed gaṇa pattern",
    "జాతి": "mātrā/gaṇa-based metre; also caste/kind",
    "గణము": "metrical foot; group",
    "యతి": "caesural alliteration (matching of letters at a fixed position in a line); also ascetic",
    "ప్రాసము": "second-letter rhyme in each pāda",
    "ప్రాసయతి": "yati satisfied by prāsa-matching letters",
    "లఘువు": "short syllable (one mātrā)",
    "పాదము": "foot, quarter of a verse; line of a stanza",
    "మకుటము": "refrain / signature line at the end of śataka verses; crown",
    "శతకము": "century of verses (a poem of ~100 stanzas) sharing a makuṭa",
    "ప్రబంధము": "elaborate narrative poem with descriptions, typical of the 16th c.",
    "చంపూకావ్యము": "mixed verse-and-prose composition",
    "ద్విపద": "couplet metre of narrative folk-epic poetry",
    "ఆశ్వాసము": "canto / chapter of a prabandha or kāvya",
    "పర్వము": "book of the Mahābhārata; major section",
    "కాండము": "book of the Rāmāyaṇa; major section",
    "స్కంధము": "major division of the Bhāgavata",
    "అలంకారము": "figure of speech; ornament",
    "ఉపమ": "simile",
    "రూపకము": "metaphor; also drama",
    "ఉత్ప్రేక్ష": "poetic fancy",
    "శ్లేష": "pun / double entendre",
    "యమకము": "rhyming repetition with different meanings",
    "అనుప్రాసము": "alliteration",
    "అతిశయోక్తి": "hyperbole",
    "స్వభావోక్తి": "natural description",
    "రసము": "aesthetic flavour (sentiment) in poetics; also juice, taste",
    "భావము": "emotion, feeling; meaning",
    "ధ్వని": "suggested sense (suggestion)",
    "వ్యంజన": "suggestive power of words; consonant",
    "లక్షణ": "secondary (figurative) meaning; characteristic",
    "అభిధ": "primary (denotative) meaning",
    "వస్తువు": "theme, subject matter",
    "నాయకుడు": "hero (nāyaka)",
    "నాయిక": "heroine (nāyikā)",
    "ప్రతినాయకుడు": "antagonist (prati-nāyaka)",
    "అవధానము": "feat of concentrated poetic composition (aṣṭāvadhānam, śatāvadhānam)",
    "సమస్యాపూరణము": "completing a verse from a given last line",
    "దత్తపది": "composing a verse using given words",
    # Grammar
    "సంధి": "euphonic combination of sounds (sandhi)",
    "సమాసము": "compound",
    "విభక్తి": "case ending",
    "ప్రత్యయము": "suffix",
    "ధాతువు": "verbal root",
    "క్రియ": "verb; action",
    "కృదంతము": "verbal derivative (participle / verbal noun)",
    "తద్ధితము": "nominal derivative",
    "అవ్యయము": "indeclinable",
    "ఉపసర్గ": "prefix",
    "సర్వనామము": "pronoun",
    "విశేషణము": "adjective",
    "నామవాచకము": "noun",
    "లింగము": "gender",
    "వచనము": "number (singular/plural); prose",
    "కర్త": "agent, subject",
    "కర్మ": "object; action; karma",
    "కరణము": "instrument",
    "సంప్రదానము": "recipient (dative role)",
    "అపాదానము": "source (ablative role)",
    "అధికరణము": "locus (locative role)",
    "ద్రుతము": "nasal (druta); sound ending in న్ at word end",
    "శకటరేఫ": "the letter ఱ (ṟ), archaic hard rhotic",
    "అరసున్న": "candrabindu; half anusvāra (ఁ)",
    "సున్న": "anusvāra (ం), the zero-like nasal sign",
    "విసర్గ": "visarga (ః), final aspirate",
    "హల్లు": "consonant",
    "అచ్చు": "vowel",
    "గుణింతము": "consonant-vowel combination table (kāgunita)",
    "ఒత్తు": "subscript consonant (conjunct form)",
    "దీర్ఘము": "long vowel sign",
    "హ్రస్వము": "short vowel",
    "తత్సమము": "word borrowed unchanged from Sanskrit",
    "తద్భవము": "word derived with sound-changes from Sanskrit/Prakrit",
    "దేశ్యము": "native Telugu (Dravidian) word",
    "అన్యదేశ్యము": "loanword from another language",
    "గ్రామ్యము": "colloquial / vernacular form",
    "వ్యావహారికము": "spoken / modern standard (vyāvahārika) language",
    "గ్రాంథికము": "literary / classical (grāndhika) language",
    "శిష్టవ్యావహారికము": "refined (standard) spoken Telugu",
    # Courtly / social
    "ఆస్థానము": "royal court",
    "కొలువు": "court assembly; service",
    "ప్రభువు": "lord, master",
    "మంత్రి": "minister, counsellor",
    "సేనాని": "commander of the army",
    "భటుడు": "soldier, servant",
    "దూత": "messenger, envoy",
    "చారుడు": "spy, envoy",
    "సామంతుడు": "feudatory",
    "చక్రవర్తి": "emperor",
    "రాణి": "queen",
    "అంతఃపురము": "inner palace (women's quarters)",
    "పట్టాభిషేకము": "coronation",
    "కప్పము": "tribute",
    "శిస్తు": "land tax",
    "సుంకము": "customs duty, toll",
    "ఇనాము": "rent-free grant of land",
    "అగ్రహారము": "village granted to Brahmins",
    "దేవాలయము": "temple",
    "గోపురము": "temple gateway tower",
    "మఠము": "monastic institution",
    "శాసనము": "inscription; edict",
    "తామ్రశాసనము": "copper-plate grant",
    # Philosophy & religion
    "ఆత్మ": "self, soul",
    "జీవుడు": "individual soul",
    "పరమాత్మ": "supreme self",
    "బ్రహ్మము": "the absolute (Brahman)",
    "మాయ": "illusion; divine power",
    "సంసారము": "cycle of birth and death; worldly life",
    "మోక్షము": "liberation",
    "ముక్తి": "liberation, release",
    "వైరాగ్యము": "dispassion, renunciation",
    "తపస్సు": "austerity, penance",
    "యోగము": "union; discipline",
    "ధ్యానము": "meditation",
    "యజ్ఞము": "sacrifice, ritual offering",
    "హోమము": "fire oblation",
    "వ్రతము": "religious vow, observance",
    "నోము": "vow (women's folk ritual)",
    "తీర్థము": "sacred water; pilgrimage place",
    "క్షేత్రము": "sacred place; field",
    "అవతారము": "incarnation; descent (esp. Viṣṇu's Daśāvatāra)",
    "శరణాగతి": "taking refuge in the Lord",
    "కర్మము": "action; ritual; destiny",
    "పునర్జన్మ": "rebirth",
    "స్వర్గము": "heaven",
    "నరకము": "hell",
    "వైకుంఠము": "Viṣṇu's abode",
    "కైలాసము": "Śiva's abode",
    # Nature / geography
    "సముద్రము": "ocean",
    "సంద్రము": "ocean (tadbhava)",
    "నది": "river",
    "ఏరు": "stream, river",
    "చెరువు": "tank, pond",
    "బావి": "well",
    "అడవి": "forest",
    "వనము": "grove, forest",
    "ఆకసము": "sky (tadbhava)",
    "నింగి": "sky (classical dēśya)",
    "నేల": "ground, earth",
    "భూమి": "earth, land",
    "పుడమి": "earth (classical)",
    "ఎండ": "sunshine, heat",
    "వాన": "rain",
    "మబ్బు": "cloud",
    "గాలి": "wind, air",
    "మెరుపు": "lightning",
    "ఉరుము": "thunder",
    "మంచు": "dew, frost",
    "చీకటి": "darkness",
    "వెలుగు": "light",
    "నెల": "moon; month",
    "చుక్క": "star; drop; dot",
    "పగలు": "daytime",
    "రేయి": "night",
    "సంజ": "twilight (tadbhava of saṃdhyā)",
    "ఉదయము": "sunrise, morning",
    # Body & beauty
    "ముఖము": "face",
    "మొగము": "face (tadbhava)",
    "కనులు": "eyes",
    "చూపు": "gaze, sight",
    "కటాక్షము": "sidelong glance; favour",
    "నవ్వు": "smile, laugh",
    "పెదవి": "lip",
    "కురులు": "hair, tresses",
    "చెలువము": "beauty, grace",
    "సొగసు": "charm, elegance",
    "ఒయ్యారము": "coquettish gait or grace",
    "హొయలు": "graceful movements",
    "మేను": "body",
    "తనువు": "body",
    "దేహము": "body",
    "చెయ్యి": "hand",
    "కాలు": "foot, leg",
    "గుండె": "heart, chest",
    # Emotion / character
    "ప్రేమ": "love",
    "వలపు": "passion, love",
    "అనురాగము": "affection",
    "విరహము": "separation (of lovers)",
    "కోపము": "anger",
    "రోషము": "indignation, spirit",
    "భయము": "fear",
    "సిగ్గు": "shyness, shame",
    "గర్వము": "pride",
    "అసూయ": "jealousy",
    "ఆశ": "hope, desire",
    "దుఃఖము": "sorrow",
    "శోకము": "grief",
    "సంతోషము": "joy",
    "ఆనందము": "bliss, delight",
    "వేడుక": "delight, festivity",
    "ధైర్యము": "courage",
    "శౌర్యము": "valour",
    "పరాక్రమము": "prowess",
    "పౌరుషము": "manliness, valour",
    "త్యాగము": "sacrifice, renunciation",
    "సహనము": "patience, forbearance",
    "ఓర్పు": "endurance, patience",
    "క్షమ": "forgiveness",
    "కృతజ్ఞత": "gratitude",
    "విధేయత": "obedience, loyalty",
    # Social / material
    "వర్తకుడు": "merchant",
    "రైతు": "farmer",
    "కంసాలి": "goldsmith",
    "కుమ్మరి": "potter",
    "చాకలి": "washerman",
    "మంగలి": "barber",
    "వడ్రంగి": "carpenter",
    "సాలె": "weaver",
    "జాలరి": "fisherman",
    "గొల్ల": "cowherd",
    "బ్రాహ్మణుడు": "Brahmin",
    "క్షత్రియుడు": "warrior / ruler class",
    "వైశ్యుడు": "merchant class",
    "శూద్రుడు": "labouring class",
    "రత్నము": "gem, jewel",
    "ముత్యము": "pearl",
    "పగడము": "coral",
    "వజ్రము": "diamond",
    "కెంపు": "ruby",
    "మరకతము": "emerald",
    "బంగారము": "gold",
    "వెండి": "silver",
    "ఇనుము": "iron",
    "రాగి": "copper; finger millet",
    "పట్టు": "silk; grip",
    "చీర": "sari",
    "ధోవతి": "dhoti",
    "గుడ్డ": "cloth",
    "రథము": "chariot",
    "గుఱ్ఱము": "horse (classical spelling)",
    "ఏనుగు": "elephant",
    "ఒంటె": "camel",
    "అశ్వము": "horse (tatsama)",
    "గజము": "elephant (tatsama)",
    "సింహము": "lion",
    "పులి": "tiger",
    "జింక": "deer",
    "హంస": "swan; goose",
    "చిలుక": "parrot",
    "కోకిల": "cuckoo (koel)",
    "నెమలి": "peacock",
    "తుమ్మెద": "bee",
    "పాము": "snake",
    "చేప": "fish",
    "ఆవు": "cow",
    "కమలము": "lotus",
    "కలువ": "water lily",
    "తామర": "lotus (native)",
    "మల్లె": "jasmine",
    "జాజి": "jasmine (Jasminum grandiflorum)",
    "సంపెంగ": "champak (Magnolia champaca)",
    "తులసి": "holy basil",
    "మామిడి": "mango",
    "కొబ్బరి": "coconut",
    "అరటి": "banana",
    "వరి": "rice (paddy)",
    # Epic / Purāṇic & literary tradition terms
    "అక్షౌహిణి": "a vast military division (21,870 chariots etc.)",
    "అస్త్రము": "missile weapon released by mantra",
    "శస్త్రము": "hand-held weapon",
    "వరము": "boon",
    "శాపము": "curse",
    "స్వయంవరము": "bride's choice of husband",
    "అశ్వమేధము": "horse sacrifice",
    "రాజసూయము": "imperial consecration sacrifice",
    "అజ్ఞాతవాసము": "incognito exile",
    "వనవాసము": "forest exile",
    "ధర్మసూక్ష్మము": "subtle point of dharma",
    "పురుషార్థము": "goal of human life (dharma, artha, kāma, mokṣa)",
    "అర్థము": "wealth; meaning; purpose",
    "కామము": "desire; love",
    "చతుర్విధ పురుషార్థములు": "the four goals of life",
    "షడ్గుణములు": "six policies / qualities of statecraft",
    "సప్తాంగములు": "seven limbs of the state",
    "అష్టదిక్పాలకులు": "guardians of the eight directions",
    "నవరత్నములు": "nine gems; nine court poets",
    "అష్టదిగ్గజములు": "the eight poets in Kṛṣṇadēvarāya's court",
    "అష్టభార్యలు": "Kṛṣṇa's eight principal queens",
    "పంచకావ్యములు": "five great Sanskrit kāvyas",
    "పంచమహాకావ్యములు": "five great Telugu prabandhas",
    "కవిత్రయము": "triad of poets: Nannaya, Tikkana, Errana",
    "ప్రబంధపరమేశ్వరుడు": "epithet of Errana (ఎఱ్ఱప్రగడ)",
    "ఆంధ్రకవితాపితామహుడు": "epithet of Allasani Peddana",
    "ఆదికవి": "first poet (Nannaya in Telugu; Vālmīki in Sanskrit)",
    "ఆంధ్రభోజుడు": "epithet of Kṛṣṇadēvarāya",
    "సాహితీసమరాంగణసార్వభౌముడు": "epithet of Kṛṣṇadēvarāya",
    "కవిసార్వభౌముడు": "epithet of Śrīnātha",
    "కవిబ్రహ్మ": "epithet of Tikkana",
    "సహజపండితుడు": "epithet of Potana",
    "వికటకవి": "jester-poet; epithet of Tenāli Rāmakṛṣṇa",
}


# ---------------------------------------------------------------------------
# Auto-Loaded Classical Knowledge Base (Mined from Chandamu: 564 Verses, 381 Meters)
# ---------------------------------------------------------------------------

import json as _json
from pathlib import Path as _Path

CHANDAMU_SANDHI_STEMS: Set[str] = set()
CHANDAMU_ORTHOGRAPHIC_VARIANTS: List[Dict[str, object]] = []


def _load_chandamu_lexicon_kb() -> None:
    kb_file = _Path(__file__).resolve().parent / "data" / "lexicon_kb.json"
    if not kb_file.exists():
        return
    try:
        lkb = _json.loads(kb_file.read_text(encoding="utf-8"))
        # Enrich etymological, orthographic, sandhi, and semantic lexicons
        TATSAMA_COMMON_STEMS.update(lkb.get("tatsama_stems", []))
        DESYA_CORE_WORDS.update(lkb.get("desya_words", []))
        CHANDAMU_SANDHI_STEMS.update(lkb.get("sandhi_stems", []))
        CHANDAMU_ORTHOGRAPHIC_VARIANTS.extend(lkb.get("orthographic_variants", []))

        for var in lkb.get("orthographic_variants", []):
            arch = str(var.get("archaic", ""))
            mod = str(var.get("modern", ""))
            cats = ", ".join(var.get("categories", []))
            if arch and arch not in ARCHAIC_LEXICON:
                ARCHAIC_LEXICON[arch] = f"{mod} ({cats})"

        pros_terms = lkb.get("prosody_terminology", [])
        if pros_terms:
            SEMANTIC_FIELDS["Prosody & Poetics (ఛందస్సు-కావ్యశాస్త్రం)"] = pros_terms[:180]
    except Exception:
        pass


_load_chandamu_lexicon_kb()


# ---------------------------------------------------------------------------
# 13. Helper Indices & Normalization Utilities
# ---------------------------------------------------------------------------

def build_alias_index() -> Dict[str, List[str]]:
    """Reverse index alias -> [entity names]. Ambiguous aliases return several entities."""
    idx: Dict[str, List[str]] = {}
    for entity, info in ENTITY_ALIASES.items():
        for alias in info["aliases"]:  # type: ignore[index]
            idx.setdefault(alias, []).append(entity)
    return idx


ALIAS_INDEX: Dict[str, List[str]] = build_alias_index()


def semantic_field_index() -> Dict[str, List[str]]:
    """Reverse index word -> [semantic fields]."""
    idx: Dict[str, List[str]] = {}
    for field, words in SEMANTIC_FIELDS.items():
        for w in words:
            idx.setdefault(w, []).append(field)
    return idx


SEMANTIC_INDEX: Dict[str, List[str]] = semantic_field_index()


def navarasa_index() -> Dict[str, List[str]]:
    """Reverse index word -> [rasa names]."""
    idx: Dict[str, List[str]] = {}
    for rasa, words in NAVARASA_LEXICON.items():
        for w in words:
            idx.setdefault(w, []).append(rasa)
    return idx


NAVARASA_INDEX: Dict[str, List[str]] = navarasa_index()


def yati_maitri(a: str, b: str) -> bool:
    """True if letters/vowels a and b belong to the same yati-maitri group (or are identical)."""
    if a == b:
        return True
    ga, gb = YATI_GROUP_INDEX.get(a), YATI_GROUP_INDEX.get(b)
    return ga is not None and ga == gb


def consonant_varga(ch: str) -> Optional[str]:
    """Return the varga name of a consonant (None for non-consonants)."""
    return CONSONANT_TO_VARGA.get(ch)


def modern_normalise(text: str) -> str:
    """Map classical-only letters to their modern equivalents (ఱ→ర, ఴ→ళ, ౘ→చ, ౙ→జ, ఁ→ం)."""
    return "".join(MODERN_NORMALISATION.get(c, c) for c in text)


def collation_key(word: str) -> Tuple[int, ...]:
    """Sort key following TELUGU_COLLATION_ORDER (unknown characters sort last)."""
    return tuple(COLLATION_RANK.get(c, len(COLLATION_RANK) + ord(c)) for c in word)


if __name__ == "__main__":  # quick sanity summary
    for name, obj in sorted(globals().items()):
        if name.isupper() and hasattr(obj, "__len__") and not isinstance(obj, str):
            print(f"{name:32s} {len(obj):6d}")
