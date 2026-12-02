"""Module 9: Semantic & thematic resources (NER + alias resolution, character co-occurrence network, LDA topic modeling, fastText-style subword+PPMI embeddings, semantic fields, Navarasa tagging, alaṅkāra candidates)."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

import numpy as np

from .lexicons import (
    ALANKARA_CUES,
    AMBIGUOUS_ALIASES,
    ENTITY_ALIASES,
    FUNCTION_WORDS,
    NAVARASA_LEXICON,
    RUPAKA_HEADS,
    SEMANTIC_FIELDS,
    UPAMA_MARKERS,
    UTPREKSHA_MARKERS,
)
from .models import Document

try:
    from sklearn.decomposition import LatentDirichletAllocation
    from sklearn.feature_extraction.text import CountVectorizer
    HAS_SKLEARN = True
except Exception:
    HAS_SKLEARN = False


# ---------------------------------------------------------------------------
# 1. Named Entities & Character Co-occurrence Network
# ---------------------------------------------------------------------------

def _extract_entities_and_network(doc: Document) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Recognize named entities with alias clustering and build character co-occurrence network."""
    # Precompile alias lookup (longest first)
    alias_entries: List[Tuple[str, str, str]] = []
    for canon, info in ENTITY_ALIASES.items():
        etype = str(info["type"])
        for al in info["aliases"]:  # type: ignore[index]
            alias_entries.append((al, canon, etype))
    alias_entries.sort(key=lambda x: -len(x[0]))

    entity_records: Dict[str, Dict[str, Any]] = {}
    verse_entities: Dict[str, set] = defaultdict(set)

    for tok in doc.tokens:
        w = tok.normalized
        matched_canon = None
        matched_type = ""

        for al, canon, etype in alias_entries:
            if len(al) >= 4 and al not in AMBIGUOUS_ALIASES and (w == al or w.startswith(al) or al in w):
                matched_canon = canon
                matched_type = etype
                break
            if len(al) >= 3 and (w == al or w.startswith(al)):
                matched_canon = canon
                matched_type = etype
                break
            if len(al) == 2 and (w == al or w.startswith(al + "ు") or w.startswith(al + "ి")):
                matched_canon = canon
                matched_type = etype
                break

        # Heuristic discovery for unlisted epithets / toponyms
        if not matched_canon:
            if w.endswith(("పురము", "పురంబు", "నగరము", "గిరి", "పర్వతము", "నది")) and len(w) > 5:
                matched_canon = f"{tok.lemma or w} (Place)"
                matched_type = "PLACE"
            elif w.endswith(("నాథుడు", "రాయడు", "ఈశ్వరుడు", "దేవుడు", "మహారాజు")) and len(w) > 6:
                matched_canon = f"{tok.lemma or w} (Epithet)"
                matched_type = "DEITY/EPITHET"

        if matched_canon:
            if matched_canon not in entity_records:
                entity_records[matched_canon] = {
                    "canonical_name": matched_canon,
                    "entity_type": matched_type,
                    "count": 0,
                    "attested_aliases": Counter(),
                    "addresses": [],
                }
            rec = entity_records[matched_canon]
            rec["count"] += 1
            rec["attested_aliases"][w] += 1
            if len(rec["addresses"]) < 15:
                rec["addresses"].append(tok.address)
            verse_entities[f"{tok.canto_num}.{tok.verse_num}"].add(matched_canon)

    formatted_entities = []
    for rec in sorted(entity_records.values(), key=lambda x: (-x["count"], x["canonical_name"])):
        formatted_entities.append({
            "canonical_name": rec["canonical_name"],
            "entity_type": rec["entity_type"],
            "count": rec["count"],
            "aliases": [
                {"form": f, "count": c} for f, c in rec["attested_aliases"].most_common()
            ],
            "addresses": rec["addresses"],
        })

    # Co-occurrence network across verses (same verse or adjacent verses in same canto)
    edge_weights: Counter = Counter()
    ordered_v_addrs = [v.address for v in doc.verses]
    for idx, v_addr in enumerate(ordered_v_addrs):
        ents = sorted(verse_entities.get(v_addr, set()))
        for i in range(len(ents)):
            for j in range(i + 1, len(ents)):
                edge_weights[(ents[i], ents[j])] += 2  # Strong same-verse co-occurrence
        if idx + 1 < len(ordered_v_addrs):
            next_ents = sorted(verse_entities.get(ordered_v_addrs[idx + 1], set()))
            for e1 in ents:
                for e2 in next_ents:
                    if e1 != e2:
                        pair = tuple(sorted((e1, e2)))
                        edge_weights[pair] += 1

    nodes = [
        {
            "id": e["canonical_name"],
            "label": e["canonical_name"],
            "type": e["entity_type"],
            "count": e["count"],
        }
        for e in formatted_entities
    ]
    edges = [
        {"source": u, "target": v, "weight": w}
        for (u, v), w in edge_weights.most_common(60)
    ]

    return formatted_entities, {"nodes": nodes, "edges": edges}


