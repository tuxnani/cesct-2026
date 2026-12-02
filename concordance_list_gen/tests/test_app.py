"""Automated verification tests for the Telugu Concordance Desktop App (fonts, SQLite, NLP, UI, Excel/CSV)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PySide6.QtWidgets import QApplication

from db.database import LexiconDatabase
from main import load_embedded_telugu_fonts
from nlp.chandas import analyze_poem_chandas
from nlp.morphology import TeluguMorphologyAnalyzer
from ui.main_window import ConcordanceMainWindow
from utils.exporter import CONCORDANCE_HEADERS_TE, export_to_csv, export_to_excel


class TestTeluguConcordanceApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.db = LexiconDatabase(db_path=Path(cls.tmp_dir.name) / "test_lexicon.db")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp_dir.cleanup()

    def test_01_embedded_noto_fonts_load(self) -> None:
        sans, serif = load_embedded_telugu_fonts()
        self.assertIn("Noto", sans, f"Expected Noto Sans Telugu, got {sans}")
        self.assertIn("Noto", serif, f"Expected Noto Serif Telugu, got {serif}")

    def test_02_chandas_meters_and_weights(self) -> None:
        poems = {p["title"]: p for p in self.db.get_sample_poems()}
        # Test all 7 meters: Kanda, Utpalamala, Campakamala, Shardulam, Mattebham, Ataveladi, Tetagiti
        for title_sub, expected_meter in [
            ("సుమతీ", "కందం"),
            ("ఉత్పలమాల", "ఉత్పలమాల"),
            ("చంపకమాల", "చంపకమాల"),
            ("మహాభారతము", "శార్దూలం"),
            ("గజేంద్ర", "మత్తేభం"),
            ("వేమన", "ఆటవెలది"),
            ("తేటగీతి", "తేటగీతి"),
        ]:
            poem = next(p for k, p in poems.items() if title_sub in k)
            res = analyze_poem_chandas(poem["text"])
            self.assertEqual(res["meter"], expected_meter, f"Failed meter on {poem['title']}")
            self.assertGreaterEqual(len(res["lines"]), 4)

    def test_03_sandhi_and_10_col_concordance(self) -> None:
        analyzer = TeluguMorphologyAnalyzer(self.db)
        prabandha = "సంసేవితాంచత్పదాంభోజు నంభోజరాజీ సుహృత్తేజుఁ దేజోజయప్రాభవోద్దాము"
        rows = analyzer.analyze_poem(prabandha)
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertIn("పాదం 1,", r["position_index"])
            self.assertNotEqual(r["compound_sandhi"], "—")

        # Test user override persistence
        custom = {
            "word": "పరీక్షపదము",
            "root": "పరీక్ష",
            "meaning": "వినియోగదారు నిర్వచనము",
            "pos": "నామవాచకము",
            "etymology": "తత్సమము",
            "gender": "నపుంసకలింగము",
            "tense": "వర్తించదు",
            "number": "ఏకవచనము",
            "vibhakti": "ప్రథమా విభక్తి",
            "sandhi_split": "పరీక్ష + పదము",
            "sandhi_rule": "సమాస సంయోగము",
            "padabandham": "తత్పురుష సమాసము",
        }
        self.db.upsert_word_entry(custom, is_user_defined=1)
        analyzer.reload_lexicon()
        out = analyzer.analyze_poem("పరీక్షపదము")
        self.assertEqual(out[0]["meaning"], "వినియోగదారు నిర్వచనము")
        self.assertTrue(out[0]["is_user_verified"])

    def test_04_exports_excel_and_csv(self) -> None:
        analyzer = TeluguMorphologyAnalyzer(self.db)
        poem = self.db.get_sample_poems()[0]["text"]
        rows = analyzer.analyze_poem(poem)

        xlsx_path = Path(self.tmp_dir.name) / "out.xlsx"
        csv_path = Path(self.tmp_dir.name) / "out.csv"
        export_to_excel(rows, xlsx_path, poem_text=poem, meter_info="కందం")
        export_to_csv(rows, csv_path)

        self.assertTrue(xlsx_path.exists() and xlsx_path.stat().st_size > 3000)
        csv_bytes = csv_path.read_bytes()
        self.assertTrue(csv_bytes.startswith(b"\xef\xbb\xbf"), "CSV must have UTF-8 BOM")
        csv_text = csv_bytes.decode("utf-8-sig")
        for hdr in CONCORDANCE_HEADERS_TE:
            self.assertIn(hdr, csv_text)

    def test_05_pyside6_main_window_instantiation(self) -> None:
        win = ConcordanceMainWindow(self.db)
        self.assertEqual(win.table.columnCount(), 10)
        self.assertGreater(win.table.rowCount(), 0)
        for col_idx, expected_hdr in enumerate(CONCORDANCE_HEADERS_TE):
            self.assertEqual(win.table.horizontalHeaderItem(col_idx).text(), expected_hdr)
        win.close()

    def test_06_extended_chandamu_kb_akkaras_ragadas(self) -> None:
        from nlp.chandas import get_all_meter_catalog

        catalog = get_all_meter_catalog()
        self.assertEqual(len(catalog), 381)

        # Verify Mahakkara (Surya + 5 Indra + Chandra!) and Hamsagati Ragada (Matra [5,5,3,3])
        maha = next(m for m in catalog if m["id"] == "mahaaakkara")
        r1 = analyze_poem_chandas(maha["examples"][0])
        self.assertEqual(r1["meter"], "మహాక్కర")

        ragada = next(m for m in catalog if m["id"] == "haMsagatiragaDa")
        r2 = analyze_poem_chandas(ragada["examples"][0])
        self.assertIn("రగడ", r2["meter"])


if __name__ == "__main__":
    unittest.main()
