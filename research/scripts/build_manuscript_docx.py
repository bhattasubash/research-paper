#!/usr/bin/env python3
"""APA-style manuscript builder: converts structured JSON spec into .docx (and optionally .pdf via MS Word).

Supports:
  - Times New Roman 12 pt throughout body, 1.0 in margins on all 4 sides
  - Double spacing (2.0) across Title Page, Abstract, Body, Block Quotes, and References
  - Left-aligned body text with 0.5 in first-line indent (unindented Abstract)
  - Consecutive page numbers in top-right header starting on Page 1 (Title Page)
  - Nested inline formatting: **bold**, *italic*, <sub>subscript</sub>, <sup>superscript</sup>, `code`
  - Clean APA tables with horizontal rules, repeating headers, cantSplit rows, and custom cell padding
  - Optional Appendix section after References (fresh page) supporting text, tables, and verbatim code boxes
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


def set_run_font(
    run,
    bold: bool = False,
    italic: bool = False,
    size_pt: float = 12,
    subscript: bool = False,
    superscript: bool = False,
    font_name: str = "Times New Roman",
) -> None:
    run.font.name = font_name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font_name)
    run.font.size = Pt(size_pt)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.bold = bold
    run.italic = italic
    if subscript:
        run.font.subscript = True
    if superscript:
        run.font.superscript = True


def add_top_right_page_numbers(section) -> None:
    section.different_first_page_header_footer = False
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    for elem_xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
    ]:
        r = p.add_run()
        set_run_font(r)
        r._r.append(parse_xml(elem_xml))

    run_val = p.add_run("1")
    set_run_font(run_val)

    run_end = p.add_run()
    set_run_font(run_end)
    run_end._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def make_para(
    doc: Document,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    first_indent: float = 0.0,
    left_indent: float = 0.0,
    line_spacing: float = 2.0,
    page_break_before: bool = False,
    keep_with_next: bool = False,
    keep_together: bool = False,
) -> any:
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.widow_control = True
    if first_indent:
        pf.first_line_indent = Inches(first_indent)
    if left_indent:
        pf.left_indent = Inches(left_indent)
    if page_break_before:
        pf.page_break_before = True
    if keep_with_next:
        pf.keep_with_next = True
    if keep_together:
        pf.keep_together = True
    return p


_INLINE_RE = re.compile(
    r"(\*\*.*?\*\*|\*[^*]+\*|<sub>.*?</sub>|<sup>.*?</sup>|`[^`]+`)",
    re.DOTALL,
)


def add_inline_formatted_text(
    p,
    text: str,
    base_bold: bool = False,
    base_italic: bool = False,
    size_pt: float = 12,
    base_sub: bool = False,
    base_sup: bool = False,
    font_name: str = "Times New Roman",
) -> None:
    """Recursively parse **bold**, *italic*, <sub>sub</sub>, <sup>sup</sup>, and `code` spans."""
    pos = 0
    for m in _INLINE_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos : m.start()])
            set_run_font(
                r,
                bold=base_bold,
                italic=base_italic,
                size_pt=size_pt,
                subscript=base_sub,
                superscript=base_sup,
                font_name=font_name,
            )
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            add_inline_formatted_text(p, tok[2:-2], True, base_italic, size_pt, base_sub, base_sup, font_name)
        elif tok.startswith("*") and tok.endswith("*"):
            add_inline_formatted_text(p, tok[1:-1], base_bold, True, size_pt, base_sub, base_sup, font_name)
        elif tok.startswith("<sub>") and tok.endswith("</sub>"):
            add_inline_formatted_text(p, tok[5:-6], base_bold, base_italic, size_pt, True, base_sup, font_name)
        elif tok.startswith("<sup>") and tok.endswith("</sup>"):
            add_inline_formatted_text(p, tok[5:-6], base_bold, base_italic, size_pt, base_sub, True, font_name)
        elif tok.startswith("`") and tok.endswith("`"):
            add_inline_formatted_text(p, tok[1:-1], base_bold, base_italic, size_pt, base_sub, base_sup, font_name)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(
            r,
            bold=base_bold,
            italic=base_italic,
            size_pt=size_pt,
            subscript=base_sub,
            superscript=base_sup,
            font_name=font_name,
        )


def set_cell_borders(table) -> None:
    """APA-style horizontal top/bottom/header rules only (no vertical gridlines)."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f"""
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
            <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
            <w:insideH w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    """
    )
    tblPr.append(borders)


def _set_cell_margins(cell, left_dxa: int = 55, right_dxa: int = 55, top_dxa: int = 24, bottom_dxa: int = 24) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f"""
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top_dxa}" w:type="dxa"/>
            <w:left w:w="{left_dxa}" w:type="dxa"/>
            <w:bottom w:w="{bottom_dxa}" w:type="dxa"/>
            <w:right w:w="{right_dxa}" w:type="dxa"/>
        </w:tcMar>
        """
    )
    tcPr.append(tcMar)


def add_apa_table(
    doc: Document,
    label: str,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    note: str | None = None,
    col_widths: list[float] | None = None,
    font_size: float = 8.5,
    page_break_before: bool = False,
    add_spacer: bool = True,
) -> None:
    p_lbl = make_para(doc, line_spacing=1.15, page_break_before=page_break_before, keep_with_next=True)
    p_lbl.paragraph_format.space_before = Pt(6)
    p_lbl.paragraph_format.space_after = Pt(2)
    add_inline_formatted_text(p_lbl, label, base_bold=True, size_pt=10.5)
    p_title = make_para(doc, line_spacing=1.15, keep_with_next=True)
    p_title.paragraph_format.space_after = Pt(4)
    add_inline_formatted_text(p_title, title, base_italic=True, size_pt=10.5)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_borders(table)
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    if col_widths:
        for ci, w_in in enumerate(col_widths[: len(headers)]):
            table.columns[ci].width = Inches(w_in)

    hdr_trPr = table.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for ci, h in enumerate(headers):
        cell = table.rows[0].cells[ci]
        if col_widths and ci < len(col_widths):
            cell.width = Inches(col_widths[ci])
        _set_cell_margins(cell, left_dxa=50, right_dxa=50, top_dxa=28, bottom_dxa=28)
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        add_inline_formatted_text(p, h, base_bold=True, size_pt=font_size)

    for ri, row in enumerate(rows):
        row_trPr = table.rows[ri + 1]._tr.get_or_add_trPr()
        row_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            if col_widths and ci < len(col_widths):
                cell.width = Inches(col_widths[ci])
            _set_cell_margins(cell, left_dxa=50, right_dxa=50, top_dxa=20, bottom_dxa=20)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.space_before = Pt(1.0)
            p.paragraph_format.space_after = Pt(1.0)
            add_inline_formatted_text(p, str(val), size_pt=font_size)

    if note:
        p_note = make_para(doc, line_spacing=1.15)
        p_note.paragraph_format.space_before = Pt(3)
        p_note.paragraph_format.space_after = Pt(6)
        add_inline_formatted_text(p_note, f"*Note.* {note}", size_pt=9.5)
    if add_spacer:
        p_sp = make_para(doc, line_spacing=1.0)
        p_sp.paragraph_format.space_after = Pt(4)


def add_apa_figure(
    doc: Document,
    label: str,
    title: str,
    img_path: Path,
    width_in: float = 6.2,
    note: str | None = None,
    page_break_before: bool = False,
    add_spacer: bool = True,
) -> None:
    p_lbl = make_para(doc, line_spacing=1.15, page_break_before=page_break_before, keep_with_next=True)
    p_lbl.paragraph_format.space_before = Pt(6)
    p_lbl.paragraph_format.space_after = Pt(2)
    add_inline_formatted_text(p_lbl, label, base_bold=True, size_pt=10.5)
    p_title = make_para(doc, line_spacing=1.15, keep_with_next=True)
    p_title.paragraph_format.space_after = Pt(4)
    add_inline_formatted_text(p_title, title, base_italic=True, size_pt=10.5)
    p_img = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, keep_with_next=bool(note))
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))
    if note:
        p_note = make_para(doc, line_spacing=1.15)
        p_note.paragraph_format.space_before = Pt(3)
        p_note.paragraph_format.space_after = Pt(6)
        add_inline_formatted_text(p_note, f"*Note.* {note}", size_pt=9.5)
    if add_spacer:
        p_sp = make_para(doc, line_spacing=1.0)
        p_sp.paragraph_format.space_after = Pt(4)


def add_code_box(doc: Document, text: str) -> None:
    """Compact shaded monospaced box for verbatim Appendix skill instructions."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.5)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F6F8FA"/>'))
    tcPr.append(
        parse_xml(
            f"""
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:left w:val="single" w:sz="8" w:space="0" w:color="64748B"/>
                <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
            </w:tcBorders>
            """
        )
    )
    _set_cell_margins(cell, left_dxa=110, right_dxa=110, top_dxa=55, bottom_dxa=55)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.04
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text.strip())
    set_run_font(r, size_pt=8.0, font_name="Consolas")
    p_sp = make_para(doc, line_spacing=1.0)
    p_sp.paragraph_format.space_after = Pt(4)


