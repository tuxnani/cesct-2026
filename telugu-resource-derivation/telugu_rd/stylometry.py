"""Module 8: Stylometry and comparison (function-word/MFW profiles, Burrows' Delta, clustering/attribution, keyness LLR & Chi-sq, Jaccard overlap, intertextual links)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

from .lexicons import FUNCTION_WORDS
from .models import Document, Token
from .preprocessing import preprocess_document, telugu_to_iso15919

# Reference stylometric profiles for Classical Telugu traditions (heuristic benchmarks)
REFERENCE_PERIOD_PROFILES: Dict[str, Dict[str, float]] = {
    "Nannaya / Ādi-Sabhā Parva (11th c. — High Tatsama, Vṛtta-rich)": {
        "tatsama_ratio": 0.52,
        "avg_word_len": 7.8,
        "func_word_ratio": 0.08,
        "vritta_ratio": 0.55,
    },
    "Tikkana / Mahābhāratam (13th c. — Dramatic Balanced Register)": {
        "tatsama_ratio": 0.34,
        "avg_word_len": 6.4,
        "func_word_ratio": 0.14,
        "vritta_ratio": 0.40,
    },
    "Errana / Prabandha Bridge (14th c. — Descriptive Compound-rich)": {
        "tatsama_ratio": 0.48,
        "avg_word_len": 7.5,
        "func_word_ratio": 0.10,
        "vritta_ratio": 0.50,
    },
    "Potana / Bhāgavatam (15th c. — Devotional Alliterative Style)": {
        "tatsama_ratio": 0.42,
        "avg_word_len": 7.0,
        "func_word_ratio": 0.11,
        "vritta_ratio": 0.45,
    },
    "Śataka / Vemana–Sumatī (13th–17th c. — Native Jānu-Tenugu Upajāti/Kanda)": {
        "tatsama_ratio": 0.18,
        "avg_word_len": 5.3,
        "func_word_ratio": 0.19,
        "vritta_ratio": 0.05,
    },
}


def _safe_xlogx(x: float) -> float:
    return x * math.log(x) if x > 0 else 0.0


def _keyness_stats(c_a: int, n_a: int, c_b: int, n_b: int) -> Tuple[float, float, str]:
    """Compute Log-Likelihood (G²), Chi-Square (χ²), and direction ('+' over / '-' under in A)."""
    if n_a <= 0 or n_b <= 0:
        return 0.0, 0.0, "+"
    tot = n_a + n_b
    e_a = n_a * (c_a + c_b) / tot
    e_b = n_b * (c_a + c_b) / tot
    if e_a <= 0 or e_b <= 0:
        return 0.0, 0.0, "+"

    ll = 2.0 * (
        (c_a * math.log(c_a / e_a) if c_a > 0 else 0.0)
        + (c_b * math.log(c_b / e_b) if c_b > 0 else 0.0)
    )
    chi2 = ((c_a - e_a) ** 2) / e_a + ((c_b - e_b) ** 2) / e_b
    direction = "+" if (c_a / n_a) >= (c_b / n_b) else "-"
    return round(ll, 3), round(chi2, 3), direction


def _compute_burrows_delta(
    segments: List[Tuple[str, List[str]]],
    mfw_limit: int = 40,
) -> Dict[str, Any]:
    """Compute Burrows' Delta matrix across named text segments using z-scored MFW relative frequencies."""
    if len(segments) < 2:
        return {"labels": [s[0] for s in segments], "mfw_used": [], "matrix": [[0.0]] if segments else [], "clusters": []}

    combined = Counter()
    seg_counters = []
    for _, words in segments:
        c = Counter(words)
        seg_counters.append(c)
        combined.update(c)

    mfw = [w for w, _ in combined.most_common(mfw_limit)]
    if not mfw:
        return {"labels": [s[0] for s in segments], "mfw_used": [], "matrix": [], "clusters": []}

    # Relative frequencies per segment
    rel_vecs: List[List[float]] = []
    for (_, words), c in zip(segments, seg_counters):
        n = len(words) or 1
        rel_vecs.append([c[w] / n for w in mfw])

    # Z-score standardization across segments for each MFW
    num_segs = len(segments)
    means = [sum(rel_vecs[s][i] for s in range(num_segs)) / num_segs for i in range(len(mfw))]
    stds = []
    for i in range(len(mfw)):
        var = sum((rel_vecs[s][i] - means[i]) ** 2 for s in range(num_segs)) / num_segs
        stds.append(math.sqrt(var) if var > 1e-12 else 1.0)

    z_vecs = [
        [(rel_vecs[s][i] - means[i]) / stds[i] for i in range(len(mfw))]
        for s in range(num_segs)
    ]

    # Burrows' Delta = mean absolute difference of z-scores
    labels = [s[0] for s in segments]
    matrix: List[List[float]] = []
    for i in range(num_segs):
        row = []
        for j in range(num_segs):
            if i == j:
                row.append(0.0)
            else:
                delta = sum(abs(z_vecs[i][k] - z_vecs[j][k]) for k in range(len(mfw))) / len(mfw)
                row.append(round(delta, 4))
        matrix.append(row)

    # Simple agglomerative average-linkage clustering steps
    active: Dict[int, List[int]] = {i: [i] for i in range(num_segs)}
    names: Dict[int, str] = {i: labels[i] for i in range(num_segs)}
    next_id = num_segs
    clusters = []

    while len(active) > 1:
        keys = list(active.keys())
        best_pair = (keys[0], keys[1])
        best_dist = float("inf")
        for idx_a in range(len(keys)):
            for idx_b in range(idx_a + 1, len(keys)):
                ka, kb = keys[idx_a], keys[idx_b]
                dists = [matrix[i][j] for i in active[ka] for j in active[kb]]
                avg_d = sum(dists) / len(dists)
                if avg_d < best_dist:
                    best_dist = avg_d
                    best_pair = (ka, kb)

        ka, kb = best_pair
        clusters.append({
            "left": names[ka],
            "right": names[kb],
            "distance": round(best_dist, 4),
        })
        active[next_id] = active[ka] + active[kb]
        names[next_id] = f"({names[ka]} + {names[kb]})"
        del active[ka]
        del active[kb]
        next_id += 1

    return {
        "labels": labels,
        "mfw_used": mfw,
        "matrix": matrix,
        "clusters": clusters,
    }


