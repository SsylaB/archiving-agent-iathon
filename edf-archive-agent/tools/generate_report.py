"""
tool: generate_report
Writes classification results to a formatted Excel report.
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openpyxl import Workbook
from openpyxl.styles import (
    Alignment, Border, Font, GradientFill, PatternFill, Side
)
from openpyxl.utils import get_column_letter


# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
BLUE_DARK   = "1F3864"
BLUE_MED    = "2E75B6"
BLUE_LIGHT  = "D6E4F0"
WHITE       = "FFFFFF"
GREY_ROW    = "F2F7FB"
GREEN_OK    = "E2EFDA"
YELLOW_WARN = "FFF2CC"
RED_ELIM    = "FCE4D6"
ORANGE_WARN = "FCE4D6"

RETENTION_COLORS = {
    "élimination": RED_ELIM,
    "5 ans":  YELLOW_WARN,
    "10 ans": YELLOW_WARN,
    "20 ans": GREEN_OK,
    "50 ans": "D5E8D4",
}


def _thin_border():
    s = Side(border_style="thin", color="BDD7EE")
    return Border(left=s, right=s, top=s, bottom=s)


def _header_font(size=11, bold=True):
    return Font(name="Arial", size=size, bold=bold, color=WHITE)


def _cell_font(size=10, bold=False, color="000000"):
    return Font(name="Arial", size=size, bold=bold, color=color)


def _fill(hex_color: str):
    return PatternFill("solid", start_color=hex_color, fgColor=hex_color)


def generate_report(results: list[dict], output_path: str) -> dict:
    """
    Generates a formatted Excel classification report.

    Args:
        results: List of classification result dicts, each with keys:
            file_name, file_type, typologie, typologie_detaillee,
            delai_conservation, methode, confidence,
            summary, keywords, char_count, word_count, error
        output_path: Path where the .xlsx file should be saved.

    Returns:
        dict with keys:
          - output_path (str)
          - total_files (int)
          - classified (int)
          - errors (int)
    """
    wb = Workbook()

    # -----------------------------------------------------------------------
    # Sheet 1: Classification Report
    # -----------------------------------------------------------------------
    ws = wb.active
    ws.title = "Rapport de classification"

    # --- Title row ---
    ws.merge_cells("A1:J1")
    title_cell = ws["A1"]
    title_cell.value = "EDF — Rapport de Classification Archivistique"
    title_cell.font = Font(name="Arial", size=14, bold=True, color=WHITE)
    title_cell.fill = _fill(BLUE_DARK)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    # --- Subtitle row ---
    ws.merge_cells("A2:J2")
    sub = ws["A2"]
    sub.value = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}  •  {len(results)} fichier(s) traité(s)"
    sub.font = Font(name="Arial", size=9, italic=True, color="AAAAAA")
    sub.fill = _fill("EAF0FB")
    sub.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 16

    ws.append([])  # blank row 3

    # --- Column headers ---
    headers = [
        "Fichier", "Type", "Typologie", "Typologie détaillée",
        "Délai de conservation", "Méthode", "Confiance",
        "Résumé", "Mots-clés", "Statut"
    ]
    ws.append(headers)  # row 4
    header_row = 4

    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=header_row, column=col_idx)
        cell.font = _header_font()
        cell.fill = _fill(BLUE_MED)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = _thin_border()
    ws.row_dimensions[header_row].height = 22

    # --- Data rows ---
    for i, r in enumerate(results):
        row_num = header_row + 1 + i
        is_odd = i % 2 == 0

        keywords_str = ", ".join(r.get("keywords", []))
        confidence_pct = f"{round(r.get('confidence', 0) * 100)}%"
        statut = "✓ Classé" if not r.get("error") else f"⚠ Erreur: {r['error']}"
        delai = r.get("delai_conservation", "—")

        row_data = [
            r.get("file_name", ""),
            r.get("file_type", "").lstrip(".").upper(),
            r.get("typologie", ""),
            r.get("typologie_detaillee", ""),
            delai,
            r.get("methode", ""),
            confidence_pct,
            r.get("summary", ""),
            keywords_str,
            statut,
        ]
        ws.append(row_data)

        # Row background based on retention
        row_fill = RETENTION_COLORS.get(delai.lower(), GREY_ROW if is_odd else WHITE)

        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col_idx)
            cell.font = _cell_font()
            cell.border = _thin_border()
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=(col_idx in (8, 9)),  # wrap summary + keywords
                horizontal="left" if col_idx != 7 else "center",
            )
            # Color the retention cell distinctly
            if col_idx == 5:
                cell.fill = _fill(row_fill)
                cell.font = _cell_font(bold=True)
            elif col_idx == 10 and r.get("error"):
                cell.fill = _fill(RED_ELIM)
            else:
                cell.fill = _fill(GREY_ROW if is_odd else WHITE)

        ws.row_dimensions[row_num].height = 50

    # --- Column widths ---
    col_widths = [32, 7, 16, 26, 20, 14, 11, 55, 40, 18]
    for col_idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A{header_row}:J{header_row}"

    # -----------------------------------------------------------------------
    # Sheet 2: Summary Statistics
    # -----------------------------------------------------------------------
    ws2 = wb.create_sheet("Synthèse")

    ws2.merge_cells("A1:D1")
    ws2["A1"].value = "Synthèse par Typologie"
    ws2["A1"].font = Font(name="Arial", size=13, bold=True, color=WHITE)
    ws2["A1"].fill = _fill(BLUE_DARK)
    ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 26

    ws2.append([])
    stats_headers = ["Typologie", "Délai de conservation", "Nombre de documents", "Confiance moyenne"]
    ws2.append(stats_headers)
    for col_idx in range(1, 5):
        c = ws2.cell(row=3, column=col_idx)
        c.font = _header_font()
        c.fill = _fill(BLUE_MED)
        c.alignment = Alignment(horizontal="center")
        c.border = _thin_border()
    ws2.row_dimensions[3].height = 20

    # Aggregate
    from collections import defaultdict
    agg = defaultdict(lambda: {"count": 0, "conf_sum": 0, "delai": ""})
    for r in results:
        if not r.get("error"):
            key = (r.get("typologie", "?"), r.get("typologie_detaillee", "?"))
            agg[key]["count"] += 1
            agg[key]["conf_sum"] += r.get("confidence", 0)
            agg[key]["delai"] = r.get("delai_conservation", "")

    for i, ((typo, detail), data) in enumerate(sorted(agg.items())):
        row_num = 4 + i
        avg_conf = round(data["conf_sum"] / data["count"] * 100) if data["count"] else 0
        ws2.append([typo, detail, data["delai"], data["count"], f"{avg_conf}%"])
        for col_idx in range(1, 6):
            c = ws2.cell(row=row_num, column=col_idx)
            c.font = _cell_font()
            c.border = _thin_border()
            c.alignment = Alignment(horizontal="left" if col_idx < 4 else "center")
            c.fill = _fill(GREY_ROW if i % 2 == 0 else WHITE)

    # Fix: append with correct columns
    ws2.delete_rows(4, ws2.max_row)
    for i, ((typo, detail), data) in enumerate(sorted(agg.items())):
        row_num = 4 + i
        avg_conf = round(data["conf_sum"] / data["count"] * 100) if data["count"] else 0
        row = [typo, data["delai"], data["count"], f"{avg_conf}%"]
        for col_idx, val in enumerate(row, 1):
            c = ws2.cell(row=row_num, column=col_idx)
            c.value = val
            c.font = _cell_font()
            c.border = _thin_border()
            c.alignment = Alignment(horizontal="left" if col_idx <= 2 else "center")
            c.fill = _fill(GREY_ROW if i % 2 == 0 else WHITE)

    for col, w in zip("ABCD", [22, 20, 22, 18]):
        ws2.column_dimensions[col].width = w

    # -----------------------------------------------------------------------
    # Sheet 3: Taxonomy Reference
    # -----------------------------------------------------------------------
    from knowledge.taxonomy import TAXONOMY
    ws3 = wb.create_sheet("Référentiel taxonomie")

    ws3.merge_cells("A1:D1")
    ws3["A1"].value = "Référentiel de Classification EDF"
    ws3["A1"].font = Font(name="Arial", size=13, bold=True, color=WHITE)
    ws3["A1"].fill = _fill(BLUE_DARK)
    ws3["A1"].alignment = Alignment(horizontal="center")
    ws3.row_dimensions[1].height = 26

    ws3.append([])
    ref_headers = ["Typologie", "Typologie détaillée", "Délai de conservation", "Mots-clés principaux"]
    ws3.append(ref_headers)
    for col_idx in range(1, 5):
        c = ws3.cell(row=3, column=col_idx)
        c.font = _header_font()
        c.fill = _fill(BLUE_MED)
        c.alignment = Alignment(horizontal="center")
        c.border = _thin_border()
    ws3.row_dimensions[3].height = 20

    for i, entry in enumerate(TAXONOMY):
        row_num = 4 + i
        kw_str = ", ".join(entry["keywords"][:8])
        row = [entry["typologie"], entry["typologie_detaillee"], entry["delai_conservation"], kw_str]
        for col_idx, val in enumerate(row, 1):
            c = ws3.cell(row=row_num, column=col_idx)
            c.value = val
            c.font = _cell_font()
            c.border = _thin_border()
            c.alignment = Alignment(horizontal="left", wrap_text=(col_idx == 4))
            c.fill = _fill(GREY_ROW if i % 2 == 0 else WHITE)
            if col_idx == 3:
                delai_color = RETENTION_COLORS.get(val.lower(), WHITE)
                c.fill = _fill(delai_color)
                c.font = _cell_font(bold=True)
        ws3.row_dimensions[row_num].height = 18

    for col, w in zip("ABCD", [20, 28, 20, 60]):
        ws3.column_dimensions[col].width = w

    # -----------------------------------------------------------------------
    # Save
    # -----------------------------------------------------------------------
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)

    classified = sum(1 for r in results if not r.get("error"))
    errors = len(results) - classified

    return {
        "output_path": str(output_path),
        "total_files": len(results),
        "classified": classified,
        "errors": errors,
    }


if __name__ == "__main__":
    import json
    dummy = [
        {
            "file_name": "formation_EDF_2025.pdf", "file_type": ".pdf",
            "typologie": "Parcours", "typologie_detaillee": "Parcours formation",
            "delai_conservation": "10 ans", "methode": "keywords", "confidence": 0.72,
            "summary": "Document présentant le parcours de formation EDF 2025.", "keywords": ["formation", "parcours"],
            "char_count": 1200, "word_count": 200, "error": None,
        },
    ]
    r = generate_report(dummy, "output/test_report.xlsx")
    print(json.dumps(r, ensure_ascii=False, indent=2))
