"""100% Telugu Dialogs: Sandhi/Lexicon Manager, Chandas Details, and optional LLM API settings."""

from __future__ import annotations

from typing import Any, Dict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from db.database import LexiconDatabase
from nlp.chandas import UPAJATI_DESCRIPTIONS, VRITTA_SPECS, get_all_meter_catalog


class LexiconManagerDialog(QDialog):
    """Manage SQLite Lexicon entries, Classical Telugu Sandhi rules, and Vibhakti suffixes."""

    def __init__(self, db: LexiconDatabase, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("సంధి నియమాల కోశం & పదకోశ నిర్వహణ")
        self.resize(920, 620)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        tabs = QTabWidget()

        # Tab 1: Lexicon Words
        w_tab = QWidget()
        w_lay = QVBoxLayout(w_tab)
        bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("పదం, అర్థం లేదా సంధి పేరు ద్వారా వెతకండి...")
        self.search_input.textChanged.connect(self._load_words)
        del_btn = QPushButton("ఎంచుకున్న పదం తొలగించు")
        del_btn.clicked.connect(self._delete_selected_word)
        bar.addWidget(self.search_input)
        bar.addWidget(del_btn)
        w_lay.addLayout(bar)

        self.word_table = QTableWidget(0, 8)
        self.word_table.setHorizontalHeaderLabels([
            "పదము", "మూలపదము", "అర్థము", "వ్యాకరణ విభాగము",
            "వ్యుత్పత్తి", "విభక్తి", "విడదీత / సంధి", "మూలం",
        ])
        self.word_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.word_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.word_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        w_lay.addWidget(self.word_table)
        tabs.addTab(w_tab, "పదకోశం (SQLite)")

        # Tab 2: Sandhi Rules
        r_tab = QWidget()
        r_lay = QVBoxLayout(r_tab)
        self.rules_table = QTableWidget(0, 4)
        self.rules_table.setHorizontalHeaderLabels(["సంధి పేరు", "వర్గము", "సూత్రము", "ఉదాహరణము"])
        self.rules_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.rules_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        r_lay.addWidget(self.rules_table)

        add_box = QHBoxLayout()
        self.new_rule_name = QLineEdit()
        self.new_rule_name.setPlaceholderText("కొత్త సంధి పేరు")
        self.new_rule_cat = QComboBox()
        self.new_rule_cat.addItems(["తెలుగు సంధి", "సంస్కృత సంధి", "వినియోగదారు నియమము"])
        self.new_rule_formula = QLineEdit()
        self.new_rule_formula.setPlaceholderText("సూత్ర వివరణ")
        self.new_rule_ex = QLineEdit()
        self.new_rule_ex.setPlaceholderText("ఉదాహరణము")
        add_btn = QPushButton("నియమము చేర్చు")
        add_btn.setObjectName("saveDbBtn")
        add_btn.clicked.connect(self._add_rule)
        for w in (self.new_rule_name, self.new_rule_cat, self.new_rule_formula, self.new_rule_ex, add_btn):
            add_box.addWidget(w)
        r_lay.addLayout(add_box)
        tabs.addTab(r_tab, "సంధి నియమాలు")

        # Tab 3: Vibhakti Suffixes
        v_tab = QWidget()
        v_lay = QVBoxLayout(v_tab)
        self.vib_table = QTableWidget(0, 4)
        self.vib_table.setHorizontalHeaderLabels(["ప్రత్యయము", "విభక్తి", "వచన సూచన", "ఉదాహరణములు"])
        self.vib_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.vib_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v_lay.addWidget(self.vib_table)
        tabs.addTab(v_tab, "విభక్తి ప్రత్యయాలు")

        layout.addWidget(tabs)
        close_btn = QPushButton("మూసివేయి")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self._load_words()
        self._load_rules()
        self._load_vibhaktis()

    def _load_words(self) -> None:
        rows = self.db.get_all_lexicon_entries(self.search_input.text())
        self.word_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            vals = [
                r["word"], r["root"], r["meaning"], r["pos"], r["etymology"], r["vibhakti"],
                f"{r['sandhi_split']} ({r['sandhi_rule']})" if r["sandhi_split"] else "—",
                "వినియోగదారు" if r["is_user_defined"] else "ప్రాథమిక కోశం",
            ]
            for j, v in enumerate(vals):
                self.word_table.setItem(i, j, QTableWidgetItem(str(v)))
            self.word_table.setRowHeight(i, 32)

    def _delete_selected_word(self) -> None:
        row = self.word_table.currentRow()
        if row < 0:
            return
        word = self.word_table.item(row, 0).text()
        self.db.delete_word_entry(word)
        self._load_words()

    def _load_rules(self) -> None:
        rules = self.db.get_sandhi_rules()
        self.rules_table.setRowCount(len(rules))
        for i, r in enumerate(rules):
            for j, k in enumerate(("rule_name", "category", "formula", "example")):
                self.rules_table.setItem(i, j, QTableWidgetItem(str(r[k])))
            self.rules_table.setRowHeight(i, 36)

    def _add_rule(self) -> None:
        name = self.new_rule_name.text().strip()
        if not name:
            QMessageBox.warning(self, "హెచ్చరిక", "దయచేసి సంధి పేరును నమోదు చేయండి.")
            return
        self.db.add_sandhi_rule(
            name,
            self.new_rule_cat.currentText(),
            self.new_rule_formula.text().strip() or "—",
            self.new_rule_ex.text().strip() or "—",
        )
        self.new_rule_name.clear()
        self.new_rule_formula.clear()
        self.new_rule_ex.clear()
        self._load_rules()

    def _load_vibhaktis(self) -> None:
        vibs = self.db.get_vibhakti_suffixes()
        self.vib_table.setRowCount(len(vibs))
        for i, v in enumerate(vibs):
            for j, k in enumerate(("suffix", "vibhakti_name", "number_hint", "example")):
                self.vib_table.setItem(i, j, QTableWidgetItem(str(v[k])))
            self.vib_table.setRowHeight(i, 30)


class ChandasInfoDialog(QDialog):
    """Detailed Classical Telugu Chandas audit & searchable 381-meter reference guide."""

    def __init__(self, chandas_result: Dict[str, Any] | None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("ఛందస్సు వివరాలు & 381 ఛందస్సుల కోశం")
        self.resize(900, 620)
        layout = QVBoxLayout(self)

        tabs = QTabWidget()

        # Tab 1: Current Poem Audit
        audit_tab = QWidget()
        a_lay = QVBoxLayout(audit_tab)
        browser = QTextBrowser()
        html = []
        if chandas_result and chandas_result.get("lines"):
            html.append("<h2 style='color:#B83B2A;'>ప్రస్తుత పద్య గణ విభజన</h2>")
            html.append(
                f"<p><b>గుర్తించిన ఛందస్సు:</b> {chandas_result['meter']} "
                f"({chandas_result.get('subtype', '')} · విశ్వసనీయత: {int(chandas_result['confidence'] * 100)}%)<br/>"
                f"<b>యతి పరిశీలన:</b> {chandas_result['yati_summary']}<br/>"
                f"<b>ప్రాస పరిశీలన:</b> {chandas_result['prasa_status']} — {chandas_result['prasa_detail']}<br/>"
                f"<b>కోశంలోని మొత్తం ఛందస్సులు:</b> {chandas_result.get('kb_meter_count', 381)}</p>"
            )
            for ln in chandas_result["lines"]:
                ganas = " | ".join(ln["ganas"])
                html.append(
                    f"<div style='margin-bottom:8px;padding:6px;background:#FBF8F1;border:1px solid #DDD4BE;'>"
                    f"<b>పాదం {ln['line_num']}:</b> {ln['text']}<br/>"
                    f"<b>గణములు:</b> {ganas} &nbsp;|&nbsp; <b>అక్షరాలు:</b> {ln['akshara_count']} &nbsp;|&nbsp; <b>మాత్రలు:</b> {ln['matra_count']}<br/>"
                    f"<b>యతి:</b> {ln['yati_status']}</div>"
                )
            html.append("<hr/>")
        html.append("<h2 style='color:#1D3557;'>ప్రధాన తెలుగు ఛందస్సు లక్షణములు</h2><ul>")
        for name, spec in VRITTA_SPECS.items():
            html.append(f"<li><b>{name}</b>: {spec['description']}</li>")
        for name, desc in UPAJATI_DESCRIPTIONS.items():
            html.append(f"<li><b>{name}</b>: {desc}</li>")
        html.append("</ul>")
        browser.setHtml("".join(html))
        a_lay.addWidget(browser)
        tabs.addTab(audit_tab, "ప్రస్తుత పద్య పరిశీలన")

        # Tab 2: Full Searchable 381-Meter Catalog
        cat_tab = QWidget()
        c_lay = QVBoxLayout(cat_tab)
        self.all_meters = get_all_meter_catalog()
        self.meter_search = QLineEdit()
        self.meter_search.setPlaceholderText("381 ఛందస్సులలో వెతకండి (ఉదా: మహాక్కర, రగడ, దండకము, ఉత్పలమాల, కందం)...")
        self.meter_search.textChanged.connect(self._populate_meter_catalog)
        c_lay.addWidget(self.meter_search)

        self.meter_table = QTableWidget(0, 7)
        self.meter_table.setHorizontalHeaderLabels([
            "ఛందస్సు పేరు", "విభాగము", "ఛందస్సు వర్గము (26)", "ప్రస్తార సంఖ్య", "పాదములు", "ప్రాస", "లక్షణ వివరణ"
        ])
        self.meter_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.meter_table.horizontalHeader().setStretchLastSection(True)
        self.meter_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        c_lay.addWidget(self.meter_table)
        tabs.addTab(cat_tab, f"సంపూర్ణ ఛందస్సు కోశం ({len(self.all_meters)})")

        layout.addWidget(tabs)
        close_btn = QPushButton("మూసివేయి")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self._populate_meter_catalog()

    def _populate_meter_catalog(self) -> None:
        q = self.meter_search.text().strip().lower()
        rows = [
            m for m in self.all_meters
            if not q
            or q in m["name"].lower()
            or q in m.get("chandas_class", "").lower()
            or q in m["padyam_subtype"].lower()
            or q in " ".join(m.get("aliases", [])).lower()
            or q in m.get("rule_text", "").lower()
        ]
        self.meter_table.setRowCount(len(rows))
        for i, m in enumerate(rows):
            vals = [
                m["name"], m["padyam_type"], m.get("chandas_class", m["padyam_subtype"]),
                str(m.get("prastara_num") or "—"), str(m.get("lines", "")),
                "కలదు" if m.get("prasa") else "ఐచ్ఛికం",
                m.get("rule_text", "")[:180],
            ]
            for j, v in enumerate(vals):
                self.meter_table.setItem(i, j, QTableWidgetItem(v))
            self.meter_table.setRowHeight(i, 32)


class LlmSettingsDialog(QDialog):
    """Optional external LLM/API hook configuration dialog (offline fallback by default)."""

    def __init__(self, db: LexiconDatabase, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("ఐచ్ఛిక AI / API అమరికలు (ఆఫ్‌లైన్ సదుపాయంతో)")
        self.resize(520, 290)

        layout = QVBoxLayout(self)
        note = QLabel(
            "ఇది పూర్తిగా ఐచ్ఛికం. కోశంలో లేని అరుదైన పదాల విశ్లేషణకు OpenAI-అనుకూల API ను "
            "అనుసంధానించవచ్చు. ఇంటర్నెట్ లేకపోయినా అనువర్తనం పూర్తిగా ఆఫ్‌లైన్‌లో పనిచేస్తుంది."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color:#5F6675;")
        layout.addWidget(note)

        form = QFormLayout()
        self.enabled_chk = QCheckBox("అరుదైన పదాలకు AI / API సహాయం ఉపయోగించు")
        self.enabled_chk.setChecked(db.get_setting("llm_enabled", "0") == "1")

        self.endpoint_edit = QLineEdit(db.get_setting("llm_endpoint", "https://api.openai.com/v1/chat/completions"))
        self.model_edit = QLineEdit(db.get_setting("llm_model", "gpt-4o-mini"))
        self.key_edit = QLineEdit(db.get_setting("llm_api_key", ""))
        self.key_edit.setEchoMode(QLineEdit.EchoMode.Password)

        form.addRow("", self.enabled_chk)
        form.addRow("API చిరునామా (URL):", self.endpoint_edit)
        form.addRow("మోడల్ పేరు:", self.model_edit)
        form.addRow("API కీ:", self.key_edit)
        layout.addLayout(form)

        btns = QHBoxLayout()
        save_btn = QPushButton("భద్రపరచు")
        save_btn.setObjectName("saveDbBtn")
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton("రద్దు చేయి")
        cancel_btn.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _save(self) -> None:
        self.db.set_setting("llm_enabled", "1" if self.enabled_chk.isChecked() else "0")
        self.db.set_setting("llm_endpoint", self.endpoint_edit.text().strip())
        self.db.set_setting("llm_model", self.model_edit.text().strip())
        self.db.set_setting("llm_api_key", self.key_edit.text().strip())
        QMessageBox.information(self, "భద్రపరచబడింది", "API అమరికలు భద్రపరచబడ్డాయి.")
        self.accept()
