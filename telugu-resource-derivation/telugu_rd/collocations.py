"""Module 4: Collocation and usage (n-grams, nityavākyas, PMI/LLR/t-score/Dice, co-occurrence graphs, left/right profiles, repeated verses/lines, usage examples)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from typing import Any, Dict, List, Tuple

from .models import Document


def _safe_xlogx(x: float) -> float:
    return x * math.log(x) if x > 0 else 0.0


def _llr_2x2(k11: int, k12: int, k21: int, k22: int) -> float:
    """Dunning's Log-Likelihood Ratio (G²) for a 2×2 contingency table."""
    n = k11 + k12 + k21 + k22
    if n <= 0:
        return 0.0
    row1 = k11 + k12
    row2 = k21 + k22
    col1 = k11 + k21
    col2 = k12 + k22
    ll = 2.0 * (
        _safe_xlogx(k11) + _safe_xlogx(k12) + _safe_xlogx(k21) + _safe_xlogx(k22)
        - _safe_xlogx(row1) - _safe_xlogx(row2) - _safe_xlogx(col1) - _safe_xlogx(col2)
        + _safe_xlogx(n)
    )
    return max(0.0, ll)


def get_neighbor_profile(doc: Document, word: str, top_n: int = 12) -> Dict[str, Any]:
    """Compute left and right immediate neighbor profile for a target word."""
    tokens = [t.normalized for t in doc.tokens]
    n = len(tokens) or 1
    unigram = Counter(tokens)
    target_count = unigram[word]
    left_c: Counter = Counter()
    right_c: Counter = Counter()

    for i, w in enumerate(tokens):
        if w == word:
            if i > 0:
                left_c[tokens[i - 1]] += 1
            if i + 1 < len(tokens):
                right_c[tokens[i + 1]] += 1

    def _fmt(counter: Counter) -> List[Dict[str, Any]]:
        out = []
        for nbr, cnt in counter.most_common(top_n):
            pmi = math.log2((cnt * n) / max(1, target_count * unigram[nbr]))
            out.append({"word": nbr, "count": cnt, "pmi": round(pmi, 3)})
        return out

    return {
        "word": word,
        "count": target_count,
        "left_neighbors": _fmt(left_c),
        "right_neighbors": _fmt(right_c),
    }


