"""Excel (.xlsx) and UTF-8-BOM CSV exporters for the Telugu Concordance Table."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

CONCORDANCE_HEADERS_TE: List[str] = [
    "పదము",
    "అర్థము",
    "వ్యాకరణ విభాగము",
    "వ్యుత్పత్తి",
    "లింగము",
    "కాలము",
    "వచనము",
    "విభక్తి",
    "పదబంధము / సంధి-సమాస వివరము",
    "పద్య స్థాన సూచిక",
]

CONCORDANCE_KEYS: List[str] = [
    "word",
    "meaning",
    "pos",
    "etymology",
    "gender",
    "tense",
    "number",
    "vibhakti",
    "compound_sandhi",
    "position_index",
]


def export_to_csv(rows: List[Dict[str, Any]], output_path: str | Path) -> Path:
    """Export concordance rows to UTF-8 with BOM CSV (Excel-friendly Telugu rendering)."""
    path = Path(output_path)
    records = [
        {hdr: row.get(key, "") for hdr, key in zip(CONCORDANCE_HEADERS_TE, CONCORDANCE_KEYS)}
        for row in rows
    ]
    df = pd.DataFrame(records, columns=CONCORDANCE_HEADERS_TE)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def export_to_excel(
    rows: List[Dict[str, Any]],
    output_path: str | Path,
    poem_text: str = "",
    meter_info: str = "",
) -> Path:
    """Export concordance table to a richly formatted `.xlsx` workbook using openpyxl."""
    path = Path(output_path)
    wb = Workbook()
    ws = wb.active
    ws.title = "అకారాది పదసూచిక"

    header_fill = PatternFill(start_color="1D3557", end_color="1D3557", fill_type="solid")
    alt_fill = PatternFill(start_color="FBF8F1", end_color="FBF8F1", fill_type="solid")
    header_font = Font(name="Noto Sans Telugu", size=11, bold=True, color="FFFFFF")
    cell_font = Font(name="Noto Sans Telugu", size=10, color="1F2430")
    thin_side = Side(border_style="thin", color="D8D0BE")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Write headers
    for col_idx, title in enumerate(CONCORDANCE_HEADERS_TE, start=1):
        cell = ws.cell(row=1, column=col_idx, value=title)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = cell_border
    ws.row_dimensions[1].height = 28

    # Write concordance rows
    for row_idx, row in enumerate(rows, start=2):
        for col_idx, key in enumerate(CONCORDANCE_KEYS, start=1):
            val = str(row.get(key, ""))
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.font = cell_font
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = cell_border
            if row_idx % 2 == 1:
                cell.fill = alt_fill

    # Auto-fit reasonable column widths
    preferred_widths = [18, 28, 18, 14, 18, 18, 14, 22, 34, 28]
    for col_idx, width in enumerate(preferred_widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(CONCORDANCE_HEADERS_TE))}{max(1, len(rows) + 1)}"

    # Second sheet: Original Poem & Chandas Metadata
    if poem_text:
        ws2 = wb.create_sheet(title="మూల పద్యము & ఛందస్సు")
        ws2["A1"] = "మూల పద్యము"
        ws2["A1"].font = Font(name="Noto Serif Telugu", size=12, bold=True, color="1D3557")
        ws2["A2"] = poem_text
        ws2["A2"].font = Font(name="Noto Serif Telugu", size=11)
        ws2["A2"].alignment = Alignment(wrap_text=True, vertical="top")
        ws2["A4"] = "ఛందస్సు వివరాలు"
        ws2["A4"].font = Font(name="Noto Sans Telugu", size=11, bold=True, color="1D3557")
        ws2["A5"] = meter_info
        ws2["A5"].font = Font(name="Noto Sans Telugu", size=10)
        ws2["A5"].alignment = Alignment(wrap_text=True, vertical="top")
        ws2.column_dimensions["A"].width = 85

    wb.save(path)
    return path
