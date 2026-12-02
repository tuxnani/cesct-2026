"""Module 10a: Inverted index & multi-modal search tools (exact, wildcard, regex, fuzzy edit-distance, meter search, rhyme/prāsa search)."""

from __future__ import annotations

import fnmatch
import re
from collections import defaultdict
from typing import Any, Dict, List, Optional

from .models import Document, Token


def levenshtein(a: str, b: str) -> int:
    """Compute Levenshtein edit distance between two strings."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ch_a in enumerate(a, start=1):
        curr = [i]
        for j, ch_b in enumerate(b, start=1):
            cost = 0 if ch_a == ch_b else 1
            curr.append(min(curr[-1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


class TeluguSearchEngine:
    """Inverted index + wildcard, regex, fuzzy, meter, and rhyme search over a Document."""

    def __init__(self, doc: Document, prosody_result: Dict[str, Any]) -> None:
        self.doc = doc
        self.prosody = prosody_result
        self.line_lookup = {ln.address: ln.normalized for ln in doc.lines}
        self.verse_prosody = {
            vs["address"]: vs for vs in prosody_result.get("verse_scans", [])
        }
        self.inverted_index: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.iso_index: Dict[str, List[int]] = defaultdict(list)
        self._build_index()

    def _build_index(self) -> None:
        for idx, tok in enumerate(self.doc.tokens):
            entry = {"address": tok.address, "global_index": tok.global_index, "token_idx": idx}
            self.inverted_index[tok.normalized].append(entry)
            if tok.modernized != tok.normalized:
                self.inverted_index[tok.modernized].append(entry)
            # Also index sandhi-split components pointing back to their parent token!
            if tok.sandhi_split:
                for comp in tok.sandhi_split:
                    if comp != tok.normalized:
                        self.inverted_index[comp].append(entry)
            self.iso_index[tok.iso15919.lower()].append(idx)

    def export_inverted_index(self) -> Dict[str, List[str]]:
        """Compact inverted index mapping unique surface AND sandhi-split words to canonical addresses."""
        out: Dict[str, List[str]] = {}
        for tok in self.doc.tokens:
            out.setdefault(tok.normalized, []).append(tok.address)
        for pt in self.doc.padaccheda_tokens:
            if pt.was_from_split:
                addrs = out.setdefault(pt.word, [])
                if pt.address not in addrs:
                    addrs.append(pt.address)
        return out

    def _format_hit(self, tok_idx: int, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        tok = self.doc.tokens[tok_idx]
        l_addr = f"{tok.canto_num}.{tok.verse_num}.{tok.line_num}"
        left = " ".join(t.normalized for t in self.doc.tokens[max(0, tok_idx - 4) : tok_idx])
        right = " ".join(t.normalized for t in self.doc.tokens[tok_idx + 1 : min(len(self.doc.tokens), tok_idx + 5)])
        hit = {
            "address": tok.address,
            "word": tok.normalized,
            "modernized": tok.modernized,
            "iso15919": tok.iso15919,
            "lemma": tok.lemma,
            "pos": tok.pos,
            "left": left,
            "right": right,
            "line": self.line_lookup.get(l_addr, ""),
        }
        if extra:
            hit.update(extra)
        return hit

    def search_text(
        self,
        query: str,
        mode: str = "wildcard",
        max_distance: int = 2,
        limit: int = 80,
    ) -> List[Dict[str, Any]]:
        """Search tokens using exact, wildcard (*, ?), regex, or fuzzy (Levenshtein) matching."""
        q = query.strip()
        if not q:
            return []
        q_low = q.lower()
        hits: List[Dict[str, Any]] = []

        if mode == "exact":
            for idx, tok in enumerate(self.doc.tokens):
                split_hit = tok.sandhi_split and any(q == c for c in tok.sandhi_split)
                if q in (tok.normalized, tok.modernized, tok.lemma) or q_low in (tok.iso15919.lower(), tok.roman.lower()) or split_hit:
                    hits.append(self._format_hit(idx, {"matched_via": "sandhi-split" if split_hit else "surface"}))
                    if len(hits) >= limit:
                        break

        elif mode == "wildcard":
            pat = q if ("*" in q or "?" in q) else f"*{q}*"
            pat_low = pat.lower()
            for idx, tok in enumerate(self.doc.tokens):
                split_hit = tok.sandhi_split and any(fnmatch.fnmatch(c, pat) for c in tok.sandhi_split)
                if (
                    fnmatch.fnmatch(tok.normalized, pat)
                    or fnmatch.fnmatch(tok.modernized, pat)
                    or fnmatch.fnmatch(tok.iso15919.lower(), pat_low)
                    or fnmatch.fnmatch(tok.roman.lower(), pat_low)
                    or split_hit
                ):
                    hits.append(self._format_hit(idx))
                    if len(hits) >= limit:
                        break

        elif mode == "regex":
            try:
                rx = re.compile(q, re.IGNORECASE)
            except re.error as exc:
                return [{"error": f"Invalid regular expression: {exc}"}]
            for idx, tok in enumerate(self.doc.tokens):
                if rx.search(tok.normalized) or rx.search(tok.modernized) or rx.search(tok.iso15919):
                    hits.append(self._format_hit(idx))
                    if len(hits) >= limit:
                        break

        elif mode == "fuzzy":
            # Evaluate unique types first for speed, then expand occurrences
            scored_types = []
            seen_words = {}
            for idx, tok in enumerate(self.doc.tokens):
                seen_words.setdefault(tok.normalized, []).append(idx)

            is_ascii = q.isascii()
            for word, idxs in seen_words.items():
                rep = self.doc.tokens[idxs[0]]
                target = rep.roman.lower() if is_ascii else rep.modernized
                cmp_q = q_low if is_ascii else q
                if abs(len(target) - len(cmp_q)) > max_distance:
                    continue
                dist = levenshtein(cmp_q, target)
                if dist <= max_distance:
                    scored_types.append((dist, word, idxs))

            scored_types.sort(key=lambda x: (x[0], -len(x[2])))
            for dist, _, idxs in scored_types:
                for idx in idxs:
                    hits.append(self._format_hit(idx, {"edit_distance": dist}))
                    if len(hits) >= limit:
                        return hits

        return hits

    def search_by_meter(
        self,
        meter_query: str = "",
        only_violations: bool = False,
    ) -> List[Dict[str, Any]]:
        """Search verses by Chandassu meter name and/or yati/prāsa violation flags."""
        q = meter_query.strip().lower()
        results = []
        for vs in self.prosody.get("verse_scans", []):
            if q and (
                q not in vs["detected_meter"].lower()
                and q not in vs["telugu_meter"].lower()
                and q not in vs.get("declared_meter", "").lower()
            ):
                continue
            has_viol = (
                vs["yati_summary"]["status"] == "VIOLATION"
                or vs["prasa_summary"]["status"] == "VIOLATION"
            )
            if only_violations and not has_viol:
                continue
            results.append(vs)
        return results

    def search_by_rhyme(self, ending_query: str, match_type: str = "ending", limit: int = 80) -> List[Dict[str, Any]]:
        """Search words/lines by ending characters/akṣaras (rhyme / antyaprāsa) or prāsa consonant."""
        q = ending_query.strip()
        if not q:
            return []
        hits = []
        if match_type == "prasa":
            # Search lines whose 2nd akṣara base consonant matches q
            for ln in self.doc.lines:
                if len(ln.aksharas) >= 2:
                    c2 = ln.aksharas[1].base_consonant or ln.aksharas[1].text
                    if c2 == q or q in ln.aksharas[1].text:
                        hits.append({
                            "address": ln.address,
                            "match_type": "Prāsa (2nd Akṣara)",
                            "matched_unit": ln.aksharas[1].text,
                            "line": ln.normalized,
                        })
                        if len(hits) >= limit:
                            break
        else:
            # Match line endings first, then word endings
            for ln in self.doc.lines:
                if ln.normalized.endswith(q) or (ln.aksharas and ln.aksharas[-1].text.endswith(q)):
                    hits.append({
                        "address": ln.address,
                        "match_type": "Line Ending (Antyaprāsa)",
                        "matched_unit": ln.aksharas[-1].text if ln.aksharas else q,
                        "line": ln.normalized,
                    })
                    if len(hits) >= limit:
                        return hits
            # Also match individual rhyming words
            seen = set()
            for idx, tok in enumerate(self.doc.tokens):
                if tok.normalized.endswith(q) and tok.normalized not in seen:
                    seen.add(tok.normalized)
                    hits.append(self._format_hit(idx, {"match_type": "Word Ending"}))
                    if len(hits) >= limit:
                        break
        return hits
