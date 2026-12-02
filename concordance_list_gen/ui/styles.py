"""Classical Telugu palm-leaf & indigo Qt6 stylesheet (QSS)."""

from __future__ import annotations


def build_stylesheet(sans_family: str, serif_family: str) -> str:
    return f"""
    QMainWindow, QDialog, QWidget {{
        background-color: #F8F5EE;
        color: #1F2430;
        font-family: "{sans_family}", "Nirmala UI", sans-serif;
        font-size: 10.5pt;
    }}
    QMenuBar {{
        background-color: #1D3557;
        color: #FFFFFF;
        padding: 4px 8px;
        font-weight: 600;
    }}
    QMenuBar::item {{
        background: transparent;
        padding: 5px 12px;
        border-radius: 4px;
    }}
    QMenuBar::item:selected {{
        background-color: #2B4C7E;
    }}
    QMenu {{
        background-color: #FFFFFF;
        color: #1F2430;
        border: 1px solid #D8D0BE;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 20px;
    }}
    QMenu::item:selected {{
        background-color: #EEF2F9;
        color: #1D3557;
    }}
    QToolBar {{
        background-color: #FFFFFF;
        border-bottom: 1px solid #DDD4BE;
        spacing: 6px;
        padding: 5px 8px;
    }}
    QToolButton {{
        background-color: #F3EFE4;
        color: #1D3557;
        border: 1px solid #D8D0BE;
        border-radius: 5px;
        padding: 5px 11px;
        font-weight: 600;
    }}
    QToolButton:hover {{
        background-color: #E6DFCE;
    }}
    QGroupBox {{
        background-color: #FFFFFF;
        border: 1px solid #DDD4BE;
        border-radius: 8px;
        margin-top: 12px;
        padding: 12px 10px 10px 10px;
        font-weight: 700;
        color: #1D3557;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 12px;
        padding: 0 6px;
        background-color: #F8F5EE;
        border-radius: 4px;
    }}
    QPlainTextEdit#poemInput {{
        font-family: "{serif_family}", "{sans_family}", "Nirmala UI", serif;
        font-size: 13.5pt;
        background-color: #FCFBF7;
        border: 1.5px solid #D5CCB4;
        border-radius: 6px;
        padding: 8px;
        line-height: 1.5;
    }}
    QPlainTextEdit#poemInput:focus {{
        border-color: #1D3557;
        background-color: #FFFFFF;
    }}
    QTextBrowser#scansionView {{
        background-color: #FCFBF7;
        border: 1px solid #DDD4BE;
        border-radius: 6px;
        padding: 6px;
        font-size: 10pt;
    }}
    QLineEdit, QComboBox, QTextEdit {{
        background-color: #FFFFFF;
        border: 1px solid #CFC6B0;
        border-radius: 5px;
        padding: 5px 8px;
        min-height: 24px;
    }}
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
        border-color: #1D3557;
    }}
    QPushButton {{
        background-color: #EAE4D6;
        color: #1D3557;
        border: 1px solid #CFC6B0;
        border-radius: 6px;
        padding: 6px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: #DFD7C4;
    }}
    QPushButton#analyzeBtn {{
        background-color: #B83B2A;
        color: #FFFFFF;
        border: none;
        padding: 8px 20px;
        font-size: 11pt;
        font-weight: 700;
    }}
    QPushButton#analyzeBtn:hover {{
        background-color: #972D1F;
    }}
    QPushButton#saveDbBtn {{
        background-color: #1D3557;
        color: #FFFFFF;
        border: none;
        padding: 7px 14px;
    }}
    QPushButton#saveDbBtn:hover {{
        background-color: #142640;
    }}
    QTableWidget {{
        background-color: #FFFFFF;
        alternate-background-color: #FAF7F0;
        gridline-color: #E7E0CF;
        border: 1px solid #DDD4BE;
        border-radius: 6px;
        selection-background-color: #DCE7F7;
        selection-color: #111827;
        font-size: 10.5pt;
    }}
    QHeaderView::section {{
        background-color: #1D3557;
        color: #FFFFFF;
        padding: 7px 6px;
        border: 1px solid #2A466F;
        font-weight: 700;
        font-size: 10pt;
    }}
    QStatusBar {{
        background-color: #EFEAE0;
        color: #1D3557;
        border-top: 1px solid #DDD4BE;
        font-weight: 600;
    }}
    QTabWidget::pane {{
        border: 1px solid #DDD4BE;
        background: #FFFFFF;
        border-radius: 6px;
    }}
    QTabBar::tab {{
        background: #EFEAE0;
        color: #475569;
        padding: 7px 14px;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        margin-right: 3px;
        font-weight: 600;
    }}
    QTabBar::tab:selected {{
        background: #1D3557;
        color: #FFFFFF;
    }}
    """
