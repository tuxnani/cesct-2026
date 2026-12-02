"""Core data structures for Classical Telugu Resource Derivation."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class Akshara:
    """A single Telugu orthographic syllable (akṣara) with prosodic weight."""
    text: str
    weight: str  # 'I' (laghu, 1 mātrā) or 'U' (guru, 2 mātrās)
    matras: int  # 1 or 2
    base_consonant: str = ""
    vowel: str = ""
    is_conjunct: bool = False
    is_dvitva: bool = False
    has_sunna: bool = False
    has_visarga: bool = False
    has_arasunna: bool = False
    reason: str = ""  # Why guru/laghu

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Token:
    """A single word token with structural address and linguistic annotations."""
    address: str  # canto.verse.line.word e.g. 2.14.3.5
    global_index: int
    canto_num: int
    verse_num: int
    line_num: int
    word_num: int
    raw: str
    normalized: str
    modernized: str
    iso15919: str = ""
    iast: str = ""
    roman: str = ""
    devanagari: str = ""
    kannada: str = ""
    aksharas: List[Akshara] = field(default_factory=list)
    # Enriched by downstream modules
    lemma: str = ""
    pos: str = "NOUN"
    morph_features: Dict[str, str] = field(default_factory=dict)
    etymology: str = "desya"  # tatsama | tadbhava | desya | anyadesya
    sandhi_split: Optional[List[str]] = None
    sandhi_rule: str = ""
    sandhi_rules: List[str] = field(default_factory=list)
    cross_word_sandhi: str = ""
    sandhi_confidence: float = 0.0
    compound_split: Optional[List[str]] = None
    compound_type: str = ""
    head: int = 0
    deprel: str = "dep"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "address": self.address,
            "global_index": self.global_index,
            "canto_num": self.canto_num,
            "verse_num": self.verse_num,
            "line_num": self.line_num,
            "word_num": self.word_num,
            "raw": self.raw,
            "normalized": self.normalized,
            "modernized": self.modernized,
            "iso15919": self.iso15919,
            "iast": self.iast,
            "roman": self.roman,
            "devanagari": self.devanagari,
            "kannada": self.kannada,
            "akshara_count": len(self.aksharas),
            "weights": "".join(a.weight for a in self.aksharas),
            "lemma": self.lemma,
            "pos": self.pos,
            "morph_features": self.morph_features,
            "etymology": self.etymology,
            "sandhi_split": self.sandhi_split,
            "sandhi_rule": self.sandhi_rule,
            "sandhi_rules": self.sandhi_rules,
            "cross_word_sandhi": self.cross_word_sandhi,
            "sandhi_confidence": self.sandhi_confidence,
            "compound_split": self.compound_split,
            "compound_type": self.compound_type,
            "head": self.head,
            "deprel": self.deprel,
        }


@dataclass
class PadacchedaToken:
    """A post-Sandhi-Vicchēda (padacchēda) word/morpheme unit used for pre-concordance indexing."""
    address: str            # e.g. 1.1.1.1a or 1.1.1.2
    parent_address: str     # original orthographic token address e.g. 1.1.1.1
    global_index: int
    canto_num: int
    verse_num: int
    line_num: int
    word: str
    surface_token: str
    iso15919: str = ""
    sandhi_rule: str = ""
    was_from_split: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Line:
    """A single poetic line (pāda) or prose line."""
    address: str  # canto.verse.line
    canto_num: int
    verse_num: int
    line_num: int
    raw: str
    normalized: str
    iso15919: str = ""
    devanagari: str = ""
    kannada: str = ""
    tokens: List[Token] = field(default_factory=list)
    aksharas: List[Akshara] = field(default_factory=list)

    @property
    def weight_pattern(self) -> str:
        return "".join(a.weight for a in self.aksharas)

    @property
    def matra_count(self) -> int:
        return sum(a.matras for a in self.aksharas)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "address": self.address,
            "canto_num": self.canto_num,
            "verse_num": self.verse_num,
            "line_num": self.line_num,
            "raw": self.raw,
            "normalized": self.normalized,
            "iso15919": self.iso15919,
            "devanagari": self.devanagari,
            "kannada": self.kannada,
            "token_count": len(self.tokens),
            "akshara_count": len(self.aksharas),
            "weight_pattern": self.weight_pattern,
            "matra_count": self.matra_count,
            "aksharas": [a.to_dict() for a in self.aksharas],
        }


@dataclass
class Verse:
    """A verse (padyamu) or prose passage (vacanamu)."""
    address: str  # canto.verse
    canto_num: int
    verse_num: int
    declared_meter: str = ""  # Tag found in OCR text e.g. 'ఉ.', 'కం.', 'శా.'
    source_number: str = ""   # Original verse number if present
    lines: List[Line] = field(default_factory=list)

    @property
    def normalized_text(self) -> str:
        return "\n".join(line.normalized for line in self.lines)

    @property
    def tokens(self) -> List[Token]:
        return [tok for line in self.lines for tok in line.tokens]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "address": self.address,
            "canto_num": self.canto_num,
            "verse_num": self.verse_num,
            "declared_meter": self.declared_meter,
            "source_number": self.source_number,
            "line_count": len(self.lines),
            "token_count": len(self.tokens),
            "lines": [line.to_dict() for line in self.lines],
        }


@dataclass
class Canto:
    """A major structural division (āśvāsamu, parvamu, kāṇḍa, śatakamu, etc.)."""
    canto_num: int
    title: str
    section_type: str = "section"  # asvasamu | parvamu | kanda | adhyayamu | section
    verses: List[Verse] = field(default_factory=list)

    @property
    def tokens(self) -> List[Token]:
        return [tok for v in self.verses for tok in v.tokens]

    @property
    def lines(self) -> List[Line]:
        return [ln for v in self.verses for ln in v.lines]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "canto_num": self.canto_num,
            "title": self.title,
            "section_type": self.section_type,
            "verse_count": len(self.verses),
            "line_count": len(self.lines),
            "token_count": len(self.tokens),
        }


@dataclass
class Document:
    """Complete parsed Classical Telugu document."""
    title: str
    raw_text: str
    normalized_text: str
    cantos: List[Canto] = field(default_factory=list)
    tokens: List[Token] = field(default_factory=list)
    padaccheda_tokens: List[PadacchedaToken] = field(default_factory=list)
    verses: List[Verse] = field(default_factory=list)
    lines: List[Line] = field(default_factory=list)
    variant_spellings: List[Dict[str, Any]] = field(default_factory=list)
    ocr_cleanup_log: Dict[str, int] = field(default_factory=dict)
    sandhi_summary: Dict[str, Any] = field(default_factory=dict)