def _extract_segments(doc: Document) -> List[Tuple[str, List[str]]]:
    """Return cantos as segments if >= 2, otherwise split verses into balanced chunks."""
    if len(doc.cantos) >= 2:
        return [(c.title, [t.normalized for t in c.tokens]) for c in doc.cantos if c.tokens]

    words = [t.normalized for t in doc.tokens]
    if len(words) < 20:
        return [(doc.title, words)]
    n_chunks = 3 if len(words) >= 60 else 2
    chunk_sz = math.ceil(len(words) / n_chunks)
    return [
        (f"Part {i + 1}", words[i * chunk_sz : (i + 1) * chunk_sz])
        for i in range(n_chunks)
        if words[i * chunk_sz : (i + 1) * chunk_sz]
    ]


def _find_intertextual_links(
    tokens_a: List[Token],
    tokens_b: List[Token],
    label_a: str,
    label_b: str,
) -> Dict[str, Any]:
    """Find shared n-grams and cross-script ISO 15919 cognates / Sanskrit parallels between two texts."""
    words_a = [t.normalized for t in tokens_a]
    words_b = [t.normalized for t in tokens_b]

    # Shared bigrams & trigrams
    shared_phrases = []
    for n_len in (3, 2):
        ng_a: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
        ng_b: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
        for i in range(len(words_a) - n_len + 1):
            ng_a[tuple(words_a[i : i + n_len])].append(tokens_a[i].address)
        for i in range(len(words_b) - n_len + 1):
            ng_b[tuple(words_b[i : i + n_len])].append(tokens_b[i].address)

        for ng in set(ng_a.keys()) & set(ng_b.keys()):
            shared_phrases.append({
                "phrase": " ".join(ng),
                "length": n_len,
                "count_a": len(ng_a[ng]),
                "count_b": len(ng_b[ng]),
                "addresses_a": ng_a[ng][:5],
                "addresses_b": ng_b[ng][:5],
            })
    shared_phrases.sort(key=lambda x: (-x["length"], -(x["count_a"] + x["count_b"])))

    # Cross-script / Sanskrit stem cognates via normalized ISO 15919 prefixes (>= 5 chars)
    stems_a: Dict[str, str] = {}
    for t in tokens_a:
        iso = t.iso15919.lower().replace("ṁ", "m").replace("ḥ", "")
        if len(iso) >= 5:
            stems_a[iso[:5]] = t.normalized
    cognates = []
    seen_cog = set()
    for t in tokens_b:
        iso = t.iso15919.lower().replace("ṁ", "m").replace("ḥ", "")
        if len(iso) >= 5 and iso[:5] in stems_a:
            pair = (stems_a[iso[:5]], t.normalized)
            if pair not in seen_cog:
                seen_cog.add(pair)
                cognates.append({
                    "stem_iso": iso[:5],
                    "form_a": pair[0],
                    "form_b": pair[1],
                    "exact_match": pair[0] == pair[1],
                })

    set_a = set(words_a)
    set_b = set(words_b)
    inter = set_a & set_b
    union = set_a | set_b
    jaccard = len(inter) / max(1, len(union))
    dice = (2.0 * len(inter)) / max(1, len(set_a) + len(set_b))

    return {
        "label_a": label_a,
        "label_b": label_b,
        "vocab_a": len(set_a),
        "vocab_b": len(set_b),
        "shared_types": len(inter),
        "jaccard_similarity": round(jaccard, 4),
        "dice_similarity": round(dice, 4),
        "shared_vocabulary": sorted(inter)[:80],
        "shared_phrases": shared_phrases[:40],
        "sanskrit_or_stem_parallels": cognates[:50],
    }


