"""100% Telugu Word Editor & Sandhi/Samasa Disambiguation Panel + Modal Dialog."""

from __future__ import annotations

from typing import Any, Dict, List

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from db.database import LexiconDatabase
from nlp.morphology import (
    ETYMOLOGY_OPTIONS_TE,
    GENDER_OPTIONS_TE,
    NUMBER_OPTIONS_TE,
    PADABANDHAM_OPTIONS_TE,
    POS_OPTIONS_TE,
    TENSE_OPTIONS_TE,
    VIBHAKTI_OPTIONS_TE,
)


class WordEditorPanel(QWidget):
    """Side-drawer / embedded Telugu form to refine Sandhi, Padabandham, and Grammar tags."""

    entry_saved = Signal(dict, bool)  # (updated_entry, persisted_to_db)

    def __init__(self, db: LexiconDatabase, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.db = db
        self.current_word: str = ""
        self._build_ui()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        inner = QWidget()
        layout = QVBoxLayout(inner)
        layout.setSpacing(8)

        self.header_lbl = QLabel("పట్టికలో ఏదైనా పదాన్ని ఎంచుకోండి")
        self.header_lbl.setWordWrap(True)
        self.header_lbl.setStyleSheet("font-weight:700; color:#B83B2A; font-size:11.5pt;")
        layout.addWidget(self.header_lbl)

        self.conf_lbl = QLabel("")
        self.conf_lbl.setWordWrap(True)
        self.conf_lbl.setStyleSheet("color:#5F6675; font-size:9.5pt;")
        layout.addWidget(self.conf_lbl)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form.setSpacing(7)

        self.word_edit = QLineEdit()
        self.word_edit.setReadOnly(True)

        self.root_edit = QLineEdit()
        self.root_edit.setPlaceholderText("మూలపదము (ఉదా. రాముడు)")

        self.meaning_edit = QLineEdit()
        self.meaning_edit.setPlaceholderText("సందర్భోచిత తెలుగు అర్థము...")

        self.pos_combo = QComboBox()
        self.pos_combo.addItems(POS_OPTIONS_TE)
        self.pos_combo.currentTextChanged.connect(self._on_pos_changed)

        self.etym_combo = QComboBox()
        self.etym_combo.addItems(ETYMOLOGY_OPTIONS_TE)

        self.gender_combo = QComboBox()
        self.gender_combo.addItems(GENDER_OPTIONS_TE)

        self.tense_combo = QComboBox()
        self.tense_combo.addItems(TENSE_OPTIONS_TE)

        self.number_combo = QComboBox()
        self.number_combo.addItems(NUMBER_OPTIONS_TE)

        self.vibhakti_combo = QComboBox()
        self.vibhakti_combo.addItems(VIBHAKTI_OPTIONS_TE)

        self.sandhi_split_edit = QLineEdit()
        self.sandhi_split_edit.setPlaceholderText("ఉదా: పద + అంభోజున్")

        self.sandhi_rule_combo = QComboBox()
        self.sandhi_rule_combo.setEditable(True)
        self._load_sandhi_rules()

        self.padabandham_combo = QComboBox()
        self.padabandham_combo.setEditable(True)
        self.padabandham_combo.addItems(PADABANDHAM_OPTIONS_TE)

        form.addRow("పదము:", self.word_edit)
        form.addRow("మూలపదము:", self.root_edit)
        form.addRow("అర్థము:", self.meaning_edit)
        form.addRow("వ్యాకరణ విభాగము:", self.pos_combo)
        form.addRow("వ్యుత్పత్తి:", self.etym_combo)
        form.addRow("లింగము:", self.gender_combo)
        form.addRow("కాలము:", self.tense_combo)
        form.addRow("వచనము:", self.number_combo)
        form.addRow("విభక్తి:", self.vibhakti_combo)
        form.addRow("విడదీసిన రూపాలు:", self.sandhi_split_edit)
        form.addRow("సంధి పేరు:", self.sandhi_rule_combo)
        form.addRow("పదబంధం / సమాసం:", self.padabandham_combo)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        self.save_db_btn = QPushButton("కోశంలో భద్రపరచు")
        self.save_db_btn.setObjectName("saveDbBtn")
        self.save_db_btn.setToolTip("ఈ పద సవరణను SQLite కోశంలో శాశ్వతంగా భద్రపరుస్తుంది")
        self.save_db_btn.clicked.connect(lambda: self._emit_save(True))

        self.apply_only_btn = QPushButton("పట్టికలో మార్చు")
        self.apply_only_btn.clicked.connect(lambda: self._emit_save(False))

        btn_row.addWidget(self.save_db_btn)
        btn_row.addWidget(self.apply_only_btn)
        layout.addLayout(btn_row)
        layout.addStretch()

        scroll.setWidget(inner)
        outer.addWidget(scroll)
        self.set_enabled_fields(False)

    def _load_sandhi_rules(self) -> None:
        self.sandhi_rule_combo.clear()
        self.sandhi_rule_combo.addItem("")
        for r in self.db.get_sandhi_rules():
            self.sandhi_rule_combo.addItem(r["rule_name"])

    def refresh_rules(self) -> None:
        curr = self.sandhi_rule_combo.currentText()
        self._load_sandhi_rules()
        self.sandhi_rule_combo.setCurrentText(curr)

    def set_enabled_fields(self, enabled: bool) -> None:
        for w in (
            self.root_edit, self.meaning_edit, self.pos_combo, self.etym_combo,
            self.gender_combo, self.tense_combo, self.number_combo, self.vibhakti_combo,
            self.sandhi_split_edit, self.sandhi_rule_combo, self.padabandham_combo,
            self.save_db_btn, self.apply_only_btn,
        ):
            w.setEnabled(enabled)

    def _on_pos_changed(self, pos: str) -> None:
        is_nominal = pos in ("నామవాచకము", "సర్వనామము")
        is_verb = pos == "క్రియ"
        self.vibhakti_combo.setEnabled(is_nominal and bool(self.current_word))
        if not is_nominal:
            self.vibhakti_combo.setCurrentText("—")
        self.tense_combo.setEnabled(is_verb and bool(self.current_word))
        if not is_verb:
            self.tense_combo.setCurrentText("వర్తించదు")

    def load_row(self, row: Dict[str, Any]) -> None:
        lookup = row.get("lookup_word") or row.get("word", "")
        self.current_word = lookup
        self.set_enabled_fields(True)
        self.header_lbl.setText(f"ఎంచుకున్న పదము: {lookup}")

        conf = row.get("confidence", 0.5)
        verified = row.get("is_user_verified", False)
        status_txt = (
            "స్థితి: వినియోగదారు ధృవీకరించినది (కోశం)"
            if verified
            else (f"స్థితి: స్వయంచాలక విశ్లేషణ (విశ్వసనీయత: {int(conf * 100)}%) — సవరణకు సిద్ధం")
        )
        self.conf_lbl.setText(status_txt)

        self.word_edit.setText(lookup)
        self.root_edit.setText(row.get("root", lookup))
        self.meaning_edit.setText(row.get("meaning", ""))
        self._set_combo(self.pos_combo, row.get("pos", "నామవాచకము"))
        self._set_combo(self.etym_combo, row.get("etymology", "దేశ్యము"))
        self._set_combo(self.gender_combo, row.get("gender", "వర్తించదు"))
        self._set_combo(self.tense_combo, row.get("tense", "వర్తించదు"))
        self._set_combo(self.number_combo, row.get("number", "ఏకవచనము"))
        self._set_combo(self.vibhakti_combo, row.get("vibhakti", "—"))
        self.sandhi_split_edit.setText(row.get("sandhi_split", ""))
        self.sandhi_rule_combo.setCurrentText(row.get("sandhi_rule", ""))
        self.padabandham_combo.setCurrentText(row.get("padabandham", "—"))
        self._on_pos_changed(self.pos_combo.currentText())

    @staticmethod
    def _set_combo(combo: QComboBox, value: str) -> None:
        idx = combo.findText(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)
        elif combo.isEditable():
            combo.setCurrentText(value)

    def collect_entry(self) -> Dict[str, Any]:
        pos = self.pos_combo.currentText()
        vibhakti = self.vibhakti_combo.currentText() if pos in ("నామవాచకము", "సర్వనామము") else "—"
        tense = self.tense_combo.currentText() if pos == "క్రియ" else "వర్తించదు"
        sp = self.sandhi_split_edit.text().strip()
        sr = self.sandhi_rule_combo.currentText().strip()
        pb = self.padabandham_combo.currentText().strip() or "—"

        cs_parts: List[str] = []
        if pb and pb != "—":
            cs_parts.append(pb)
        if sp:
            cs_parts.append(f"[{sp}]")
        if sr:
            cs_parts.append(f"({sr})")

        return {
            "word": self.current_word,
            "lookup_word": self.current_word,
            "root": self.root_edit.text().strip() or self.current_word,
            "meaning": self.meaning_edit.text().strip() or "—",
            "pos": pos,
            "etymology": self.etym_combo.currentText(),
            "gender": self.gender_combo.currentText(),
            "tense": tense,
            "number": self.number_combo.currentText(),
            "vibhakti": vibhakti,
            "sandhi_split": sp,
            "sandhi_rule": sr,
            "padabandham": pb,
            "compound_sandhi": " ".join(cs_parts) if cs_parts else "—",
            "confidence": 1.0,
            "is_user_verified": True,
        }

    def _emit_save(self, persist_to_db: bool) -> None:
        if not self.current_word:
            return
        entry = self.collect_entry()
        if persist_to_db:
            self.db.upsert_word_entry(entry, is_user_defined=1)
        self.entry_saved.emit(entry, persist_to_db)


class WordEditorDialog(QDialog):
    """Modal Telugu disambiguation dialog opened on row double-click."""

    def __init__(self, db: LexiconDatabase, row: Dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("పద సవరణ & సంధి-సమాస నిర్ధారణ")
        self.resize(520, 580)
        self.saved_entry: Dict[str, Any] | None = None
        self.persisted: bool = False

        layout = QVBoxLayout(self)
        self.panel = WordEditorPanel(db, self)
        self.panel.load_row(row)
        self.panel.entry_saved.connect(self._on_saved)
        layout.addWidget(self.panel)

        close_btn = QPushButton("మూసివేయి")
        close_btn.clicked.connect(self.reject)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _on_saved(self, entry: Dict[str, Any], persisted: bool) -> None:
        self.saved_entry = entry
        self.persisted = persisted
        if persisted:
            QMessageBox.information(
                self,
                "భద్రపరచబడింది",
                f"'{entry['word']}' పద వివరాలు SQLite కోశంలో విజయవంతంగా భద్రపరచబడ్డాయి.\nభవిష్యత్ పద్యాలలో ఇది స్వయంచాలకంగా గుర్తించబడుతుంది.",
            )
        self.accept()
