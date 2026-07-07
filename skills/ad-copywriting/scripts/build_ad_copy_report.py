#!/usr/bin/env python3
"""
Dung file JSON trung gian (ad_copy.json) - moi topic gom final_url, headlines
(15 phan tu), descriptions (4 phan tu) - de xuat ra 1 file Excel hoan chinh:
mo topic mot sheet rieng, gom khoi Headlines va khoi Descriptions, co cot dem
ky tu va to do canh bao khi vuot gioi han (30 ky tu voi headline, 90 ky tu
voi description).

Cach dung:
    python build_ad_copy_report.py --in ad_copy.json --out "Ad-Copy-ThuongHieuX.xlsx"

File JSON dau vao dang:
{
  "TenChuDe": {
    "final_url": "https://...",
    "headlines": ["...", ... 15 phan tu ...],
    "descriptions": ["...", ... 4 phan tu ...]
  }
}
"""
import argparse
import json
import re
import sys

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
OVER_LIMIT_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
OVER_LIMIT_FONT = Font(color="9C0006")
SECTION_FONT = Font(bold=True, size=12)

HEADLINE_LIMIT = 30
DESCRIPTION_LIMIT = 90


def sanitize_sheet_name(name, existing):
    name = re.sub(r"[\\/*?:\[\]]", "", name).strip() or "Chu de"
    name = name[:31]
    base, i = name, 1
    while name in existing:
        suffix = f" ({i})"
        name = base[: 31 - len(suffix)] + suffix
        i += 1
    existing.add(name)
    return name


def write_block(ws, start_row, title, items, limit):
    ws.cell(row=start_row, column=1, value=title).font = SECTION_FONT
    header_row = start_row + 1
    headers = ["STT", "Noi dung", "So ky tu"]
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")

    over_limit_rows = []
    for i, text in enumerate(items, start=1):
        row = header_row + i
        ws.cell(row=row, column=1, value=i)
        content_cell = ws.cell(row=row, column=2, value=text)
        length = len(text)
        len_cell = ws.cell(row=row, column=3, value=length)
        if length > limit:
            content_cell.fill = OVER_LIMIT_FILL
            content_cell.font = OVER_LIMIT_FONT
            len_cell.fill = OVER_LIMIT_FILL
            len_cell.font = OVER_LIMIT_FONT
            over_limit_rows.append(row)

    return header_row + len(items) + 2, over_limit_rows


def build_sheet(ws, topic_data):
    final_url = topic_data.get("final_url") or "(chua co)"
    ws.cell(row=1, column=1, value="Final URL:").font = Font(bold=True)
    ws.cell(row=1, column=2, value=final_url)

    next_row, over_h = write_block(
        ws, 3, "Headlines (toi da 30 ky tu)",
        topic_data.get("headlines") or [], HEADLINE_LIMIT,
    )
    _, over_d = write_block(
        ws, next_row, "Descriptions (toi da 90 ky tu)",
        topic_data.get("descriptions") or [], DESCRIPTION_LIMIT,
    )

    ws.column_dimensions[get_column_letter(1)].width = 8
    ws.column_dimensions[get_column_letter(2)].width = 60
    ws.column_dimensions[get_column_letter(3)].width = 12

    return over_h + over_d


def main():
    ap = argparse.ArgumentParser(description="Xuat file Excel ad copy tu JSON trung gian")
    ap.add_argument("--in", dest="infile", required=True, help="JSON dau vao: {topic: {final_url, headlines, descriptions}}")
    ap.add_argument("--out", dest="outfile", required=True, help="Duong dan file .xlsx dau ra")
    args = ap.parse_args()

    with open(args.infile, encoding="utf-8") as f:
        data = json.load(f)

    if not data:
        sys.exit("File JSON dau vao khong co du lieu hop le.")

    wb = Workbook()
    wb.remove(wb.active)

    used_names = set()
    total_over_limit = 0
    for topic, topic_data in data.items():
        ws = wb.create_sheet(sanitize_sheet_name(topic, used_names))
        over_rows = build_sheet(ws, topic_data)
        total_over_limit += len(over_rows)

    wb.save(args.outfile)
    print(f"Da xuat {len(data)} ad group vao {args.outfile}")
    if total_over_limit:
        print(f"Canh bao: {total_over_limit} dong vuot gioi han ky tu (to do trong file), can sua lai.")


if __name__ == "__main__":
    main()