# ---------------------------------------------------------------------------
# 2. Topic Modeling (LDA) per Canto / Verse
# ---------------------------------------------------------------------------

def _run_topic_modeling(doc: Document, n_topics: int = 4) -> Dict[str, Any]:
    """Run LDA topic modeling (scikit-learn when available, else TF-IDF canto topics)."""
    verse_docs = []
    verse_cantos = []
    for v in doc.verses:
        content = [t.lemma or t.normalized for t in v.tokens if t.normalized not in FUNCTION_WORDS and len(t.normalized) >= 2]
        if content:
            verse_docs.append(" ".join(content))
            verse_cantos.append(v.canto_num)

    if len(verse_docs) < 2:
        return {"method": "Insufficient verses", "topics": [], "canto_topic_distributions": []}

    k = min(n_topics, max(2, len(verse_docs) // 2))

    if HAS_SKLEARN:
        try:
            vec = CountVectorizer(token_pattern=r"[^\s]+", max_features=400)
            dtm = vec.fit_transform(verse_docs)
            vocab = vec.get_feature_names_out()
            if dtm.shape[1] >= k:
                lda = LatentDirichletAllocation(
                    n_components=k,
                    max_iter=25,
                    random_state=42,
                    learning_method="batch",
                )
                doc_topic = lda.fit_transform(dtm)
                topics = []
                for t_idx, comp in enumerate(lda.components_):
                    top_ids = comp.argsort()[-10:][::-1]
                    top_words = [
                        {"word": str(vocab[i]), "weight": round(float(comp[i]), 3)}
                        for i in top_ids
                    ]
                    topics.append({"topic_id": t_idx + 1, "top_words": top_words})

                # Aggregate topic distributions per canto
                canto_dists = []
                for canto in doc.cantos:
                    idxs = [i for i, cnum in enumerate(verse_cantos) if cnum == canto.canto_num]
                    if idxs:
                        avg = doc_topic[idxs].mean(axis=0)
                        canto_dists.append({
                            "canto_num": canto.canto_num,
                            "title": canto.title,
                            "weights": [round(float(x), 3) for x in avg],
                            "dominant_topic": int(np.argmax(avg)) + 1,
                        })
                return {
                    "method": "Latent Dirichlet Allocation (LDA)",
                    "topics": topics,
                    "canto_topic_distributions": canto_dists,
                }
        except Exception:
            pass

    # Fallback: per-canto TF-IDF distinctive topic words
    topics = []
    canto_dists = []
    for idx, canto in enumerate(doc.cantos, start=1):
        c_words = Counter(t.normalized for t in canto.tokens if t.normalized not in FUNCTION_WORDS)
        topics.append({
            "topic_id": idx,
            "top_words": [{"word": w, "weight": float(c)} for w, c in c_words.most_common(10)],
        })
        canto_dists.append({
            "canto_num": canto.canto_num,
            "title": canto.title,
            "weights": [1.0 if i == idx - 1 else 0.0 for i in range(len(doc.cantos))],
            "dominant_topic": idx,
        })
    return {"method": "Per-Canto Lexical Topics", "topics": topics, "canto_topic_distributions": canto_dists}


# ---------------------------------------------------------------------------
# 3. Subword (fastText-style) + Co-occurrence PPMI-SVD Embeddings
# ---------------------------------------------------------------------------

class ClassicalEmbeddings:
    """Lightweight fastText-style subword + co-occurrence PPMI-SVD word embedding index."""

    def __init__(self, doc: Document, dim: int = 32) -> None:
        self.vocab: List[str] = []
        self.vectors: Optional[np.ndarray] = None
        self.word_to_idx: Dict[str, int] = {}
        self._build(doc, dim)

    def _build(self, doc: Document, dim: int) -> None:
        counts = Counter(t.normalized for t in doc.tokens)
        self.vocab = [w for w, _ in counts.most_common(250)]
        v_size = len(self.vocab)
        if v_size < 3:
            return
        self.word_to_idx = {w: i for i, w in enumerate(self.vocab)}

        # 1. Context co-occurrence matrix (window=3)
        cooc = np.zeros((v_size, v_size), dtype=np.float64)
        for verse in doc.verses:
            vw = [t.normalized for t in verse.tokens]
            for i, w1 in enumerate(vw):
                if w1 not in self.word_to_idx:
                    continue
                idx1 = self.word_to_idx[w1]
                for j in range(max(0, i - 3), min(len(vw), i + 4)):
                    if i == j:
                        continue
                    w2 = vw[j]
                    if w2 in self.word_to_idx:
                        cooc[idx1, self.word_to_idx[w2]] += 1.0 / abs(i - j)

        # Convert to Positive PMI
        total = cooc.sum() + 1e-9
        row_s = cooc.sum(axis=1, keepdims=True) + 1e-9
        col_s = cooc.sum(axis=0, keepdims=True) + 1e-9
        pmi = np.log2((cooc * total) / (row_s * col_s) + 1e-9)
        ppmi = np.maximum(0.0, pmi)

        # 2. Subword character 3-gram features (fastText-style morphological sensitivity!)
        ng_vocab: Dict[str, int] = {}
        word_ngs: List[List[str]] = []
        for w in self.vocab:
            padded = f"<{w}>"
            ngs = [padded[i : i + 3] for i in range(max(1, len(padded) - 2))]
            word_ngs.append(ngs)
            for ng in ngs:
                if ng not in ng_vocab:
                    ng_vocab[ng] = len(ng_vocab)

        sub_mat = np.zeros((v_size, len(ng_vocab)), dtype=np.float64)
        for i, ngs in enumerate(word_ngs):
            for ng in ngs:
                sub_mat[i, ng_vocab[ng]] += 1.0
        # Normalize subword rows
        sub_norm = np.linalg.norm(sub_mat, axis=1, keepdims=True) + 1e-9
        sub_mat = sub_mat / sub_norm

        # Normalize PPMI rows and combine (gives both contextual + morphological similarity)
        ppmi_norm = np.linalg.norm(ppmi, axis=1, keepdims=True) + 1e-9
        combined = np.hstack([ppmi / ppmi_norm, 0.85 * sub_mat])

        # Truncated SVD
        u, s, _ = np.linalg.svd(combined, full_matrices=False)
        k = min(dim, u.shape[1])
        vecs = u[:, :k] * np.sqrt(s[:k])
        norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9
        self.vectors = vecs / norms

    def nearest_neighbors(self, word: str, top_k: int = 8) -> List[Dict[str, Any]]:
        if self.vectors is None or word not in self.word_to_idx:
            return []
        idx = self.word_to_idx[word]
        sims = self.vectors @ self.vectors[idx]
        order = np.argsort(-sims)
        out = []
        for j in order:
            if j == idx:
                continue
            out.append({"word": self.vocab[int(j)], "similarity": round(float(sims[j]), 4)})
            if len(out) >= top_k:
                break
        return out


# ---------------------------------------------------------------------------
# 4. Semantic Fields, Navarasa Tagging & Alaṅkāra (Figures of Speech)
# ---------------------------------------------------------------------------

def _analyze_semantic_fields(doc: Document) -> List[Dict[str, Any]]:
    field_hits: Dict[str, Counter] = {f: Counter() for f in SEMANTIC_FIELDS}
    for tok in doc.tokens:
        w = tok.normalized
        for field_name, stems in SEMANTIC_FIELDS.items():
            if any(st in w for st in stems):
                field_hits[field_name][w] += 1

    total = len(doc.tokens) or 1
    results = []
    for field_name, counter in field_hits.items():
        cnt = sum(counter.values())
        results.append({
            "field": field_name,
            "total_mentions": cnt,
            "pct_corpus": round(100.0 * cnt / total, 2),
            "unique_words": len(counter),
            "top_words": [{"word": w, "count": c} for w, c in counter.most_common(12)],
        })
    results.sort(key=lambda x: -x["total_mentions"])
    return results


def _analyze_navarasa(doc: Document) -> Dict[str, Any]:
    """Experimental Navarasa tagging per verse and per canto."""
    verse_rasas = []
    overall_rasa: Counter = Counter()
    canto_rasa: Dict[int, Counter] = defaultdict(Counter)

    for v in doc.verses:
        scores: Counter = Counter()
        matched_cues: Dict[str, List[str]] = defaultdict(list)
        for tok in v.tokens:
            w = tok.normalized
            for rasa, cues in NAVARASA_LEXICON.items():
                if any(cue in w for cue in cues):
                    scores[rasa] += 1
                    if w not in matched_cues[rasa]:
                        matched_cues[rasa].append(w)

        if scores:
            dom_rasa, dom_score = scores.most_common(1)[0]
            overall_rasa[dom_rasa] += 1
            canto_rasa[v.canto_num][dom_rasa] += 1
        else:
            dom_rasa = "Śānta / Neutral (శాంత/సామాన్య)"
            dom_score = 0
            overall_rasa[dom_rasa] += 1
            canto_rasa[v.canto_num][dom_rasa] += 1

        verse_rasas.append({
            "address": v.address,
            "canto_num": v.canto_num,
            "dominant_rasa": dom_rasa,
            "score": dom_score,
            "cues": matched_cues.get(dom_rasa, [])[:6],
            "all_scores": dict(scores.most_common(3)),
        })

    per_canto = []
    for canto in doc.cantos:
        cr = canto_rasa[canto.canto_num]
        dom = cr.most_common(1)[0][0] if cr else "Neutral"
        per_canto.append({
            "canto_num": canto.canto_num,
            "title": canto.title,
            "dominant_rasa": dom,
            "distribution": [{"rasa": k, "verses": v} for k, v in cr.most_common()],
        })

    return {
        "overall_distribution": [
            {"rasa": k, "verses": v, "pct": round(100.0 * v / max(1, len(doc.verses)), 1)}
            for k, v in overall_rasa.most_common()
        ],
        "per_canto": per_canto,
        "per_verse": verse_rasas,
    }


_EXTRA_ALANKARA_KEYS = (
    "Vyatirēka (వ్యతిరేక)",
    "Arthāntaranyāsa (అర్థాంతరన్యాస)",
    "Atiśayōkti (అతిశయోక్తి)",
    "Virōdhābhāsa (విరోధాభాస)",
    "Ananvaya (అనన్వయ)",
    "Pratīpa (ప్రతీప)",
    "Sandēha (సందేహ)",
    "Bhrāntimān (భ్రాంతిమాన్)",
    "Parisaṅkhya (పరిసంఖ్య)",
)


def _detect_alankaras(doc: Document) -> List[Dict[str, Any]]:
    """Detect candidate figures of speech (Upamā, Utprēkṣā, Rūpaka, Yamaka, and ALANKARA_CUES)."""
    candidates = []
    line_map = {ln.address: ln.normalized for ln in doc.lines}
    extra_cue_sets = [
        (name, set(ALANKARA_CUES[name].get("markers", [])))  # type: ignore[arg-type]
        for name in _EXTRA_ALANKARA_KEYS
        if name in ALANKARA_CUES
    ]

    for v in doc.verses:
        v_words = [t.normalized for t in v.tokens]
        # 1. Token-level Alaṅkāra cues
        for tok in v.tokens:
            l_addr = f"{tok.canto_num}.{tok.verse_num}.{tok.line_num}"
            w = tok.normalized
            if w in UPAMA_MARKERS:
                candidates.append({
                    "address": tok.address,
                    "alankara": "Upamā (ఉపమాలంకారము - Simile)",
                    "cue": w,
                    "line": line_map.get(l_addr, ""),
                })
            elif w in UTPREKSHA_MARKERS:
                candidates.append({
                    "address": tok.address,
                    "alankara": "Utprēkṣā (ఉత్ప్రేక్షాలంకారము - Poetic Fancy)",
                    "cue": w,
                    "line": line_map.get(l_addr, ""),
                })
            else:
                # 2. Rūpaka (Metaphor compounds: e.g. పాదపద్మముల, ముఖకమలము, శోకాగ్ని, సంసారసాగరము)
                rupaka_hit = False
                for head in RUPAKA_HEADS:
                    if (len(head) >= 6 and w.startswith(head)) or (
                        head in w and len(w) >= len(head) + 3 and not w.startswith(head)
                    ):
                        candidates.append({
                            "address": tok.address,
                            "alankara": "Rūpaka (రూపకాలంకారము - Metaphor Compound)",
                            "cue": f"{w} (head: {head})",
                            "line": line_map.get(l_addr, ""),
                        })
                        rupaka_hit = True
                        break
                if not rupaka_hit:
                    for al_name, mset in extra_cue_sets:
                        if w in mset:
                            candidates.append({
                                "address": tok.address,
                                "alankara": al_name,
                                "cue": w,
                                "line": line_map.get(l_addr, ""),
                            })
                            break

        # 3. Yamaka / Repeated-word poetic play within verse
        wc = Counter(w for w in v_words if len(w) >= 3 and w not in FUNCTION_WORDS)
        for w, cnt in wc.items():
            if cnt >= 2:
                candidates.append({
                    "address": v.address,
                    "alankara": "Yamaka / Lāṭānuprāsa Candidate (యమక/లాటానుప్రాస)",
                    "cue": f"'{w}' repeated {cnt}× in verse",
                    "line": v.lines[0].normalized if v.lines else "",
                })
                break

    return candidates[:120]


def analyze_semantics(doc: Document) -> Tuple[Dict[str, Any], ClassicalEmbeddings]:
    """Run Module 9: NER, character network, LDA topics, embeddings, semantic fields, Navarasa, alaṅkāras."""
    entities, char_network = _extract_entities_and_network(doc)
    topics = _run_topic_modeling(doc)
    emb = ClassicalEmbeddings(doc)

    # Precompute nearest neighbors for top 25 non-function words
    counts = Counter(t.normalized for t in doc.tokens)
    top_emb_words = [w for w, _ in counts.most_common(40) if w not in FUNCTION_WORDS][:25]
    neighbor_table = [
        {"word": w, "count": counts[w], "neighbors": emb.nearest_neighbors(w, top_k=6)}
        for w in top_emb_words
        if w in emb.word_to_idx
    ]

    sem_fields = _analyze_semantic_fields(doc)
    rasa = _analyze_navarasa(doc)
    alankaras = _detect_alankaras(doc)

    result = {
        "named_entities": entities,
        "character_network": char_network,
        "topic_model": topics,
        "word_embeddings": {
            "method": "Subword (fastText-style 3-grams) + Context PPMI-SVD",
            "vocab_size": len(emb.vocab),
            "nearest_neighbors": neighbor_table,
        },
        "semantic_fields": sem_fields,
        "navarasa": rasa,
        "alankara_candidates": alankaras,
    }
    return result, emb
