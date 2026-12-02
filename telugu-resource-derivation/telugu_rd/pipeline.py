"""Main orchestration pipeline combining all 10 Classical Telugu resource derivation modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .collocations import compute_collocations, get_neighbor_profile
from .etymology import analyze_etymology
from .export import (
    build_glossary,
    build_verse_table,
    export_conllu,
    export_csv_zip_bytes,
    export_sqlite_bytes,
    export_sqlite_file,
    export_tei_xml,
)
from .lexical import build_kwic, compute_lexical_resources
from .models import Document
from .morphology import analyze_morphology
from .preprocessing import preprocess_document, summarize_preprocessing
from .prosody import analyze_prosody
from .sandhi import SandhiVicchedaEngine, run_document_sandhi_viccheda
from .search import TeluguSearchEngine
from .semantics import ClassicalEmbeddings, analyze_semantics
from .statistics import compute_statistics
from .stylometry import analyze_stylometry


@dataclass
class AnalysisSession:
    """Holds a fully derived Classical Telugu corpus and interactive query engines."""
    doc: Document
    result: Dict[str, Any]
    search_engine: TeluguSearchEngine
    embeddings: ClassicalEmbeddings
    sandhi_engine: SandhiVicchedaEngine

    def kwic(self, query: str, window: int = 4, limit: int = 100, use_padaccheda: bool = True):
        return build_kwic(self.doc, query, window=window, limit=limit, use_padaccheda=use_padaccheda)

    def split_sandhi_line(self, line_text: str) -> Dict[str, Any]:
        return self.sandhi_engine.split_line(line_text)

    def neighbor_profile(self, word: str, top_n: int = 12):
        return {
            "collocational": get_neighbor_profile(self.doc, word, top_n=top_n),
            "embedding_neighbors": self.embeddings.nearest_neighbors(word, top_k=top_n),
        }

    def to_tei_xml(self) -> str:
        return export_tei_xml(self.doc, self.result["prosody"])

    def to_conllu(self) -> str:
        return export_conllu(self.doc, self.result["prosody"])

    def to_csv_zip_bytes(self) -> bytes:
        return export_csv_zip_bytes(self.result)

    def to_sqlite_bytes(self) -> bytes:
        return export_sqlite_bytes(self.doc, self.result)

    def write_sqlite(self, path: str) -> None:
        export_sqlite_file(self.doc, self.result, path)


class DerivationPipeline:
    """End-to-end 10-stage Classical Telugu linguistic resource derivation pipeline."""

    def run(
        self,
        raw_text: str,
        title: str = "Classical Telugu Text",
        comparison_text: Optional[str] = None,
        comparison_title: str = "Comparison Text",
        kwic_window: int = 4,
    ) -> AnalysisSession:
        # 1. Preprocessing & Structural Indexing
        doc = preprocess_document(raw_text, title=title)

        # 1.5 Pre-Concordance Sandhi Vicchēda (Padacchēda) — runs BEFORE lexical/concordance & morphology!
        sandhi_engine, _ = run_document_sandhi_viccheda(doc)

        # 5 & 6 run early so tokens are enriched with lemma, POS, morphology, and etymology
        morphology_res = analyze_morphology(doc)
        etymology_res = analyze_etymology(doc)

        # 1 (summary with enriched tokens)
        preprocessing_res = summarize_preprocessing(doc)

        # 2. Basic Statistics
        statistics_res = compute_statistics(doc)

        # 3. Lexical Resources
        lexical_res = compute_lexical_resources(doc, kwic_window=kwic_window)

        # 4. Collocation & Usage
        collocations_res = compute_collocations(doc)

        # 7. Prosody & Poetics (Chandassu)
        prosody_res = analyze_prosody(doc)

        # 8. Stylometry & Comparison
        stylometry_res = analyze_stylometry(
            doc,
            etymology_result=etymology_res,
            prosody_result=prosody_res,
            comparison_text=comparison_text,
            comparison_title=comparison_title,
        )

        # 9. Semantics & Thematic Resources
        semantics_res, embeddings = analyze_semantics(doc)

        # 10. Search, Reference & Publishing Outputs
        search_engine = TeluguSearchEngine(doc, prosody_res)
        glossary = build_glossary(doc, lexical_res)
        verse_table = build_verse_table(doc, prosody_res, semantics_res)

        reference_res = {
            "glossary": glossary,
            "verse_table": verse_table,
            "inverted_index_size": len(search_engine.inverted_index),
            "word_cloud_data": [
                {"word": item["word"], "count": item["count"], "iso15919": item["iso15919"]}
                for item in lexical_res["frequency_list"][:75]
            ],
        }

        result: Dict[str, Any] = {
            "meta": {
                "title": doc.title,
                "comparison_title": comparison_title if (comparison_text and comparison_text.strip()) else None,
                "toolkit": "CESCT Classical Telugu Resource Derivation Toolkit v1.0",
            },
            "preprocessing": preprocessing_res,
            "statistics": statistics_res,
            "lexical": lexical_res,
            "collocations": collocations_res,
            "morphology": morphology_res,
            "etymology": etymology_res,
            "prosody": prosody_res,
            "stylometry": stylometry_res,
            "semantics": semantics_res,
            "reference": reference_res,
        }

        return AnalysisSession(
            doc=doc,
            result=result,
            search_engine=search_engine,
            embeddings=embeddings,
            sandhi_engine=sandhi_engine,
        )


def analyze_text(
    raw_text: str,
    title: str = "Classical Telugu Text",
    comparison_text: Optional[str] = None,
    comparison_title: str = "Comparison Text",
) -> AnalysisSession:
    """Convenience function to run the full derivation pipeline on raw Telugu text."""
    return DerivationPipeline().run(
        raw_text=raw_text,
        title=title,
        comparison_text=comparison_text,
        comparison_title=comparison_title,
    )
