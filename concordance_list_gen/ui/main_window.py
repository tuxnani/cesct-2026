"""100% Telugu PySide6 Main Window for Classical Telugu Concordance & Prosody Workbench."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QTextBrowser,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from db.database import LexiconDatabase
from nlp.chandas import METER_OPTIONS_TE, analyze_poem_chandas
from nlp.morphology import (
    ETYMOLOGY_OPTIONS_TE,
    POS_OPTIONS_TE,
    VIBHAKTI_OPTIONS_TE,
    TeluguMorphologyAnalyzer,
)
from ui.dialogs import ChandasInfoDialog, LexiconManagerDialog, LlmSettingsDialog
from ui.word_editor import WordEditorDialog, WordEditorPanel
from utils.exporter import CONCORDANCE_HEADERS_TE, CONCORDANCE_KEYS, export_to_csv, export_to_excel


class ConcordanceMainWindow(QMainWindow):
    """Standalone Classical Telugu Morphological, Prosodic & Concordance Desktop App."""

    def __init__(self, db: LexiconDatabase) -> None:
        super().__init__()
        self.db = db
        self.analyzer = TeluguMorphologyAnalyzer(db)
        self.all_rows: List[Dict[str, Any]] = []
        self.filtered_rows: List[Dict[str, Any]] = []
        self.chandas_result: Dict[str, Any] = {}
        self.sample_poems = db.get_sample_poems()

        self.setWindowTitle("ప్రాచీన తెలుగు పదసూచిక & ఛందోవిశ్లేషణ వేదిక (CESCT)")
        self.resize(1380, 860)

        self._build_menus_and_toolbar()
        self._build_central_layout()
        self._load_initial_sample()

    # ------------------------------------------------------------------
    # Menus & Toolbar (100% Telugu)
    # ------------------------------------------------------------------

    def _build_menus_and_toolbar(self) -> None:
        menubar = self.menuBar()
        file_menu = menubar.addMenu("ఫైల్")
        lex_menu = menubar.addMenu("కోశం && సంధులు")
        chandas_menu = menubar.addMenu("ఛందస్సు")
        help_menu = menubar.addMenu("సహాయం")

        act_new = QAction("కొత్తది", self)
        act_new.triggered.connect(self._clear_workspace)

        act_open = QAction("తెరువు (.txt)", self)
        act_open.triggered.connect(self._open_text_file)

        act_xlsx = QAction("ఎగుమతి - Excel (.xlsx)", self)
        act_xlsx.triggered.connect(self._export_excel)

        act_csv = QAction("ఎగుమతి - CSV (.csv)", self)
        act_csv.triggered.connect(self._export_csv)

        act_exit = QAction("నిష్క్రమించు", self)
        act_exit.triggered.connect(self.close)

        file_menu.addActions([act_new, act_open])
        file_menu.addSeparator()
        file_menu.addActions([act_xlsx, act_csv])
        file_menu.addSeparator()
        file_menu.addAction(act_exit)

        act_lex = QAction("సంధి నియమాల కోశం", self)
        act_lex.triggered.connect(self._open_lexicon_manager)

        act_llm = QAction("AI / API అమరికలు (ఐచ్ఛికం)", self)
        act_llm.triggered.connect(self._open_llm_settings)

        lex_menu.addActions([act_lex, act_llm])

        act_chandas = QAction("ఛందస్సు వివరాలు", self)
        act_chandas.triggered.connect(self._open_chandas_details)
        chandas_menu.addAction(act_chandas)

        act_about = QAction("పరిచయం", self)
        act_about.triggered.connect(self._show_about)
        help_menu.addAction(act_about)

        tb = QToolBar("ప్రధాన సాధనాలు")
        tb.setMovable(False)
        tb.addAction(act_new)
        tb.addAction(act_open)
        tb.addSeparator()
        tb.addAction(act_xlsx)
        tb.addAction(act_csv)
        tb.addSeparator()
        tb.addAction(act_lex)
        tb.addAction(act_chandas)
        tb.addAction(act_llm)
        self.addToolBar(tb)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("సిద్ధంగా ఉంది — పద్యం నమోదు చేసి 'విశ్లేషించు' నొక్కండి.")

    # ------------------------------------------------------------------
    # Main Layout: Top Input + Scansion Bar | Center Table + Right Drawer
    # ------------------------------------------------------------------

    def _build_central_layout(self) -> None:
        central = QWidget()
        root_lay = QVBoxLayout(central)
        root_lay.setSpacing(8)
        root_lay.setContentsMargins(10, 8, 10, 8)

        # --- Top Pane: Poem Input + Meter Selector + Scansion Bar ---
        top_group = QGroupBox("పద్య నమోదు & ఛందస్సు (లఘువు I / గురువు U) పరిశీలన")
        top_lay = QVBoxLayout(top_group)
        top_lay.setSpacing(8)

        ctrl_row = QHBoxLayout()
        ctrl_row.addWidget(QLabel("నమూనా పద్యం:"))
        self.sample_combo = QComboBox()
        self.sample_combo.setMinimumWidth(280)
        for sp in self.sample_poems:
            self.sample_combo.addItem(sp["title"])
        self.sample_combo.currentIndexChanged.connect(self._on_sample_selected)
        ctrl_row.addWidget(self.sample_combo)

        ctrl_row.addWidget(QLabel("ఛందస్సు:"))
        self.meter_combo = QComboBox()
        self.meter_combo.addItems(METER_OPTIONS_TE)
        ctrl_row.addWidget(self.meter_combo)

        self.group_root_chk = QCheckBox("మూలపద సమూహీకరణ")
        self.group_root_chk.setToolTip("ఒకే మూలపద రూపాలను కలిపి చూపించు")
        ctrl_row.addWidget(self.group_root_chk)

        self.alpha_sort_chk = QCheckBox("అకారాది క్రమం")
        self.alpha_sort_chk.setChecked(True)
        ctrl_row.addWidget(self.alpha_sort_chk)

        ctrl_row.addStretch()

        self.analyze_btn = QPushButton("విశ్లేషించు")
        self.analyze_btn.setObjectName("analyzeBtn")
        self.analyze_btn.clicked.connect(self.run_analysis)
        ctrl_row.addWidget(self.analyze_btn)
        top_lay.addLayout(ctrl_row)

        input_split = QSplitter(Qt.Orientation.Horizontal)

        self.poem_input = QPlainTextEdit()
        self.poem_input.setObjectName("poemInput")
        self.poem_input.setPlaceholderText("ఇక్కడ ప్రాచీన తెలుగు పద్యాన్ని నమోదు చేయండి...")
        self.poem_input.setMinimumHeight(135)
        self.poem_input.setMaximumHeight(190)

        self.scansion_view = QTextBrowser()
        self.scansion_view.setObjectName("scansionView")
        self.scansion_view.setMinimumHeight(135)
        self.scansion_view.setMaximumHeight(190)

        input_split.addWidget(self.poem_input)
        input_split.addWidget(self.scansion_view)
        input_split.setSizes([640, 680])
        top_lay.addWidget(input_split)

        root_lay.addWidget(top_group)

        # --- Bottom Workspace: Center Concordance Table + Right Word Editor Drawer ---
        main_split = QSplitter(Qt.Orientation.Horizontal)

        # Center Concordance Table Group
        table_group = QGroupBox("అకారాది పదసూచిక (Concordance Table)")
        table_lay = QVBoxLayout(table_group)

        filter_row = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("పదము, అర్థము లేదా సంధి ద్వారా వెతకండి...")
        self.search_box.textChanged.connect(self._apply_filters)

        self.pos_filter = QComboBox()
        self.pos_filter.addItems(["అన్ని విభాగాలు"] + POS_OPTIONS_TE)
        self.pos_filter.currentTextChanged.connect(self._apply_filters)

        self.vib_filter = QComboBox()
        self.vib_filter.addItems(["అన్ని విభక్తులు"] + [v for v in VIBHAKTI_OPTIONS_TE if v != "—"])
        self.vib_filter.currentTextChanged.connect(self._apply_filters)

        self.etym_filter = QComboBox()
        self.etym_filter.addItems(["అన్ని వ్యుత్పత్తులు"] + ETYMOLOGY_OPTIONS_TE)
        self.etym_filter.currentTextChanged.connect(self._apply_filters)

        self.count_lbl = QLabel("మొత్తం పదాలు: 0")
        self.count_lbl.setStyleSheet("font-weight:700; color:#1D3557;")

        filter_row.addWidget(self.search_box, 2)
        filter_row.addWidget(self.pos_filter, 1)
        filter_row.addWidget(self.vib_filter, 1)
        filter_row.addWidget(self.etym_filter, 1)
        filter_row.addWidget(self.count_lbl)
        table_lay.addLayout(filter_row)

        self.table = QTableWidget(0, len(CONCORDANCE_HEADERS_TE))
        self.table.setHorizontalHeaderLabels(CONCORDANCE_HEADERS_TE)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)

        col_widths = [130, 210, 125, 100, 120, 120, 100, 145, 220, 195]
        for idx, w in enumerate(col_widths):
            self.table.setColumnWidth(idx, w)

        self.table.itemSelectionChanged.connect(self._on_row_selected)
        self.table.cellDoubleClicked.connect(self._on_row_double_clicked)
        table_lay.addWidget(self.table)

        legend_lbl = QLabel(
            "సూచన: లేత పసుపు రంగు = తక్కువ విశ్వసనీయత (సవరణ సూచితం) · "
            "లేత ఆకుపచ్చ = వినియోగదారు కోశంలో భద్రపరచినది · "
            "ఏదైనా వరుసపై డబుల్-క్లిక్ చేసి వివరంగా సవరించవచ్చు."
        )
        legend_lbl.setStyleSheet("color:#5F6675; font-size:9pt;")
        table_lay.addWidget(legend_lbl)

        # Right Drawer: Word Editor & Sandhi Details
        editor_group = QGroupBox("పద సవరణ & సంధి వివరాలు")
        ed_lay = QVBoxLayout(editor_group)
        self.word_editor = WordEditorPanel(self.db, self)
        self.word_editor.entry_saved.connect(self._on_editor_saved)
        ed_lay.addWidget(self.word_editor)

        main_split.addWidget(table_group)
        main_split.addWidget(editor_group)
        main_split.setSizes([960, 380])
        root_lay.addWidget(main_split, 1)

        self.setCentralWidget(central)

    # ------------------------------------------------------------------
    # Core Actions & Analysis
    # ------------------------------------------------------------------

    def _load_initial_sample(self) -> None:
        if self.sample_poems:
            self._on_sample_selected(0)
            self.run_analysis()

    def _on_sample_selected(self, index: int) -> None:
        if 0 <= index < len(self.sample_poems):
            sp = self.sample_poems[index]
            self.poem_input.setPlainText(sp["text"])
            m_idx = self.meter_combo.findText(sp["meter"])
            if m_idx >= 0:
                self.meter_combo.setCurrentIndex(m_idx)

    def _clear_workspace(self) -> None:
        self.poem_input.clear()
        self.scansion_view.clear()
        self.all_rows = []
        self.filtered_rows = []
        self.table.setRowCount(0)
        self.count_lbl.setText("మొత్తం పదాలు: 0")
        self.word_editor.set_enabled_fields(False)
        self.status_bar.showMessage("కొత్త పద్యం కోసం సిద్ధంగా ఉంది.")

    def _open_text_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "తెలుగు పద్య ఫైల్ తెరువు", "", "టెక్స్ట్ ఫైళ్ళు (*.txt);;అన్ని ఫైళ్ళు (*.*)"
        )
        if not path:
            return
        try:
            text = Path(path).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = Path(path).read_text(encoding="utf-16", errors="replace")
        self.poem_input.setPlainText(text)
        self.run_analysis()

    def run_analysis(self) -> None:
        raw_text = self.poem_input.toPlainText().strip()
        if not raw_text:
            QMessageBox.warning(self, "హెచ్చరిక", "దయచేసి విశ్లేషించడానికి ముందు తెలుగు పద్యాన్ని నమోదు చేయండి.")
            return

        self.analyzer.reload_lexicon()
        selected_meter = self.meter_combo.currentText()
        self.chandas_result = analyze_poem_chandas(raw_text, selected_meter=selected_meter)
        self._render_scansion_bar(self.chandas_result)

        use_llm = self.db.get_setting("llm_enabled", "0") == "1"
        self.all_rows = self.analyzer.analyze_poem(
            raw_text,
            group_by_root=self.group_root_chk.isChecked(),
            alphabetical=self.alpha_sort_chk.isChecked(),
            use_llm=use_llm,
        )
        self._apply_filters()

        self.status_bar.showMessage(
            f"విశ్లేషణ పూర్తయింది — ఛందస్సు: {self.chandas_result.get('meter', '—')} | "
            f"పదాలు: {len(self.all_rows)} | యతి: {self.chandas_result.get('yati_summary', '—')} | "
            f"ప్రాస: {self.chandas_result.get('prasa_status', '—')}"
        )

    def _render_scansion_bar(self, ch: Dict[str, Any]) -> None:
        if not ch or not ch.get("lines"):
            self.scansion_view.setHtml("<p style='color:#64748B;'>ఛందస్సు వివరాలు లేవు.</p>")
            return

        parts = [
            f"<div style='margin-bottom:6px;'>"
            f"<b style='color:#1D3557;font-size:11pt;'>ఛందస్సు: {ch['meter']}</b> "
            f"<span style='color:#B83B2A;font-weight:600;'>({int(ch['confidence'] * 100)}%)</span> &nbsp;|&nbsp; "
            f"<b>యతి:</b> {ch['yati_summary']} &nbsp;|&nbsp; "
            f"<b>ప్రాస:</b> {ch['prasa_status']} ({ch['prasa_detail']})"
            f"</div>"
        ]
        for ln in ch["lines"]:
            pills = []
            for ak in ln["aksharas"]:
                if ak["weight"] == "U":
                    bg, fg = "#FEF3C7", "#92400E"
                else:
                    bg, fg = "#E0F2FE", "#0369A1"
                pills.append(
                    f"<span style='background:{bg};color:{fg};padding:1px 4px;margin:1px;"
                    f"border-radius:3px;font-weight:600;'>{ak['text']}<sub>{ak['weight']}</sub></span>"
                )
            ganas_txt = " · ".join(ln["ganas"])
            parts.append(
                f"<div style='margin-bottom:5px;line-height:1.75;'>"
                f"<b>పాదం {ln['line_num']}</b> ({ln['akshara_count']} అక్ష / {ln['matra_count']} మా): "
                f"{' '.join(pills)}<br/>"
                f"<span style='color:#475569;font-size:9pt;'>గణములు: {ganas_txt} &nbsp;|&nbsp; యతి: {ln['yati_status']}</span>"
                f"</div>"
            )
        self.scansion_view.setHtml("".join(parts))

    def _apply_filters(self) -> None:
        q = self.search_box.text().strip().lower()
        pos_f = self.pos_filter.currentText()
        vib_f = self.vib_filter.currentText()
        etym_f = self.etym_filter.currentText()

        filtered = []
        for r in self.all_rows:
            if pos_f != "అన్ని విభాగాలు" and r.get("pos") != pos_f:
                continue
            if vib_f != "అన్ని విభక్తులు" and r.get("vibhakti") != vib_f:
                continue
            if etym_f != "అన్ని వ్యుత్పత్తులు" and r.get("etymology") != etym_f:
                continue
            if q:
                blob = " ".join(str(r.get(k, "")) for k in CONCORDANCE_KEYS).lower()
                if q not in blob:
                    continue
            filtered.append(r)

        self.filtered_rows = filtered
        self._populate_table(filtered)

    def _populate_table(self, rows: List[Dict[str, Any]]) -> None:
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))

        low_conf_bg = QColor("#FFF8E1")
        verified_bg = QColor("#ECFDF5")

        for r_idx, row in enumerate(rows):
            is_verified = row.get("is_user_verified", False)
            is_low = (not is_verified) and row.get("confidence", 1.0) < 0.70

            for c_idx, key in enumerate(CONCORDANCE_KEYS):
                val = str(row.get(key, ""))
                item = QTableWidgetItem(val)
                item.setData(Qt.ItemDataRole.UserRole, row.get("lookup_word", row.get("word", "")))
                if is_verified:
                    item.setBackground(verified_bg)
                elif is_low:
                    item.setBackground(low_conf_bg)
                    item.setToolTip("తక్కువ విశ్వసనీయత — సవరించడానికి క్లిక్ చేయండి లేదా డబుల్-క్లిక్ చేయండి")
                self.table.setItem(r_idx, c_idx, item)
            self.table.setRowHeight(r_idx, 38)

        self.table.setSortingEnabled(True)
        self.count_lbl.setText(f"మొత్తం పదాలు: {len(rows)} / {len(self.all_rows)}")

    def _find_row_by_lookup(self, lookup_word: str) -> Dict[str, Any] | None:
        for r in self.all_rows:
            if (r.get("lookup_word") or r.get("word")) == lookup_word:
                return r
        return None

    def _on_row_selected(self) -> None:
        cur_row = self.table.currentRow()
        if cur_row < 0:
            return
        item = self.table.item(cur_row, 0)
        if not item:
            return
        lookup = item.data(Qt.ItemDataRole.UserRole)
        row_data = self._find_row_by_lookup(lookup)
        if row_data:
            self.word_editor.load_row(row_data)

    def _on_row_double_clicked(self, row_idx: int, _col_idx: int) -> None:
        item = self.table.item(row_idx, 0)
        if not item:
            return
        lookup = item.data(Qt.ItemDataRole.UserRole)
        row_data = self._find_row_by_lookup(lookup)
        if not row_data:
            return
        dlg = WordEditorDialog(self.db, row_data, self)
        if dlg.exec() and dlg.saved_entry:
            self._apply_edited_entry(dlg.saved_entry, dlg.persisted)

    def _on_editor_saved(self, entry: Dict[str, Any], persisted: bool) -> None:
        self._apply_edited_entry(entry, persisted)
        if persisted:
            self.status_bar.showMessage(f"'{entry['word']}' SQLite కోశంలో శాశ్వతంగా భద్రపరచబడింది.")
        else:
            self.status_bar.showMessage(f"'{entry['word']}' ప్రస్తుత పట్టికలో నవీకరించబడింది.")

    def _apply_edited_entry(self, entry: Dict[str, Any], persisted: bool) -> None:
        target = entry["word"]
        for r in self.all_rows:
            if (r.get("lookup_word") or r.get("word")) == target:
                for k in (
                    "root", "meaning", "pos", "etymology", "gender", "tense", "number",
                    "vibhakti", "sandhi_split", "sandhi_rule", "padabandham",
                    "compound_sandhi", "confidence", "is_user_verified",
                ):
                    r[k] = entry[k]
                if not persisted:
                    r["is_user_verified"] = False
        if persisted:
            self.analyzer.reload_lexicon()
        self._apply_filters()

    # ------------------------------------------------------------------
    # Export & Dialogs
    # ------------------------------------------------------------------

    def _export_excel(self) -> None:
        if not self.filtered_rows:
            QMessageBox.information(self, "సమాచారం", "ఎగుమతి చేయడానికి పట్టికలో పదాలు లేవు.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Excel ఫైల్‌గా ఎగుమతి చేయి", "తెలుగు_పదసూచిక.xlsx", "Excel ఫైళ్ళు (*.xlsx)"
        )
        if not path:
            return
        meter_txt = (
            f"ఛందస్సు: {self.chandas_result.get('meter', '—')} | "
            f"యతి: {self.chandas_result.get('yati_summary', '—')} | "
            f"ప్రాస: {self.chandas_result.get('prasa_status', '—')}"
        )
        export_to_excel(self.filtered_rows, path, poem_text=self.poem_input.toPlainText(), meter_info=meter_txt)
        QMessageBox.information(self, "విజయవంతం", f"Excel ఫైల్ భద్రపరచబడింది:\n{path}")

    def _export_csv(self) -> None:
        if not self.filtered_rows:
            QMessageBox.information(self, "సమాచారం", "ఎగుమతి చేయడానికి పట్టికలో పదాలు లేవు.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "CSV ఫైల్‌గా ఎగుమతి చేయి", "తెలుగు_పదసూచిక.csv", "CSV ఫైళ్ళు (*.csv)"
        )
        if not path:
            return
        export_to_csv(self.filtered_rows, path)
        QMessageBox.information(self, "విజయవంతం", f"UTF-8 BOM CSV ఫైల్ భద్రపరచబడింది:\n{path}")

    def _open_lexicon_manager(self) -> None:
        dlg = LexiconManagerDialog(self.db, self)
        dlg.exec()
        self.analyzer.reload_lexicon()
        self.word_editor.refresh_rules()

    def _open_chandas_details(self) -> None:
        dlg = ChandasInfoDialog(self.chandas_result, self)
        dlg.exec()

    def _open_llm_settings(self) -> None:
        dlg = LlmSettingsDialog(self.db, self)
        dlg.exec()

    def _show_about(self) -> None:
        QMessageBox.information(
            self,
            "పరిచయం — CESCT తెలుగు పదసూచిక",
            "ప్రాచీన తెలుగు పదసూచిక & ఛందోవిశ్లేషణ వేదిక (v1.0)\n\n"
            "• ప్రాచీన తెలుగు పద్యాల ఛందస్సు, లఘు-గురు గణ విభజన\n"
            "• సంధి విచ్ఛేదము, సమాస-పదబంధ గుర్తింపు\n"
            "• 10 నిలువు వరుసల అకారాది పదసూచిక (Concordance)\n"
            "• SQLite వినియోగదారు కోశం & Excel / CSV ఎగుమతి\n"
            "• అంతర్నిర్మిత Noto Telugu ఫాంట్లు (PySide6 / Qt6 HarfBuzz)",
        )
