"""Rebuild literature_matrix.xlsx from literature_matrix.json.

The JSON file is the source of truth: it is plain text, easy to diff, and edited one article at a time.
The .xlsx file is generated from it for easy reading and sorting.

Usage:  python 01_Literature/tools/matrix.py
Requires: openpyxl
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "literature_matrix.json"
OUT = ROOT / "literature_matrix.xlsx"

COLUMNS = [
    ("id", "ID", 7),
    ("title", "Title", 40),
    ("authors", "Authors", 25),
    ("year", "Year", 7),
    ("venue", "Venue / Type", 22),
    ("peer_reviewed", "Peer-reviewed", 11),
    ("topic", "Topic", 12),
    ("objective", "Research objective", 40),
    ("problem", "Problem addressed", 40),
    ("method", "Architecture / Methodology", 45),
    ("technologies", "Technologies & protocols", 30),
    ("findings", "Main findings", 60),
    ("limitations", "Limitations", 50),
    ("relevance", "Relevance to project", 45),
    ("relevance_score", "Relevance", 10),
    ("gaps", "Potential research gaps", 45),
    ("rqs", "RQs", 10),
    ("analysis_file", "Analysis sheet", 30),
    ("status", "Status", 10),
]


def build() -> None:
    rows = json.loads(SRC.read_text(encoding="utf-8"))
    rows.sort(key=lambda r: r["id"])

    wb = Workbook()
    ws = wb.active
    ws.title = "Literature Matrix"
    header_fill = PatternFill("solid", fgColor="1F3864")
    for col, (_, label, width) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col, value=label)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[cell.column_letter].width = width

    for r, row in enumerate(rows, start=2):
        for col, (key, _, _) in enumerate(COLUMNS, start=1):
            cell = ws.cell(row=r, column=col, value=row.get(key, ""))
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

    legend = wb.create_sheet("Legend")
    for i, line in enumerate([
        "[SRC] = stated in the source (page or section given)",
        "[INT] = our interpretation",
        "[?] = missing or unclear; ask the researcher",
        "Source of truth: literature_matrix.json. Rebuild with: python 01_Literature/tools/matrix.py",
    ], start=1):
        legend.cell(row=i, column=1, value=line)
    legend.column_dimensions["A"].width = 100

    wb.save(OUT)
    print(f"Wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    build()