def analyze_stylometry(
    doc: Document,
    etymology_result: Optional[Dict[str, Any]] = None,
    prosody_result: Optional[Dict[str, Any]] = None,
    comparison_text: Optional[str] = None,
    comparison_title: str = "Comparison Text",
) -> Dict[str, Any]:
    """Run Module 8: stylometric profiles, Burrows' Delta, attribution/clustering, keyness, overlap, intertextuality."""
    words = [t.normalized for t in doc.tokens]
    n_tok = len(words) or 1
    freq = Counter(words)

    # 1. Function-word & MFW profiles
    func_counts = Counter(w for w in words if w in FUNCTION_WORDS)
    func_total = sum(func_counts.values())

    function_word_profile = [
        {"word": w, "count": c, "per_1000": round(1000.0 * c / n_tok, 2)}
        for w, c in func_counts.most_common(35)
    ]
    mfw_profile = [
        {"word": w, "count": c, "per_1000": round(1000.0 * c / n_tok, 2), "is_function": w in FUNCTION_WORDS}
        for w, c in freq.most_common(40)
    ]

    # 2. Internal segments + optional external comparison text
    segments = _extract_segments(doc)
    comp_doc: Optional[Document] = None
    if comparison_text and comparison_text.strip():
        comp_doc = preprocess_document(comparison_text, title=comparison_title)
        comp_words = [t.normalized for t in comp_doc.tokens]
        if comp_words:
            segments.append((comparison_title, comp_words))

    burrows_delta = _compute_burrows_delta(segments, mfw_limit=40)

    # 3. Heuristic Classical Telugu Stylistic Attribution (proximity to classical poetic styles)
    tatsama_ratio = (
        etymology_result["summary"]["tatsama_pct"] / 100.0
        if etymology_result
        else 0.30
    )
    avg_w_len = sum(len(w) for w in words) / n_tok
    func_ratio = func_total / n_tok
    vritta_ratio = 0.0
    if prosody_result and prosody_result.get("verse_scans"):
        v_cnt = sum(1 for v in prosody_result["verse_scans"] if "Vṛtta" in v.get("category", ""))
        vritta_ratio = v_cnt / len(prosody_result["verse_scans"])

    attribution_scores = []
    for ref_name, ref_vec in REFERENCE_PERIOD_PROFILES.items():
        dist = (
            abs(tatsama_ratio - ref_vec["tatsama_ratio"]) * 2.5
            + abs(avg_w_len - ref_vec["avg_word_len"]) * 0.25
            + abs(func_ratio - ref_vec["func_word_ratio"]) * 3.0
            + abs(vritta_ratio - ref_vec["vritta_ratio"]) * 1.8
        )
        similarity = round(max(0.0, 1.0 - dist / 3.0) * 100.0, 1)
        attribution_scores.append({
            "tradition": ref_name,
            "distance": round(dist, 4),
            "affinity_pct": similarity,
        })
    attribution_scores.sort(key=lambda x: x["distance"])

    # 4. Pairwise Vocabulary Overlap & Jaccard across internal segments (and comparison text)
    pairwise_overlap = []
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            s1, s2 = set(segments[i][1]), set(segments[j][1])
            inter = len(s1 & s2)
            union = len(s1 | s2) or 1
            pairwise_overlap.append({
                "segment_a": segments[i][0],
                "segment_b": segments[j][0],
                "shared_types": inter,
                "jaccard": round(inter / union, 4),
                "dice": round(2.0 * inter / max(1, len(s1) + len(s2)), 4),
            })

    # 5. Keyness (Log-Likelihood G² & Chi-Square χ²):
    # If comparison_doc provided -> Primary Text vs Comparison Text; else each Canto vs Rest of Corpus
    keyness_results = []
    if comp_doc and comp_doc.tokens:
        c_a = Counter(t.normalized for t in doc.tokens)
        c_b = Counter(t.normalized for t in comp_doc.tokens)
        n_a, n_b = len(doc.tokens), len(comp_doc.tokens)
        items = []
        for w in set(c_a.keys()) | set(c_b.keys()):
            if c_a[w] + c_b[w] < 2:
                continue
            ll, chi2, direction = _keyness_stats(c_a[w], n_a, c_b[w], n_b)
            items.append({
                "word": w,
                "count_target": c_a[w],
                "count_reference": c_b[w],
                "log_likelihood": ll,
                "chi_square": chi2,
                "effect": "Over-represented (+)" if direction == "+" else "Under-represented (-)",
            })
        items.sort(key=lambda x: -x["log_likelihood"])
        keyness_results.append({
            "target": doc.title,
            "reference": comparison_title,
            "keywords": items[:50],
        })
    elif len(segments) >= 2:
        total_counter = Counter(words)
        for seg_name, seg_words in segments:
            c_seg = Counter(seg_words)
            n_seg = len(seg_words)
            n_rest = len(words) - n_seg
            if n_rest <= 0:
                continue
            items = []
            for w, cnt in c_seg.items():
                rest_cnt = total_counter[w] - cnt
                if cnt + rest_cnt < 1:
                    continue
                ll, chi2, direction = _keyness_stats(cnt, n_seg, rest_cnt, n_rest)
                items.append({
                    "word": w,
                    "count_target": cnt,
                    "count_reference": rest_cnt,
                    "log_likelihood": ll,
                    "chi_square": chi2,
                    "effect": "Over-represented (+)" if direction == "+" else "Under-represented (-)",
                })
            items.sort(key=lambda x: -x["log_likelihood"])
            keyness_results.append({
                "target": seg_name,
                "reference": "Rest of Text",
                "keywords": items[:20],
            })

    # 6. Intertextual links (Primary vs Comparison, or Canto 1 vs later Cantos)
    intertextual = None
    if comp_doc and comp_doc.tokens:
        intertextual = _find_intertextual_links(doc.tokens, comp_doc.tokens, doc.title, comparison_title)
    elif len(doc.cantos) >= 2:
        intertextual = _find_intertextual_links(
            doc.cantos[0].tokens,
            [t for c in doc.cantos[1:] for t in c.tokens],
            doc.cantos[0].title,
            "Subsequent Cantos",
        )

    return {
        "feature_vector": {
            "tatsama_pct": round(tatsama_ratio * 100.0, 2),
            "avg_word_chars": round(avg_w_len, 2),
            "function_word_pct": round(func_ratio * 100.0, 2),
            "vritta_pct": round(vritta_ratio * 100.0, 2),
        },
        "function_word_profile": function_word_profile,
        "mfw_profile": mfw_profile,
        "burrows_delta": burrows_delta,
        "stylistic_attribution": attribution_scores,
        "pairwise_overlap": pairwise_overlap,
        "keyness": keyness_results,
        "intertextual_links": intertextual,
    }
