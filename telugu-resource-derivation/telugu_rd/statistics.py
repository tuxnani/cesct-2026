"""Module 2: Basic statistics (counts, TTR, hapax/dis, distributions, letter/syllable/conjunct frequencies, Zipf's & Heaps' laws, per-canto comparison)."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Dict, List, Tuple

from .lexicons import CONSONANTS, INDEP_VOWELS, ALL_MATRAS, VIRAMA
from .models import Canto, Document, Token, Verse


def _linear_regression(xs: List[float], ys: List[float]) -> Tuple[float, float, float]:
    """Simple OLS linear regression returning (slope, intercept, r_squared)."""
    n = len(xs)
    if n < 2:
        return 0.0, 0.0, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return 0.0, my, 0.0
    slope = sxy / sxx
    intercept = my - slope * mx
    r2 = (sxy ** 2) / (sxx * syy) if syy > 0 else 1.0
    return slope, intercept, r2


def _extract_conjuncts(text: str) -> Tuple[Counter, Counter]:
    """Extract dvitva (geminate) and samyuktākṣara (heterogeneous) consonant clusters."""
    dvitva: Counter = Counter()
    samyukta: Counter = Counter()
    n = len(text)
    i = 0
    while i < n:
        if text[i] in CONSONANTS:
            cluster = [text[i]]
            j = i + 1
            while j + 1 < n and text[j] == VIRAMA and text[j + 1] in CONSONANTS:
                cluster.append(text[j + 1])
                j += 2
            if len(cluster) >= 2:
                seq = VIRAMA.join(cluster)
                if len(set(cluster)) == 1:
                    dvitva[seq] += 1
                else:
                    samyukta[seq] += 1
                i = j
                continue
        i += 1
    return dvitva, samyukta


def _compute_sttr(words: List[str], chunk_size: int = 50) -> float:
    """Compute Standardized Type-Token Ratio across fixed-size token windows."""
    if not words:
        return 0.0
    if len(words) < chunk_size:
        return round(len(set(words)) / len(words), 4)
    ratios = []
    for start in range(0, len(words) - chunk_size + 1, chunk_size):
        chunk = words[start : start + chunk_size]
        ratios.append(len(set(chunk)) / chunk_size)
    return round(sum(ratios) / len(ratios), 4) if ratios else 0.0


def _compute_zipf(freq_counter: Counter) -> Dict[str, Any]:
    """Fit Zipf's law: f(r) ≈ C * r^(-alpha) via log-log regression."""
    ranked = freq_counter.most_common()
    if len(ranked) < 2:
        return {"alpha": 0.0, "constant": 0.0, "r_squared": 0.0, "points": []}

    xs = [math.log(rank) for rank in range(1, len(ranked) + 1)]
    ys = [math.log(cnt) for _, cnt in ranked]
    slope, intercept, r2 = _linear_regression(xs, ys)
    alpha = -slope
    constant = math.exp(intercept)

    points = []
    # Return up to 100 well-spaced points for plotting
    indices = list(range(min(len(ranked), 40)))
    if len(ranked) > 40:
        step = max(1, (len(ranked) - 40) // 60)
        indices.extend(range(40, len(ranked), step))
    for idx in sorted(set(indices)):
        rank = idx + 1
        word, obs = ranked[idx]
        pred = constant * (rank ** (-alpha))
        points.append({
            "rank": rank,
            "word": word,
            "observed": obs,
            "predicted": round(pred, 2),
        })

    return {
        "alpha": round(alpha, 4),
        "constant": round(constant, 2),
        "r_squared": round(r2, 4),
        "points": points,
    }


def _compute_heaps(words: List[str]) -> Dict[str, Any]:
    """Fit Heaps' law vocabulary growth curve: V(N) ≈ K * N^beta."""
    n_total = len(words)
    if n_total < 3:
        return {"K": 0.0, "beta": 0.0, "r_squared": 0.0, "points": []}

    step = max(1, n_total // 40)
    seen = set()
    checkpoints: List[Tuple[int, int]] = []
    for idx, w in enumerate(words, start=1):
        seen.add(w)
        if idx % step == 0 or idx == n_total:
            checkpoints.append((idx, len(seen)))

    xs = [math.log(n) for n, _ in checkpoints]
    ys = [math.log(v) for _, v in checkpoints]
    beta, intercept, r2 = _linear_regression(xs, ys)
    k_val = math.exp(intercept)

    points = [
        {
            "tokens": n,
            "observed_types": v,
            "predicted_types": round(k_val * (n ** beta), 2),
        }
        for n, v in checkpoints
    ]

    return {
        "K": round(k_val, 4),
        "beta": round(beta, 4),
        "r_squared": round(r2, 4),
        "points": points,
    }


def _section_stats(tokens: List[Token], verses: List[Verse]) -> Dict[str, Any]:
    """Compute core statistics for a set of tokens and verses."""
    words = [t.normalized for t in tokens]
    n_tokens = len(words)
    freq = Counter(words)
    n_types = len(freq)
    hapax = sum(1 for c in freq.values() if c == 1)
    dis = sum(1 for c in freq.values() if c == 2)

    all_text = " ".join(words)
    n_chars = sum(len(w) for w in words)
    n_aksharas = sum(len(t.aksharas) for t in tokens)
    n_lines = sum(len(v.lines) for v in verses)
    dvitva, samyukta = _extract_conjuncts(all_text)

    return {
        "verses": len(verses),
        "lines": n_lines,
        "tokens": n_tokens,
        "types": n_types,
        "characters": n_chars,
        "aksharas": n_aksharas,
        "ttr": round(n_types / n_tokens, 4) if n_tokens else 0.0,
        "sttr": _compute_sttr(words),
        "guiraud_r": round(n_types / math.sqrt(n_tokens), 4) if n_tokens else 0.0,
        "hapax_count": hapax,
        "hapax_ratio": round(hapax / n_types, 4) if n_types else 0.0,
        "dis_legomena_count": dis,
        "avg_word_chars": round(n_chars / n_tokens, 2) if n_tokens else 0.0,
        "avg_word_aksharas": round(n_aksharas / n_tokens, 2) if n_tokens else 0.0,
        "avg_verse_words": round(n_tokens / len(verses), 2) if verses else 0.0,
        "avg_verse_aksharas": round(n_aksharas / len(verses), 2) if verses else 0.0,
        "dvitva_count": sum(dvitva.values()),
        "samyuktakshara_count": sum(samyukta.values()),
    }


def compute_statistics(doc: Document) -> Dict[str, Any]:
    """Run Module 2: full corpus & per-canto statistical analysis."""
    words = [t.normalized for t in doc.tokens]
    freq = Counter(words)

    overview = _section_stats(doc.tokens, doc.verses)
    overview["cantos"] = len(doc.cantos)

    # Distributions
    word_len_chars = Counter(len(t.normalized) for t in doc.tokens)
    word_len_aksharas = Counter(len(t.aksharas) for t in doc.tokens)
    verse_len_words = Counter(len(v.tokens) for v in doc.verses)
    verse_len_aksharas = Counter(sum(len(ln.aksharas) for ln in v.lines) for v in doc.verses)
    verse_len_lines = Counter(len(v.lines) for v in doc.verses)

    # Letter, syllable, and conjunct frequency tables
    vowel_freq: Counter = Counter()
    cons_freq: Counter = Counter()
    matra_freq: Counter = Counter()
    akshara_freq: Counter = Counter()

    for tok in doc.tokens:
        for ch in tok.normalized:
            if ch in INDEP_VOWELS:
                vowel_freq[ch] += 1
            elif ch in CONSONANTS:
                cons_freq[ch] += 1
            elif ch in ALL_MATRAS:
                matra_freq[ch] += 1
        for ak in tok.aksharas:
            akshara_freq[ak.text] += 1

    dvitva_freq, samyukta_freq = _extract_conjuncts(" ".join(words))

    def _to_freq_table(counter: Counter, limit: int = 50) -> List[Dict[str, Any]]:
        total = sum(counter.values()) or 1
        return [
            {"item": k, "count": v, "pct": round(100.0 * v / total, 2)}
            for k, v in counter.most_common(limit)
        ]

    # Zipf's law & Heaps' law
    zipf = _compute_zipf(freq)
    heaps = _compute_heaps(words)

    # Per-canto comparison
    per_canto = []
    for canto in doc.cantos:
        c_stats = _section_stats(canto.tokens, canto.verses)
        c_stats["canto_num"] = canto.canto_num
        c_stats["title"] = canto.title
        per_canto.append(c_stats)

    return {
        "overview": overview,
        "distributions": {
            "word_length_chars": sorted(word_len_chars.items()),
            "word_length_aksharas": sorted(word_len_aksharas.items()),
            "verse_length_words": sorted(verse_len_words.items()),
            "verse_length_aksharas": sorted(verse_len_aksharas.items()),
            "verse_length_lines": sorted(verse_len_lines.items()),
        },
        "frequency_tables": {
            "vowels": _to_freq_table(vowel_freq, 30),
            "consonants": _to_freq_table(cons_freq, 45),
            "vowel_signs": _to_freq_table(matra_freq, 25),
            "aksharas": _to_freq_table(akshara_freq, 60),
            "dvitva": _to_freq_table(dvitva_freq, 40),
            "samyuktakshara": _to_freq_table(samyukta_freq, 40),
        },
        "zipf": zipf,
        "heaps": heaps,
        "per_canto": per_canto,
    }
