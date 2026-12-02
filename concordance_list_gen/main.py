"""Entry point for the standalone Classical Telugu Concordance & Chandas Desktop App."""

from __future__ import annotations

import sys
from typing import Tuple

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from db.database import LexiconDatabase
from ui.main_window import ConcordanceMainWindow
from ui.styles import build_stylesheet
from utils.paths import resource_path


def load_embedded_telugu_fonts() -> Tuple[str, str]:
    """Load bundled NotoSansTelugu & NotoSerifTelugu TTF fonts dynamically via QFontDatabase."""
    sans_path = resource_path("assets", "fonts", "NotoSansTelugu-Regular.ttf")
    serif_path = resource_path("assets", "fonts", "NotoSerifTelugu-Regular.ttf")

    sans_family = "Nirmala UI"
    serif_family = "Nirmala UI"

    if sans_path.exists():
        fid = QFontDatabase.addApplicationFont(str(sans_path))
        if fid != -1:
            fams = QFontDatabase.applicationFontFamilies(fid)
            if fams:
                sans_family = fams[0]

    if serif_path.exists():
        fid = QFontDatabase.addApplicationFont(str(serif_path))
        if fid != -1:
            fams = QFontDatabase.applicationFontFamilies(fid)
            if fams:
                serif_family = fams[0]

    return sans_family, serif_family


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("CESCT_Telugu_Concordance")

    sans_family, serif_family = load_embedded_telugu_fonts()
    app.setFont(QFont(sans_family, 10))
    app.setStyleSheet(build_stylesheet(sans_family, serif_family))

    db = LexiconDatabase()
    window = ConcordanceMainWindow(db)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