def _render_blocks(doc: Document, blocks: list[dict], default_ls: float = 1.15, default_pt: float = 11.0, default_after: float = 5.0) -> None:
    for idx, block in enumerate(blocks):
        next_breaks = (idx + 1 < len(blocks) and bool(blocks[idx + 1].get("page_break_before", False))) or (idx + 1 == len(blocks))
        btype = block["type"]
        pbb = bool(block.get("page_break_before", False))
        if btype == "h1":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=default_ls, page_break_before=pbb, keep_with_next=True)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            add_inline_formatted_text(p, block["text"], base_bold=True, size_pt=default_pt + 1)
        elif btype == "h2":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=default_ls, page_break_before=pbb, keep_with_next=True)
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            add_inline_formatted_text(p, block["text"], base_bold=True, size_pt=default_pt)
        elif btype == "h3":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=default_ls, page_break_before=pbb, keep_with_next=True)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            add_inline_formatted_text(p, block["text"], base_bold=True, base_italic=True, size_pt=default_pt)
        elif btype == "p":
            indent = block.get("first_indent", 0.0)
            ls = block.get("line_spacing", default_ls)
            kt = bool(block.get("keep_together", False))
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=indent, line_spacing=ls, page_break_before=pbb, keep_together=kt)
            p.paragraph_format.space_after = Pt(default_after)
            add_inline_formatted_text(p, block["text"], size_pt=block.get("font_size", default_pt))
        elif btype == "blockquote":
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, left_indent=0.5, line_spacing=default_ls, page_break_before=pbb)
            p.paragraph_format.space_after = Pt(default_after)
            add_inline_formatted_text(p, block["text"], size_pt=default_pt)
        elif btype == "code_box":
            add_code_box(doc, block["text"])
        elif btype == "table":
            is_land = bool(block.get("landscape", False))
            if is_land:
                s_land = doc.add_section(WD_SECTION.NEW_PAGE)
                s_land.orientation = WD_ORIENT.LANDSCAPE
                s_land.page_width = Inches(11.0)
                s_land.page_height = Inches(8.5)
                s_land.top_margin = Inches(1.0)
                s_land.bottom_margin = Inches(1.0)
                s_land.left_margin = Inches(1.0)
                s_land.right_margin = Inches(1.0)
                s_land.header.is_linked_to_previous = True
            add_apa_table(
                doc,
                block["label"],
                block["title"],
                block["headers"],
                block["rows"],
                block.get("note"),
                block.get("col_widths"),
                block.get("font_size", 8.5),
                False if is_land else pbb,
                add_spacer=not next_breaks and not is_land,
            )
            if is_land:
                s_port = doc.add_section(WD_SECTION.NEW_PAGE)
                s_port.orientation = WD_ORIENT.PORTRAIT
                s_port.page_width = Inches(8.5)
                s_port.page_height = Inches(11.0)
                s_port.top_margin = Inches(1.0)
                s_port.bottom_margin = Inches(1.0)
                s_port.left_margin = Inches(1.0)
                s_port.right_margin = Inches(1.0)
                s_port.header.is_linked_to_previous = True
        elif btype == "figure":
            add_apa_figure(
                doc,
                block["label"],
                block["title"],
                Path(block["path"]),
                block.get("width_in", 6.2),
                block.get("note"),
                page_break_before=pbb,
                add_spacer=not next_breaks,
            )


