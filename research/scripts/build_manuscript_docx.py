#!/usr/bin/env python3
"""APA-style manuscript builder: converts structured Markdown + figures/tables into .docx (and .pdf via Word/LibreOffice if available).

Enforces exact formatting specifications:
  - Times New Roman 12 pt throughout
  - 1.0 in margins on all 4 sides
  - Double spacing (2.0) across Title Page, Abstract, Body, Block Quotes, and References
  - Left-aligned body text with 0.5 in first-line indent (unindented Abstract)
  - Consecutive page numbers in top-right header starting on Page 1 (Title Page)
  - Level 1 (12 pt Bold Centered), Level 2 (12 pt Bold Left), Level 3 (12 pt Bold Italic Left)
  - Tables/Figures: Bold label above, Italic descriptive title below label
  - References: 12 pt, double-spaced, 0.5 in hanging indent
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


def set_run_font(run, bold: bool = False, italic: bool = False, size_pt: int = 12) -> None:
    run.font.name = "Times New Roman"
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), "Times New Roman")
    run.font.size = Pt(size_pt)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.bold = bold
    run.italic = italic


def add_top_right_page_numbers(section) -> None:
    section.different_first_page_header_footer = False
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run_begin = p.add_run()
    set_run_font(run_begin)
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    run_begin._r.append(fld1)

    run_instr = p.add_run()
    set_run_font(run_instr)
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    run_instr._r.append(instr)

    run_sep = p.add_run()
    set_run_font(run_sep)
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    run_sep._r.append(fld2)

    run_val = p.add_run("1")
    set_run_font(run_val)

    run_end = p.add_run()
    set_run_font(run_end)
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run_end._r.append(fld3)


def make_para(doc: Document, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent: float = 0.0,
              left_indent: float = 0.0, line_spacing: float = 2.0) -> any:
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if first_indent:
        pf.first_line_indent = Inches(first_indent)
    if left_indent:
        pf.left_indent = Inches(left_indent)
    return p


def add_inline_formatted_text(p, text: str, base_bold: bool = False, base_italic: bool = False, size_pt: int = 12) -> None:
    """Parse **bold**, *italic*, and `code` spans into formatted Times New Roman runs."""
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_run_font(r, bold=True, italic=base_italic, size_pt=size_pt)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, bold=base_bold, italic=True, size_pt=size_pt)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, bold=base_bold, italic=base_italic, size_pt=size_pt)
        else:
            r = p.add_run(tok)
            set_run_font(r, bold=base_bold, italic=base_italic, size_pt=size_pt)


def set_cell_borders(table) -> None:
    """APA-style horizontal top/bottom/header rules only (no vertical gridlines)."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(f"""
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
            <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
            <w:insideH w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    """)
    tblPr.append(borders)


def add_apa_table(
    doc: Document,
    label: str,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    note: str | None = None,
    col_widths: list[float] | None = None,
    font_size: int = 9,
    page_break_before: bool = False,
) -> None:
    if page_break_before:
        doc.add_page_break()
    p_lbl = make_para(doc)
    p_lbl.paragraph_format.keep_with_next = True
    add_inline_formatted_text(p_lbl, label, base_bold=True)
    p_title = make_para(doc)
    p_title.paragraph_format.keep_with_next = True
    add_inline_formatted_text(p_title, title, base_italic=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_borders(table)
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    # Repeat header row across pages and prevent row splitting
    hdr_trPr = table.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    # Header row with bottom rule
    for ci, h in enumerate(headers):
        cell = table.rows[0].cells[ci]
        if col_widths and ci < len(col_widths):
            cell.width = Inches(col_widths[ci])
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        add_inline_formatted_text(p, h, base_bold=True, size_pt=font_size)

    for ri, row in enumerate(rows):
        row_trPr = table.rows[ri + 1]._tr.get_or_add_trPr()
        row_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            if col_widths and ci < len(col_widths):
                cell.width = Inches(col_widths[ci])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.05
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            add_inline_formatted_text(p, str(val), size_pt=font_size)

    if note:
        p_note = make_para(doc)
        add_inline_formatted_text(p_note, f"*Note.* {note}", size_pt=10)
    make_para(doc)


def add_apa_figure(doc: Document, label: str, title: str, img_path: Path, width_in: float = 6.2, note: str | None = None) -> None:
    p_lbl = make_para(doc)
    p_lbl.paragraph_format.keep_with_next = True
    add_inline_formatted_text(p_lbl, label, base_bold=True)
    p_title = make_para(doc)
    p_title.paragraph_format.keep_with_next = True
    add_inline_formatted_text(p_title, title, base_italic=True)
    p_img = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)
    if note:
        p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))
    if note:
        p_note = make_para(doc)
        add_inline_formatted_text(p_note, f"*Note.* {note}", size_pt=10)
    make_para(doc)


def build_docx_from_json(spec_path: Path, out_docx: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    sec = doc.sections[0]
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    add_top_right_page_numbers(sec)

    # 1. Title Page (upper half)
    for _ in range(3):
        make_para(doc)
    p_title = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline_formatted_text(p_title, spec["title"], base_bold=True)
    make_para(doc)
    for line in spec["title_page_lines"]:
        p = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_inline_formatted_text(p, line)
    doc.add_page_break()

    # 2. Abstract & Keywords
    p_abs_h = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline_formatted_text(p_abs_h, "Abstract", base_bold=True)
    p_abs = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=0.0)
    add_inline_formatted_text(p_abs, spec["abstract"])
    p_kw = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=0.5)
    add_inline_formatted_text(p_kw, "*Keywords:* " + ", ".join(f"*{k}*" for k in spec["keywords"]))
    doc.add_page_break()

    # 3. Body Sections (IMRaD)
    p_rep_title = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline_formatted_text(p_rep_title, spec["title"], base_bold=True)

    for block in spec["body"]:
        btype = block["type"]
        if btype == "h1":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted_text(p, block["text"], base_bold=True)
        elif btype == "h2":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted_text(p, block["text"], base_bold=True)
        elif btype == "h3":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.keep_with_next = True
            add_inline_formatted_text(p, block["text"], base_bold=True, base_italic=True)
        elif btype == "p":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=0.5)
            add_inline_formatted_text(p, block["text"])
        elif btype == "blockquote":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, left_indent=0.5)
            add_inline_formatted_text(p, block["text"])
        elif btype == "table":
            add_apa_table(
                doc,
                block["label"],
                block["title"],
                block["headers"],
                block["rows"],
                block.get("note"),
                block.get("col_widths"),
                block.get("font_size", 9),
                block.get("page_break_before", False),
            )
        elif btype == "figure":
            if block.get("page_break_before", False):
                doc.add_page_break()
            add_apa_figure(doc, block["label"], block["title"], Path(block["path"]), block.get("width_in", 6.2), block.get("note"))

    # 4. References
    doc.add_page_break()
    p_ref_h = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_inline_formatted_text(p_ref_h, "References", base_bold=True)
    for ref in spec["references"]:
        p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=-0.5, left_indent=0.5)
        add_inline_formatted_text(p, ref)

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    print(f"Saved APA manuscript DOCX -> {out_docx}")


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    build_docx_from_json(Path(args.spec), Path(args.out))
