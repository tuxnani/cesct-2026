"""Module 3: Lexical resources (frequency lists, KWIC concordance, index verborum, reverse index, lemma skeleton, hapax/rare, attestations, dispersion)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

from .lexicons import COLLATION_RANK
from .models import Document, Token


def telugu_sort_key(word: str) -> Tuple[int, ...]:
    """Return a Classical Telugu alphabetical collation sort key."""
    return tuple(COLLATION_RANK.get(ch, 1000 + ord(ch)) for ch in word)


def build_kwic(
    doc: Document,
    query: str,
    window: int = 4,
    limit: int = 100,
    use_padaccheda: bool = True,
) -> List[Dict[str, Any]]:
    """Build Key Word In Context (KWIC) concordance lines.

    When `use_padaccheda=True` (default), concordances are generated over the
    Sandhi-Vicchēda (padacchēda) token stream so morphemes inside long prabandha
    compounds (e.g. `అంభోజ`, `ప్రాభవ`, `ఉద్దాము`) are cleanly indexed alongside
    their original surface token.
    """
    q = query.strip()
    if not q:
        return []
    q_low = q.lower()
    results: List[Dict[str, Any]] = []

    if use_padaccheda and doc.padaccheda_tokens:
        ptoks = doc.padaccheda_tokens
        n = len(ptoks)
        for idx, pt in enumerate(ptoks):
            if (
                pt.word == q
                or pt.surface_token == q
                or pt.iso15919.lower() == q_low
                or q in pt.word
            ):
                left = " ".join(p.word for p in ptoks[max(0, idx - window) : idx])
                right = " ".join(p.word for p in ptoks[idx + 1 : min(n, idx + 1 + window)])
                results.append({
                    "address": pt.address,
                    "parent_address": pt.parent_address,
                    "global_index": pt.global_index,
                    "left": left,
                    "keyword": pt.word,
                    "right": right,
                    "surface_token": pt.surface_token,
                    "was_from_split": pt.was_from_split,
                    "sandhi_rule": pt.sandhi_rule,
                    "iso15919": pt.iso15919,
                    "canto_num": pt.canto_num,
                })
                if len(results) >= limit:
                    break
        return results

    tokens = doc.tokens
    n = len(tokens)
    for idx, tok in enumerate(tokens):
        if (
            tok.normalized == q
            or tok.modernized == q
            or tok.lemma == q
            or tok.iso15919.lower() == q_low
            or q in tok.normalized
        ):
            left = " ".join(t.normalized for t in tokens[max(0, idx - window) : idx])
            right = " ".join(t.normalized for t in tokens[idx + 1 : min(n, idx + 1 + window)])
            results.append({
                "address": tok.address,
                "parent_address": tok.address,
                "global_index": tok.global_index,
                "left": left,
                "keyword": tok.normalized,
                "right": right,
                "surface_token": tok.normalized,
                "was_from_split": False,
                "sandhi_rule": "",
                "iso15919": tok.iso15919,
                "canto_num": tok.canto_num,
            })
            if len(results) >= limit:
                break
    return results


def _compute_dispersion(
    word_section_counts: Dict[int, int],
    section_sizes: List[int],
) -> Tuple[float, float]:
    """Compute Juilland's D (0..1, 1=perfectly even) and Gries' DP (0..1, 0=perfectly even)."""
    k = len(section_sizes)
    if k <= 1:
        return 1.0, 0.0

    total_corpus = sum(section_sizes) or 1
    total_word = sum(word_section_counts.values())
    if total_word == 0:
        return 0.0, 1.0

    # Normalized relative frequencies per section (for Juilland's D)
    rel_freqs = []
    dp_sum = 0.0
    for idx, sec_size in enumerate(section_sizes):
        obs = word_section_counts.get(idx, 0)
        rel_freqs.append(obs / sec_size if sec_size else 0.0)
        expected_share = sec_size / total_corpus
        observed_share = obs / total_word
        dp_sum += abs(observed_share - expected_share)

    gries_dp = 0.5 * dp_sum

    mean_v = sum(rel_freqs) / k
    if mean_v == 0:
        juilland_d = 0.0
    else:
        sd = math.sqrt(sum((v - mean_v) ** 2 for v in rel_freqs) / k)
        cv = sd / mean_v
        juilland_d = max(0.0, min(1.0, 1.0 - (cv / math.sqrt(k - 1))))

    return round(juilland_d, 4), round(gries_dp, 4)


def compute_lexical_resources(doc: Document, kwic_window: int = 4) -> Dict[str, Any]:
    """Run Module 3: all lexical & lexicographical resources."""
    tokens = doc.tokens
    n_tokens = len(tokens) or 1

    # Partition into sections (use cantos if >= 2, else split into 4 equal quarters for dispersion)
    if len(doc.cantos) >= 2:
        section_labels = [c.title for c in doc.cantos]
        canto_to_idx = {c.canto_num: i for i, c in enumerate(doc.cantos)}
        section_sizes = [len(c.tokens) for c in doc.cantos]
        tok_section = [canto_to_idx.get(t.canto_num, 0) for t in tokens]
    else:
        n_parts = min(4, max(1, len(tokens) // 10))
        section_labels = [f"Segment {i + 1}" for i in range(n_parts)]
        chunk = max(1, math.ceil(len(tokens) / n_parts))
        tok_section = [min(n_parts - 1, idx // chunk) for idx in range(len(tokens))]
        section_sizes = [0] * n_parts
        for s_idx in tok_section:
            section_sizes[s_idx] += 1

    word_counts = Counter(t.normalized for t in tokens)
    word_occurrences: Dict[str, List[Token]] = defaultdict(list)
    word_sec_counts: Dict[str, Dict[int, int]] = defaultdict(lambda: defaultdict(int))

    for tok, s_idx in zip(tokens, tok_section):
        word_occurrences[tok.normalized].append(tok)
        word_sec_counts[tok.normalized][s_idx] += 1

    # 1. Word frequency list with normalized per 1,000 & cumulative coverage
    frequency_list = []
    cum_count = 0
    for rank, (word, count) in enumerate(word_counts.most_common(), start=1):
        cum_count += count
        sample_tok = word_occurrences[word][0]
        frequency_list.append({
            "rank": rank,
            "word": word,
            "iso15919": sample_tok.iso15919,
            "lemma": sample_tok.lemma or word,
            "pos": sample_tok.pos,
            "count": count,
            "per_1000": round(1000.0 * count / n_tokens, 2),
            "pct": round(100.0 * count / n_tokens, 3),
            "cumulative_pct": round(100.0 * cum_count / n_tokens, 2),
        })

    # 2. Precomputed KWIC concordance for top 25 content/frequent words
    kwic_sample = []
    for entry in frequency_list[:20]:
        w = entry["word"]
        hits = build_kwic(doc, w, window=kwic_window, limit=5)
        kwic_sample.extend(hits)

    # 3. Index Verborum (Classical Telugu alphabetical order with addresses)
    sorted_words = sorted(word_counts.keys(), key=telugu_sort_key)
    index_verborum = [
        {
            "word": w,
            "iso15919": word_occurrences[w][0].iso15919,
            "count": word_counts[w],
            "addresses": [t.address for t in word_occurrences[w]],
        }
        for w in sorted_words
    ]

    # 4. Reverse Index (sorted by reversed endings for rhyme/suffix study)
    reverse_sorted = sorted(word_counts.keys(), key=lambda w: telugu_sort_key(w[::-1]))
    reverse_index = [
        {
            "word": w,
            "reversed_ending": w[-3:] if len(w) >= 3 else w,
            "iso15919": word_occurrences[w][0].iso15919,
            "count": word_counts[w],
            "sample_address": word_occurrences[w][0].address,
        }
        for w in reverse_sorted
    ]

    # 5. Lemma list / dictionary skeleton
    lemma_groups: Dict[str, List[Token]] = defaultdict(list)
    for tok in tokens:
        lem = tok.lemma or tok.modernized or tok.normalized
        lemma_groups[lem].append(tok)

    lemma_list = []
    for lem, occs in sorted(lemma_groups.items(), key=lambda kv: (-len(kv[1]), telugu_sort_key(kv[0]))):
        form_counts = Counter(t.normalized for t in occs)
        pos_counts = Counter(t.pos for t in occs)
        lemma_list.append({
            "lemma": lem,
            "iso15919": occs[0].iso15919,
            "pos": pos_counts.most_common(1)[0][0],
            "etymology": occs[0].etymology,
            "total_count": len(occs),
            "attested_forms": [
                {"form": f, "count": c} for f, c in form_counts.most_common()
            ],
            "citations": [t.address for t in occs[:12]],
        })

    # 6. Hapax and rare-word list (freq <= 2) with context
    hapax_rare = []
    for idx, tok in enumerate(tokens):
        cnt = word_counts[tok.normalized]
        if cnt <= 2:
            left = " ".join(t.normalized for t in tokens[max(0, idx - 3) : idx])
            right = " ".join(t.normalized for t in tokens[idx + 1 : min(len(tokens), idx + 4)])
            hapax_rare.append({
                "word": tok.normalized,
                "iso15919": tok.iso15919,
                "count": cnt,
                "category": "Hapax legomenon" if cnt == 1 else "Dis legomenon",
                "address": tok.address,
                "context": f"{left} 【{tok.normalized}】 {right}".strip(),
            })

    # 7. First-attestation / last-attestation positions
    attestations = []
    for w, count in word_counts.most_common():
        occs = word_occurrences[w]
        first = occs[0]
        last = occs[-1]
        span_pct = round(100.0 * (last.global_index - first.global_index) / n_tokens, 2)
        attestations.append({
            "word": w,
            "iso15919": first.iso15919,
            "count": count,
            "first_address": first.address,
            "first_position": first.global_index,
            "last_address": last.address,
            "last_position": last.global_index,
            "span_pct": span_pct,
        })

    # 8. Word dispersion (Juilland's D & Gries' DP) + normalized positions for dispersion plots
    dispersion = []
    for w, count in word_counts.most_common(120):
        j_d, g_dp = _compute_dispersion(word_sec_counts[w], section_sizes)
        occs = word_occurrences[w]
        dispersion.append({
            "word": w,
            "iso15919": occs[0].iso15919,
            "count": count,
            "juilland_d": j_d,
            "gries_dp": g_dp,
            "section_counts": [word_sec_counts[w].get(i, 0) for i in range(len(section_sizes))],
            "relative_positions": [round(t.global_index / n_tokens, 4) for t in occs],
        })

    # 9. Padacchēda (Post-Sandhi-Vicchēda) Frequency List, Index Verborum & KWIC Sample
    ptoks = doc.padaccheda_tokens
    n_ptoks = len(ptoks) or 1
    p_counts = Counter(p.word for p in ptoks)
    p_occs: Dict[str, List[Any]] = defaultdict(list)
    for p in ptoks:
        p_occs[p.word].append(p)

    padaccheda_frequency_list = []
    p_cum = 0
    for rank, (w, cnt) in enumerate(p_counts.most_common(), start=1):
        p_cum += cnt
        rep = p_occs[w][0]
        from_split_cnt = sum(1 for o in p_occs[w] if o.was_from_split)
        padaccheda_frequency_list.append({
            "rank": rank,
            "word": w,
            "iso15919": rep.iso15919,
            "count": cnt,
            "from_sandhi_split": from_split_cnt,
            "per_1000": round(1000.0 * cnt / n_ptoks, 2),
            "cumulative_pct": round(100.0 * p_cum / n_ptoks, 2),
            "sample_surface": rep.surface_token,
        })

    padaccheda_index_verborum = [
        {
            "word": w,
            "iso15919": p_occs[w][0].iso15919,
            "count": p_counts[w],
            "addresses": [o.address for o in p_occs[w]],
            "surface_forms": sorted({o.surface_token for o in p_occs[w]})[:5],
        }
        for w in sorted(p_counts.keys(), key=telugu_sort_key)
    ]

    padaccheda_kwic_sample = []
    for entry in padaccheda_frequency_list[:20]:
        padaccheda_kwic_sample.extend(
            build_kwic(doc, entry["word"], window=kwic_window, limit=4, use_padaccheda=True)
        )

    return {
        "frequency_list": frequency_list,
        "padaccheda_frequency_list": padaccheda_frequency_list,
        "kwic_sample": padaccheda_kwic_sample if padaccheda_kwic_sample else kwic_sample,
        "surface_kwic_sample": kwic_sample,
        "index_verborum": index_verborum,
        "padaccheda_index_verborum": padaccheda_index_verborum,
        "reverse_index": reverse_index,
        "lemma_list": lemma_list,
        "hapax_rare": hapax_rare,
        "attestations": attestations,
        "dispersion": {
            "section_labels": section_labels,
            "items": dispersion,
        },
    }