def build_docx_from_json(spec_path: Path, out_docx: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    doc = Document()

    arxiv_mode = spec.get("layout_mode", "arxiv_single") == "arxiv_single"
    default_ls = 1.15 if arxiv_mode else 2.0
    default_pt = 11.0 if arxiv_mode else 12.0
    default_after = 5.5 if arxiv_mode else 0.0

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(default_pt)

    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    add_top_right_page_numbers(sec)

    # 1. Title Block + Abstract (single-spaced arXiv layout puts Title, Author, Abstract, Body cleanly)
    p_title = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=default_ls, keep_with_next=True)
    p_title.paragraph_format.space_after = Pt(8)
    add_inline_formatted_text(p_title, spec["title"], base_bold=True, size_pt=13.5)

    for line in spec["title_page_lines"]:
        p = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=default_ls)
        p.paragraph_format.space_after = Pt(4)
        add_inline_formatted_text(p, line, size_pt=10.5)

    if not spec.get("is_supplementary", False):
        p_abs_h = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=default_ls, keep_with_next=True)
        p_abs_h.paragraph_format.space_before = Pt(8)
        p_abs_h.paragraph_format.space_after = Pt(4)
        add_inline_formatted_text(p_abs_h, "Abstract", base_bold=True, size_pt=default_pt + 1)

        p_abs = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=0.0, line_spacing=default_ls)
        p_abs.paragraph_format.space_after = Pt(5)
        add_inline_formatted_text(p_abs, spec["abstract"], size_pt=default_pt)

        p_kw = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=0.0, line_spacing=default_ls)
        p_kw.paragraph_format.space_after = Pt(10)
        add_inline_formatted_text(p_kw, "**Keywords:** " + ", ".join(spec["keywords"]), size_pt=10.5)

    # 2. Body Sections
    _render_blocks(doc, spec["body"], default_ls=default_ls, default_pt=default_pt, default_after=default_after)

    # 3. References
    if spec.get("references"):
        p_ref_h = make_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=default_ls, page_break_before=True, keep_with_next=True)
        p_ref_h.paragraph_format.space_after = Pt(6)
        add_inline_formatted_text(p_ref_h, "References", base_bold=True, size_pt=default_pt + 1)
        for ref in spec["references"]:
            p = make_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent=-0.35, left_indent=0.35, line_spacing=default_ls, keep_together=True)
            p.paragraph_format.space_after = Pt(4)
            add_inline_formatted_text(p, ref, size_pt=10.5)

    # 4. Optional Appendix (fresh page after References)
    appendix = spec.get("appendix") or []
    if appendix:
        _render_blocks(doc, appendix, default_ls=default_ls, default_pt=10.5, default_after=4.0)

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    print(f"Saved manuscript DOCX -> {out_docx}")


def export_pdf_via_word(docx_path: Path, pdf_path: Path) -> None:
    """Export .docx to .pdf using local MS Word COM automation via PowerShell."""
    import subprocess

    d_abs = str(docx_path.resolve()).replace("'", "''")
    p_abs = str(pdf_path.resolve()).replace("'", "''")
    ps_script = (
        "$word = New-Object -ComObject Word.Application; "
        "$word.Visible = $false; "
        f"$doc = $word.Documents.Open('{d_abs}', $false, $true); "
        f"$doc.ExportAsFixedFormat('{p_abs}', 17); "
        "$doc.Close($false); "
        "$word.Quit()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
    print(f"Exported PDF via MS Word -> {pdf_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--pdf", default="", help="Optional output PDF path via MS Word COM")
    args = parser.parse_args()
    out_docx = Path(args.out)
    build_docx_from_json(Path(args.spec), out_docx)
    if args.pdf:
        export_pdf_via_word(out_docx, Path(args.pdf))