def compute_collocations(doc: Document, cooc_window: int = 4) -> Dict[str, Any]:
    """Run Module 4: N-grams, formulaic phrases, collocation statistics, co-occurrence graph, repeated lines, usage examples."""
    words = [t.normalized for t in doc.tokens]
    n = len(words)
    unigrams = Counter(words)

    # 1. N-grams (bigrams, trigrams, 4-grams) respecting verse boundaries
    bigrams: Counter = Counter()
    trigrams: Counter = Counter()
    fourgrams: Counter = Counter()
    phrase_verses: Dict[str, set] = defaultdict(set)

    for v in doc.verses:
        v_words = [t.normalized for t in v.tokens]
        for i in range(len(v_words) - 1):
            bg = (v_words[i], v_words[i + 1])
            bigrams[bg] += 1
            phrase_verses[" ".join(bg)].add(v.address)
        for i in range(len(v_words) - 2):
            tg = (v_words[i], v_words[i + 1], v_words[i + 2])
            trigrams[tg] += 1
            phrase_verses[" ".join(tg)].add(v.address)
        for i in range(len(v_words) - 3):
            fg = (v_words[i], v_words[i + 1], v_words[i + 2], v_words[i + 3])
            fourgrams[fg] += 1
            phrase_verses[" ".join(fg)].add(v.address)

    def _fmt_ngrams(counter: Counter, limit: int = 50) -> List[Dict[str, Any]]:
        total = sum(counter.values()) or 1
        return [
            {
                "ngram": " ".join(k),
                "count": c,
                "per_1000": round(1000.0 * c / total, 2),
                "verse_spread": len(phrase_verses[" ".join(k)]),
            }
            for k, c in counter.most_common(limit)
        ]

    # Formulaic phrases & epithets (nityavākyas): recurring multi-word phrases
    formulaic = []
    for ng_counter, length in [(fourgrams, 4), (trigrams, 3), (bigrams, 2)]:
        for k, c in ng_counter.most_common(60):
            phrase = " ".join(k)
            v_spread = len(phrase_verses[phrase])
            if c >= 2 and (v_spread >= 2 or length >= 3):
                formulaic.append({
                    "phrase": phrase,
                    "length": length,
                    "count": c,
                    "verses": sorted(phrase_verses[phrase])[:10],
                })
    formulaic.sort(key=lambda x: (-x["count"], -x["length"]))

    # 2. Collocation scores: PMI, LLR (G²), t-score, Dice
    total_bg = sum(bigrams.values()) or 1
    collocation_scores = []
    for (w1, w2), c12 in bigrams.most_common(200):
        c1 = unigrams[w1]
        c2 = unigrams[w2]
        p12 = c12 / total_bg
        p1 = c1 / max(1, n)
        p2 = c2 / max(1, n)
        expected = p1 * p2 * total_bg

        pmi = math.log2(p12 / (p1 * p2)) if (p1 > 0 and p2 > 0) else 0.0
        t_score = (c12 - expected) / math.sqrt(c12) if c12 > 0 else 0.0
        dice = (2.0 * c12) / (c1 + c2) if (c1 + c2) > 0 else 0.0
        k11 = c12
        k12 = max(0, c1 - c12)
        k21 = max(0, c2 - c12)
        k22 = max(0, total_bg - k11 - k12 - k21)
        llr = _llr_2x2(k11, k12, k21, k22)

        collocation_scores.append({
            "bigram": f"{w1} {w2}",
            "w1": w1,
            "w2": w2,
            "count": c12,
            "pmi": round(pmi, 3),
            "llr": round(llr, 3),
            "t_score": round(t_score, 3),
            "dice": round(dice, 4),
        })

    collocation_scores.sort(key=lambda x: (-x["llr"], -x["pmi"]))

    # 3. Co-occurrence matrix & word association graph
    top_vocab = [w for w, _ in unigrams.most_common(45)]
    top_set = set(top_vocab)
    pair_cooc: Counter = Counter()

    for v in doc.verses:
        vw = [t.normalized for t in v.tokens]
        for i in range(len(vw)):
            if vw[i] not in top_set:
                continue
            for j in range(i + 1, min(len(vw), i + 1 + cooc_window)):
                if vw[j] in top_set and vw[i] != vw[j]:
                    pair = tuple(sorted((vw[i], vw[j])))
                    pair_cooc[pair] += 1

    graph_nodes = [
        {"id": w, "label": w, "count": unigrams[w]}
        for w in top_vocab
        if any(w in pair for pair in pair_cooc)
    ]
    graph_edges = []
    for (u, v_w), weight in pair_cooc.most_common(80):
        pmi = math.log2((weight * max(1, n)) / max(1, unigrams[u] * unigrams[v_w]))
        graph_edges.append({
            "source": u,
            "target": v_w,
            "weight": weight,
            "pmi": round(pmi, 2),
        })

    # Compact co-occurrence matrix for top 15 words
    matrix_words = top_vocab[:15]
    cooc_matrix = {
        "words": matrix_words,
        "rows": [
            [
                unigrams[w1] if w1 == w2 else pair_cooc[tuple(sorted((w1, w2)))]
                for w2 in matrix_words
            ]
            for w1 in matrix_words
        ],
    }

    # 4. Left / Right neighbor profiles for top 25 words
    neighbor_profiles = [get_neighbor_profile(doc, w, top_n=8) for w, _ in unigrams.most_common(25)]

    # 5. Repeated verse / line detection (refrains, makuṭam, internal borrowings)
    line_exact: Dict[str, List[str]] = defaultdict(list)
    for ln in doc.lines:
        line_exact[ln.normalized].append(ln.address)

    repeated_lines: List[Dict[str, Any]] = []
    for text, addrs in line_exact.items():
        if len(addrs) >= 2:
            repeated_lines.append({
                "type": "Exact Repeat / Refrain (Makuṭam)",
                "similarity": 1.0,
                "text_a": text,
                "text_b": text,
                "addresses": addrs,
                "count": len(addrs),
            })

    # Near-duplicate line detection (pairwise up to 250 lines)
    lines_cap = doc.lines[:250]
    seen_pairs = set()
    for i in range(len(lines_cap)):
        for j in range(i + 1, len(lines_cap)):
            a, b = lines_cap[i], lines_cap[j]
            if a.normalized == b.normalized:
                continue
            if abs(len(a.normalized) - len(b.normalized)) > 15:
                continue
            sim = SequenceMatcher(None, a.normalized, b.normalized).ratio()
            if sim >= 0.68:
                key = (a.address, b.address)
                if key not in seen_pairs:
                    seen_pairs.add(key)
                    repeated_lines.append({
                        "type": "Near-Duplicate / Parallel Line",
                        "similarity": round(sim, 3),
                        "text_a": a.normalized,
                        "text_b": b.normalized,
                        "addresses": [a.address, b.address],
                        "count": 2,
                    })

    repeated_lines.sort(key=lambda x: (-x["count"], -x["similarity"]))

    # 6. Auto-extracted usage examples per frequent word
    line_lookup = {ln.address: ln.normalized for ln in doc.lines}
    usage_examples = []
    for w, cnt in unigrams.most_common(60):
        examples = []
        seen_lines = set()
        for tok in doc.tokens:
            if tok.normalized == w:
                l_addr = f"{tok.canto_num}.{tok.verse_num}.{tok.line_num}"
                if l_addr not in seen_lines:
                    seen_lines.add(l_addr)
                    examples.append({
                        "address": tok.address,
                        "line": line_lookup.get(l_addr, ""),
                    })
                    if len(examples) >= 3:
                        break
        usage_examples.append({"word": w, "count": cnt, "examples": examples})

    return {
        "bigrams": _fmt_ngrams(bigrams, 60),
        "trigrams": _fmt_ngrams(trigrams, 50),
        "fourgrams": _fmt_ngrams(fourgrams, 40),
        "formulaic_phrases": formulaic[:40],
        "collocation_scores": collocation_scores[:80],
        "cooccurrence_matrix": cooc_matrix,
        "association_graph": {"nodes": graph_nodes, "edges": graph_edges},
        "neighbor_profiles": neighbor_profiles,
        "repeated_lines": repeated_lines[:50],
        "usage_examples": usage_examples,
    }
