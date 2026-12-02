"""End-to-end verification tests for all 10 Classical Telugu resource derivation modules, exports, and FastAPI endpoints."""

from __future__ import annotations

import io
import sqlite3
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

from telugu_rd import analyze_text
from telugu_rd.preprocessing import (
    segment_aksharas,
    telugu_to_devanagari,
    telugu_to_iast,
    telugu_to_iso15919,
    telugu_to_kannada,
    telugu_to_roman,
)
from telugu_rd.prosody import REMAINDER_GANAS, TRISYLLABLE_GANAS, VRITTA_DEFINITIONS
from telugu_rd.web.server import app

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_MAIN = (ROOT / "samples" / "classical_anthology.txt").read_text(encoding="utf-8")
SAMPLE_COMP = (ROOT / "samples" / "comparison_satakam.txt").read_text(encoding="utf-8")


class TestClassicalTeluguResourceDerivation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.session = analyze_text(
            SAMPLE_MAIN,
            title="Classical Anthology",
            comparison_text=SAMPLE_COMP,
            comparison_title="Sumatī-Vemana Śatakam",
        )
        cls.res = cls.session.result

    def test_01_preprocessing_and_transliteration(self) -> None:
        p = self.res["preprocessing"]
        self.assertGreater(len(p["normalized_text"]), 200)
        self.assertEqual(telugu_to_iso15919("తెలుగు"), "telugu")
        self.assertEqual(telugu_to_iso15919("శ్రీరామ"), "śrīrāma")
        self.assertEqual(telugu_to_iast("కృష్ణుడు"), "kṛṣṇuḍu")
        self.assertIn("shriiraama", telugu_to_roman("శ్రీరామ"))
        self.assertEqual(telugu_to_devanagari("ధర్మము"), "धर्ममु")
        self.assertEqual(telugu_to_kannada("ధర్మము"), "ಧರ್ಮಮು")

        # Structural index addresses like canto.verse.line.word
        first_tok = p["structural_index"]["sample_tokens"][0]
        self.assertEqual(len(first_tok["address"].split(".")), 4)
        self.assertTrue(len(p["variant_spelling_table"]) > 0)

        # Akshara & Laghu/Guru weight check: శ్రీ (U) రా (U) ము (I) డు (I)
        aks = segment_aksharas("శ్రీరాముడు")
        self.assertEqual("".join(a.weight for a in aks), "UUII")
        # Conjunct lengthening: ధ (U before ర్మ) ర్మ (I) ము (I)
        aks2 = segment_aksharas("ధర్మము")
        self.assertEqual("".join(a.weight for a in aks2), "UII")

    def test_02_statistics_zipf_heaps(self) -> None:
        st = self.res["statistics"]
        ov = st["overview"]
        self.assertEqual(ov["cantos"], 3)
        self.assertGreaterEqual(ov["verses"], 15)
        self.assertGreater(ov["tokens"], 150)
        self.assertGreater(ov["ttr"], 0.0)
        self.assertGreater(st["zipf"]["alpha"], 0.0)
        self.assertGreater(st["heaps"]["beta"], 0.0)
        self.assertEqual(len(st["per_canto"]), 3)
        self.assertGreater(ov["dvitva_count"] + ov["samyuktakshara_count"], 10)

    def test_03_lexical_resources(self) -> None:
        lex = self.res["lexical"]
        self.assertTrue(len(lex["frequency_list"]) > 50)
        self.assertTrue(len(lex["index_verborum"]) > 50)
        self.assertTrue(len(lex["reverse_index"]) > 50)
        self.assertTrue(len(lex["lemma_list"]) > 30)
        self.assertTrue(len(lex["hapax_rare"]) > 10)
        self.assertTrue(len(lex["attestations"]) > 50)
        self.assertTrue(len(lex["dispersion"]["items"]) > 10)

        kwic_hits = self.session.kwic("సుమతీ")
        self.assertGreaterEqual(len(kwic_hits), 3)

    def test_04_collocations_and_refrains(self) -> None:
        col = self.res["collocations"]
        self.assertTrue(len(col["bigrams"]) > 10)
        self.assertTrue(len(col["collocation_scores"]) > 10)
        self.assertTrue(len(col["repeated_lines"]) >= 1)
        # Vemana makutam should be detected as exact repeat!
        self.assertTrue(any("విశ్వదాభిరామ" in r["text_a"] for r in col["repeated_lines"]))
        self.assertTrue(len(col["association_graph"]["nodes"]) > 5)

    def test_05_morphology_sandhi_samasa_syntax(self) -> None:
        m = self.res["morphology"]
        self.assertTrue(len(m["pos_distribution"]) >= 4)
        self.assertTrue(len(m["sandhi_splits"]) >= 3)
        self.assertTrue(len(m["compound_decompositions"]) >= 3)
        self.assertTrue(len(m["inflection_tables"]) >= 10)
        self.assertTrue(len(m["karaka_usage"]) >= 2)
        self.assertTrue(len(m["dependency_parses"]) >= 10)

    def test_06_etymology_and_archaic(self) -> None:
        et = self.res["etymology"]
        s = et["summary"]
        total_pct = s["tatsama_pct"] + s["tadbhava_pct"] + s["desya_pct"] + s["anyadesya_pct"]
        self.assertAlmostEqual(total_pct, 100.0, delta=0.5)
        self.assertGreater(s["tatsama_count"], 10)
        self.assertGreater(s["desya_count"], 10)
        self.assertGreaterEqual(s["anyadesya_count"], 1)  # దర్బారు in prose passage
        self.assertTrue(len(et["archaic_forms"]) >= 5)

    def test_07_prosody_vritta_definitions_and_chandassu(self) -> None:
        # Verify every Vṛtta definition's canonical pattern length matches its syllable spec
        for name, vdef in VRITTA_DEFINITIONS.items():
            self.assertEqual(len(vdef["pattern"]), vdef["syllables"], f"Length mismatch in {name}")

        pr = self.res["prosody"]
        self.assertGreaterEqual(pr["summary"]["unique_meters"], 5)
        detected_set = {vs["detected_meter"] for vs in pr["verse_scans"]}
        # Our sample anthology includes Utpalamāla, Śārdūlavikrīḍita, Mattēbhavikrīḍita, Kanda, Āṭaveladi, Tēṭagīti
        self.assertIn("Utpalamāla", detected_set)
        self.assertIn("Śārdūlavikrīḍita", detected_set)
        self.assertIn("Mattēbhavikrīḍita", detected_set)
        self.assertIn("Kanda", detected_set)
        self.assertIn("Āṭaveladi", detected_set)
        self.assertIn("Tēṭagīti", detected_set)

    def test_08_stylometry_and_comparison(self) -> None:
        st = self.res["stylometry"]
        bd = st["burrows_delta"]
        self.assertEqual(len(bd["labels"]), 4)  # 3 cantos + comparison text
        self.assertEqual(len(bd["matrix"]), 4)
        self.assertTrue(len(st["keyness"]) >= 1)
        self.assertIsNotNone(st["intertextual_links"])
        self.assertGreater(st["intertextual_links"]["shared_types"], 0)

    def test_09_semantics_entities_topics_embeddings(self) -> None:
        sem = self.res["semantics"]
        self.assertTrue(len(sem["named_entities"]) >= 4)
        self.assertTrue(len(sem["topic_model"]["topics"]) >= 2)
        self.assertTrue(len(sem["word_embeddings"]["nearest_neighbors"]) >= 5)
        self.assertTrue(len(sem["semantic_fields"]) >= 5)
        self.assertTrue(len(sem["navarasa"]["overall_distribution"]) >= 2)
        self.assertTrue(len(sem["alankara_candidates"]) >= 2)

    def test_10_search_and_exports(self) -> None:
        se = self.session.search_engine
        self.assertGreater(len(se.search_text("*రామ*", mode="wildcard")), 0)
        self.assertGreater(len(se.search_text("^ధర్మ", mode="regex")), 0)
        self.assertGreater(len(se.search_text("sumati", mode="fuzzy", max_distance=2)), 0)
        self.assertGreater(len(se.search_by_meter("Kanda")), 0)
        self.assertGreater(len(se.search_by_rhyme("వేమ", match_type="ending")), 0)

        # Valid TEI-XML
        tei_xml = self.session.to_tei_xml()
        root = ET.fromstring(tei_xml)
        self.assertTrue(root.tag.endswith("TEI"))

        # CoNLL-U
        conllu = self.session.to_conllu()
        self.assertIn("# sent_id = 1.1.1", conllu)
        self.assertIn("\t", conllu)

        # CSV ZIP bundle
        zbytes = self.session.to_csv_zip_bytes()
        with zipfile.ZipFile(io.BytesIO(zbytes), "r") as zf:
            names = zf.namelist()
            self.assertIn("01b_sandhi_viccheda_padaccheda.csv", names)
            self.assertIn("03_word_frequency_surface.csv", names)
            self.assertIn("03b_word_frequency_padaccheda.csv", names)
            self.assertIn("15_glossary.csv", names)
            self.assertIn("16_verse_by_verse_table.csv", names)

        # SQLite export
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = Path(tmp.name)
        try:
            self.session.write_sqlite(str(db_path))
            conn = sqlite3.connect(str(db_path))
            cur = conn.cursor()
            tok_cnt = cur.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
            v_cnt = cur.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
            conn.close()
            self.assertEqual(tok_cnt, len(self.session.doc.tokens))
            self.assertEqual(v_cnt, len(self.session.doc.verses))
        finally:
            if db_path.exists():
                db_path.unlink()

    def test_11_web_api_endpoints(self) -> None:
        client = TestClient(app)
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/api/health").status_code, 200)
        samples_resp = client.get("/api/samples")
        self.assertEqual(samples_resp.status_code, 200)
        self.assertGreaterEqual(len(samples_resp.json()["samples"]), 2)

        an_resp = client.post(
            "/api/analyze",
            json={"text": SAMPLE_MAIN, "title": "API Test", "comparison_text": SAMPLE_COMP},
        )
        self.assertEqual(an_resp.status_code, 200)
        sid = an_resp.json()["session_id"]

        # Search endpoint
        s_resp = client.post("/api/search", json={"session_id": sid, "query": "సుమతీ", "mode": "kwic"})
        self.assertEqual(s_resp.status_code, 200)
        self.assertGreaterEqual(s_resp.json()["count"], 3)

        # Export endpoints
        for fmt in ("tei-xml", "conllu", "csv-zip", "sqlite", "json", "inverted-index"):
            e_resp = client.get(f"/api/export/{sid}/{fmt}")
            self.assertEqual(e_resp.status_code, 200, f"Export failed for {fmt}")
            self.assertGreater(len(e_resp.content), 100)

        # Interactive Sandhi Viccheda API endpoint
        sv_resp = client.post(
            "/api/sandhi-split",
            json={"text": "సంసేవితాంచత్పదాంభోజు నంభోజరాజీ సుహృత్తేజుఁ దేజోజయప్రాభవోద్దాము", "session_id": sid},
        )
        self.assertEqual(sv_resp.status_code, 200)
        pad_words = sv_resp.json()["lines"][0]["padaccheda_words"]
        for expected in ("సంసేవిత", "అంచత్", "పద", "అంభోజ", "రాజీ", "సుహృత్", "తేజః", "జయ", "ప్రాభవ", "ఉద్దాము"):
            self.assertIn(expected, pad_words)

    def test_12_prabandha_sandhi_viccheda_pre_concordance(self) -> None:
        line = "సంసేవితాంచత్పదాంభోజు నంభోజరాజీ సుహృత్తేజుఁ దేజోజయప్రాభవోద్దాము"
        sess = analyze_text(line, title="Prabandha Sandhi Test")
        pad_words = [p.word for p in sess.doc.padaccheda_tokens]
        # Verify exact multi-hop & cross-word decomposition
        self.assertEqual(
            pad_words,
            ["సంసేవిత", "అంచత్", "పద", "అంభోజున్", "అంభోజ", "రాజీ", "సుహృత్", "తేజున్", "తేజః", "జయ", "ప్రాభవ", "ఉద్దాము"],
        )
        # Verify pre-concordance KWIC finds morphemes buried inside the long compounds!
        for target_word, expected_surface in [
            ("ప్రాభవ", "దేజోజయప్రాభవోద్దాము"),
            ("ఉద్దాము", "దేజోజయప్రాభవోద్దాము"),
            ("అంభోజ", "నంభోజరాజీ"),
            ("సుహృత్", "సుహృత్తేజుఁ"),
            ("అంచత్", "సంసేవితాంచత్పదాంభోజు"),
        ]:
            hits = sess.kwic(target_word, use_padaccheda=True)
            self.assertGreaterEqual(len(hits), 1, f"Missing KWIC hit for {target_word}")
            self.assertTrue(any(h["surface_token"] == expected_surface for h in hits))

    def test_13_chandamu_kb_and_enriched_lexicons(self) -> None:
        from telugu_rd.lexicons import ARCHAIC_LEXICON, DESYA_CORE_WORDS, SEMANTIC_FIELDS, TATSAMA_COMMON_STEMS
        from telugu_rd.prosody import load_chandassu_kb

        kb = load_chandassu_kb()
        self.assertEqual(len(kb["meters"]), 381)
        self.assertGreater(len(TATSAMA_COMMON_STEMS), 900)
        self.assertGreater(len(DESYA_CORE_WORDS), 600)
        self.assertGreater(len(ARCHAIC_LEXICON), 500)
        self.assertIn("Prosody & Poetics (ఛందస్సు-కావ్యశాస్త్రం)", SEMANTIC_FIELDS)

        # Verify Mahakkara detection via extended 381-meter KB
        maha = next(m for m in kb["meters"] if m["id"] == "mahaaakkara")
        sess = analyze_text(maha["examples"][0], title="Mahakkara KB Test")
        self.assertEqual(sess.result["prosody"]["verse_scans"][0]["detected_meter"], "మహాక్కర")

    def test_14_expanded_curated_lexicons_and_guards(self) -> None:
        from telugu_rd.etymology import classify_etymology
        from telugu_rd.lexicons import (
            ALANKARA_CUES,
            ALIAS_INDEX,
            AMBIGUOUS_ALIASES,
            CLASSICAL_WORKS,
            ETYMOLOGY_FLAGGED,
            FUNCTION_WORD_CLASSES,
            NAVARASA_INDEX,
            SEMANTIC_INDEX,
            TELUGU_CALENDAR,
            TELUGU_NUMERALS,
            VARGA_CLASSES,
            collation_key,
            consonant_varga,
            modern_normalise,
            yati_maitri,
        )
        from telugu_rd.preprocessing import telugu_to_hk, telugu_to_itrans

        # Section 1-6 helpers & transliteration
        self.assertIn("Kavarga (velar)", VARGA_CLASSES)
        self.assertEqual(consonant_varga("క"), "Kavarga (velar)")
        self.assertTrue(yati_maitri("అ", "ఆ"))
        self.assertTrue(yati_maitri("క", "గ"))
        self.assertFalse(yati_maitri("క", "ప"))
        self.assertEqual(modern_normalise("కొఱకు"), "కొరకు")
        self.assertLess(collation_key("అమ్మ"), collation_key("కమల"))
        self.assertIn("A", telugu_to_itrans("ఆకాశము"))
        self.assertIn("z", telugu_to_hk("శివుడు"))
        self.assertGreaterEqual(len(FUNCTION_WORD_CLASSES), 13)

        # Sections 7-13 structures & indices
        self.assertGreaterEqual(len(CLASSICAL_WORKS), 40)
        self.assertGreaterEqual(len(ALANKARA_CUES), 20)
        self.assertGreaterEqual(len(AMBIGUOUS_ALIASES), 30)
        self.assertIn("కన్ను", ETYMOLOGY_FLAGGED)
        self.assertIn("కృష్ణ", ALIAS_INDEX)
        self.assertIn("కమల", SEMANTIC_INDEX)
        self.assertIn("ప్రేమ", NAVARASA_INDEX)
        self.assertEqual(TELUGU_NUMERALS["శత"], 100)
        self.assertIn("Months (మాసములు)", TELUGU_CALENDAR)

        # Guard check: nominals ending in -ుడు / -మును must NOT be mis-tagged as VERB,
        # and flagged Dravidian / pure Tatsama words must get accurate etymology strata.
        probe = analyze_text("రాముడు పురుషుడు ధర్మమును కన్ను అమ్మ సులభము ఆకాశము అద్దము ఇనాము", title="Lexicon Guard Test")
        toks = {t.normalized: t for t in probe.doc.tokens}
        self.assertNotEqual(toks["రాముడు"].pos, "VERB")
        self.assertNotEqual(toks["పురుషుడు"].pos, "VERB")
        self.assertNotEqual(toks["ధర్మమును"].pos, "VERB")
        self.assertEqual(classify_etymology(toks["కన్ను"])[0], "desya")
        self.assertEqual(classify_etymology(toks["అమ్మ"])[0], "desya")
        self.assertEqual(classify_etymology(toks["సులభము"])[0], "tatsama")
        self.assertEqual(classify_etymology(toks["ఆకాశము"])[0], "tatsama")
        self.assertEqual(classify_etymology(toks["అద్దము"])[0], "tadbhava")
        self.assertEqual(classify_etymology(toks["ఇనాము"])[0], "anyadesya")


if __name__ == "__main__":
    unittest.main()
