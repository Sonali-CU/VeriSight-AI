"""
VeriSight AI (v2.3) — Comprehensive 40-Page Capstone & Engineering Report Generator (.docx)
=========================================================================================
Generates `docs/VeriSight_AI_Project_Report_40Pages.docx` aligned with Chanakya University
academic formatting and updated across every v2.3 upgrade:
  - Scrollable 3-section model-agnostic React 19 UI
  - Dual Authentic/Real + Fake/AI technical evidence + layman conclusions (explainability.py)
  - 80-clip held-out evaluation suite (10 Real + 10 Fake x 4 modalities)
  - Transparent Deepfake-Eval-2024 gating & CC-BY-SA-4.0 evaluation compliance
  - All genuine charts, diagrams, MediaPipe plots, 80-sample tables, and UI screenshots
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_ROOT / "docs"
FIG_DIR = DOCS_DIR / "figures"
SHOT_DIR = DOCS_DIR / "screenshots"
FORENSICS_DIR = PROJECT_ROOT / "forensics_output"
LOGO_PATH = Path(r"C:\Users\DELL\Desktop\images\assets\chanakya_logo.jpg")
OUT_DOCX = DOCS_DIR / "VeriSight_AI_Project_Report_40Pages.docx"
TOC_CACHE = DOCS_DIR / "_toc_page_cache.json"

NAVY = RGBColor(0x13, 0x29, 0x4B)
ACCENT = RGBColor(0x1D, 0x4E, 0xD8)
VIOLET = RGBColor(0x6D, 0x28, 0xD9)
EMERALD = RGBColor(0x05, 0x96, 0x69)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BODY_DARK = RGBColor(0x1E, 0x29, 0x3B)
CODE_DARK = RGBColor(0x0F, 0x17, 0x2A)


def add_rich_runs(
    p,
    text: str,
    font_size: float | None = None,
    base_color: RGBColor = BODY_DARK,
    bold_color: RGBColor = NAVY,
    base_bold: bool = False,
    base_italic: bool = False,
):
    """Parse lightweight **bold** and `code` tokens into native Word runs."""
    tokens = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", str(text))
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            run = p.add_run(tok[2:-2])
            run.font.bold = True
            run.font.color.rgb = bold_color
            if font_size is not None:
                run.font.size = Pt(font_size)
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            run = p.add_run(tok[1:-1])
            run.font.name = "Consolas"
            run.font.color.rgb = CODE_DARK
            run.font.size = Pt(max(7.4, (font_size or 10.2) - 0.6))
        else:
            run = p.add_run(tok)
            run.font.color.rgb = base_color
            if base_bold:
                run.font.bold = True
            if base_italic:
                run.font.italic = True
            if font_size is not None:
                run.font.size = Pt(font_size)


def _set_cell_bg(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=75, bottom=75, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="13294B"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def _repeat_header_row(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def _add_page_number_fields(run):
    for node_xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ]:
        run._r.append(parse_xml(node_xml))


def _add_numpages_fields(run):
    for node_xml in [
        r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"),
        r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"),
        r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"),
    ]:
        run._r.append(parse_xml(node_xml))


def configure_styles(doc: Document):
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.82)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = BODY_DARK
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18

    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run("VeriSight AI v2.3 · Explainable Multimodal Deepfake & Generative AI Forensics")
    hrun.font.name = "Calibri"
    hrun.font.size = Pt(8.5)
    hrun.font.color.rgb = MUTED
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)

    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr1 = fp.add_run("Chanakya University · School of Engineering  |  Sonali Gupta (CU23BCA0060A)   |   Page ")
    fr1.font.name = "Calibri"
    fr1.font.size = Pt(8.5)
    fr1.font.color.rgb = MUTED
    fr_pg = fp.add_run()
    fr_pg.font.name = "Calibri"
    fr_pg.font.size = Pt(8.5)
    fr_pg.font.color.rgb = NAVY
    _add_page_number_fields(fr_pg)
    fr2 = fp.add_run(" of ")
    fr2.font.name = "Calibri"
    fr2.font.size = Pt(8.5)
    fr2.font.color.rgb = MUTED
    fr_num = fp.add_run()
    fr_num.font.name = "Calibri"
    fr_num.font.size = Pt(8.5)
    fr_num.font.color.rgb = NAVY
    _add_numpages_fields(fr_num)
    pBdr_f = parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>')
    fp._p.get_or_add_pPr().append(pBdr_f)


def add_chapter_heading(doc: Document, num: str, title: str, page_break: bool = True):
    pk = doc.add_paragraph()
    if page_break:
        pk.paragraph_format.page_break_before = True
    pk.paragraph_format.space_before = Pt(2)
    pk.paragraph_format.space_after = Pt(1)
    pk.paragraph_format.keep_with_next = True
    kicker_txt = num.upper() if num.lower().startswith("appendix") else f"CHAPTER {num}"
    rk = pk.add_run(kicker_txt)
    rk.font.name = "Calibri"
    rk.font.size = Pt(9.5)
    rk.font.bold = True
    rk.font.color.rgb = ACCENT

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = "Cambria"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="4" w:color="1D4ED8"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)
    return p


def add_h2(doc: Document, title: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title.replace("`", ""))
    r.font.name = "Cambria"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p


def add_h3(doc: Document, title: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title.replace("`", ""))
    r.font.name = "Calibri"
    r.font.size = Pt(11.0)
    r.font.bold = True
    r.font.color.rgb = ACCENT
    return p


def add_para(doc: Document, text: str, bold_prefix: str | None = None, space_after: float = 5.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.18
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.bold = True
        rb.font.color.rgb = NAVY
        rb.font.size = Pt(10.3)
    add_rich_runs(p, text, font_size=10.3, base_color=BODY_DARK)
    return p


def add_bullet(doc: Document, lead: str, body: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3.2)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if lead:
        add_rich_runs(p, lead + " ", font_size=10.2, base_color=NAVY, bold_color=NAVY, base_bold=True)
    add_rich_runs(p, body, font_size=10.2, base_color=BODY_DARK)
    return p


def add_formula_box(doc: Document, label: str, formula: str, note: str = ""):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.55)
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.55)
    _set_cell_bg(cell, "F8FAFC")
    _set_cell_margins(cell, top=65, bottom=65, left=130, right=110)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="18" w:space="0" w:color="6D28D9"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f"</w:tcBorders>"
        )
    )
    _prevent_row_split(tbl.rows[0])
    cp = cell.paragraphs[0]
    cp.paragraph_format.space_after = Pt(2)
    rl = cp.add_run(label + "\n")
    rl.font.size = Pt(9.2)
    rl.font.bold = True
    rl.font.color.rgb = VIOLET
    rf = cp.add_run(formula)
    rf.font.name = "Consolas"
    rf.font.size = Pt(9.2)
    rf.font.color.rgb = CODE_DARK
    if note:
        rn = cp.add_run("\n" + note)
        rn.font.size = Pt(8.8)
        rn.font.italic = True
        rn.font.color.rgb = SLATE
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_callout(doc: Document, title: str, text: str, border_hex: str = "1D4ED8", bg_hex: str = "F1F5F9"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.55)
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.55)
    _set_cell_bg(cell, bg_hex)
    _set_cell_margins(cell, top=85, bottom=85, left=140, right=120)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f"</w:tcBorders>"
        )
    )
    _prevent_row_split(tbl.rows[0])
    cp = cell.paragraphs[0]
    cp.paragraph_format.space_after = Pt(2)
    add_rich_runs(cp, title.replace("`", "") + "\n", font_size=10.0, base_color=NAVY, bold_color=NAVY, base_bold=True)
    add_rich_runs(cp, text, font_size=9.3, base_color=SLATE)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    font_pt: float = 8.6,
):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    _repeat_header_row(hdr_row)
    _prevent_row_split(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_bg(cell, "13294B")
        _set_cell_margins(cell, top=65, bottom=65, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(str(h_text).replace("`", ""))
        run.font.bold = True
        run.font.size = Pt(font_pt)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        _prevent_row_split(row)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Inches(col_widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_bg(cell, bg)
            _set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if j == 0:
                add_rich_runs(p, str(val), font_size=font_pt, base_color=NAVY, bold_color=NAVY, base_bold=True)
            else:
                add_rich_runs(p, str(val), font_size=font_pt, base_color=BODY_DARK, bold_color=NAVY)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)
    return tbl


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.35):
    if not img_path.is_file():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(6)
    add_rich_runs(p_cap, caption.replace("`", ""), font_size=8.6, base_color=MUTED, base_italic=True)


def add_two_figures(doc: Document, path1: Path, cap1: str, path2: Path, cap2: str, each_w: float = 3.12):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for r in tbl.rows:
        _prevent_row_split(r)
    for col_idx, (p, cap) in enumerate([(path1, cap1), (path2, cap2)]):
        c_img = tbl.cell(0, col_idx)
        c_img.width = Inches(each_w + 0.1)
        _set_cell_margins(c_img, top=30, bottom=20, left=35, right=35)
        pi = c_img.paragraphs[0]
        pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after = Pt(0)
        if p.is_file():
            pi.add_run().add_picture(str(p), width=Inches(each_w))

        c_cap = tbl.cell(1, col_idx)
        c_cap.width = Inches(each_w + 0.1)
        _set_cell_margins(c_cap, top=10, bottom=40, left=35, right=35)
        pc = c_cap.paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(0)
        add_rich_runs(pc, cap.replace("`", ""), font_size=8.0, base_color=MUTED, base_italic=True)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def pg_label(toc_map: dict[str, str], key: str, fallback: str) -> str:
    return str(toc_map.get(key, fallback))


def build_report(toc_map: dict[str, str] | None = None):
    if toc_map is None and TOC_CACHE.is_file():
        try:
            toc_map = json.loads(TOC_CACHE.read_text(encoding="utf-8"))
        except Exception:
            toc_map = {}
    toc_map = toc_map or {}

    genai_json = json.loads((PROJECT_ROOT / "models" / "image" / "genai_eval_metrics.json").read_text(encoding="utf-8"))
    w2v_json = json.loads((PROJECT_ROOT / "models" / "audio" / "wav2vec2_eval_metrics.json").read_text(encoding="utf-8"))
    cnn_json = json.loads((PROJECT_ROOT / "models" / "audio" / "verisight_audio_cnn_metadata.json").read_text(encoding="utf-8"))
    eval_bank_json = json.loads((PROJECT_ROOT / "models" / "eval_bank_results.json").read_text(encoding="utf-8"))
    eval_manifest_json = json.loads((PROJECT_ROOT / "data" / "eval_bank" / "eval_bank_manifest.json").read_text(encoding="utf-8"))

    audio_hist_rows = []
    with (PROJECT_ROOT / "models" / "audio" / "audio_training_history.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            audio_hist_rows.append(row)

    doc = Document()
    configure_styles(doc)

    # =========================================================================
    # PAGE 1: OFFICIAL UNIVERSITY COVER PAGE
    # =========================================================================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(6)
    p_inst.paragraph_format.space_after = Pt(4)
    r_inst = p_inst.add_run("CHANAKYA UNIVERSITY\n")
    r_inst.font.name = "Cambria"
    r_inst.font.size = Pt(21)
    r_inst.font.bold = True
    r_inst.font.color.rgb = NAVY
    r_dept = p_inst.add_run("School of Engineering · Department of Computer Science & Applications\nBengaluru, Karnataka, India")
    r_dept.font.name = "Calibri"
    r_dept.font.size = Pt(11)
    r_dept.font.color.rgb = SLATE

    logo_added = False
    try:
        if LOGO_PATH.is_file():
            with LOGO_PATH.open("rb"):
                pass
            p_logo = doc.add_paragraph()
            p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_logo.paragraph_format.space_before = Pt(10)
            p_logo.paragraph_format.space_after = Pt(10)
            p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(1.3))
            logo_added = True
    except OSError:
        logo_added = False
    if not logo_added:
        add_callout(
            doc,
            "CHANAKYA UNIVERSITY · SCHOOL OF ENGINEERING",
            "Department of Computer Science & Applications — Bachelor of Computer Applications (BCA) Capstone Dissertation",
            border_hex="13294B",
            bg_hex="F8FAFC",
        )

    p_prog = doc.add_paragraph()
    p_prog.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_prog.paragraph_format.space_after = Pt(10)
    rp = p_prog.add_run("BACHELOR OF COMPUTER APPLICATIONS (BCA · 2023–2027)\nCOMPREHENSIVE PROJECT DISSERTATION & TECHNICAL EVALUATION REPORT")
    rp.font.bold = True
    rp.font.size = Pt(10.5)
    rp.font.color.rgb = ACCENT

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run(
        "VERISIGHT AI (v2.3): AN EXPLAINABLE\nMULTIMODAL DEEPFAKE & GENERATIVE AI\nDETECTION SYSTEM WITH DUAL-EVIDENCE FORENSICS"
    )
    rt.font.name = "Cambria"
    rt.font.size = Pt(18.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(14)
    rs = p_sub.add_run(
        "Scrollable Model-Agnostic React 19 Client · Asynchronous FastAPI Engine · Dual Real/Fake Proof & Layman Reasoning ·\n"
        "FF++ EfficientNet-B0 + Dual-Scale GenAI · Log-Mel CNN + Wav2Vec 2.0 · 16-Frame Face-ROI BiLSTM · 80-Clip Held-Out Suite"
    )
    rs.font.size = Pt(9.8)
    rs.font.italic = True
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Academic & Technical Metadata", "Verified System Specification"],
        [
            ["Student Investigator", "Sonali Gupta (Register No.: CU23BCA0060A)"],
            ["Faculty Supervisor", "Dr. Bharath Setturu · School of Engineering, Chanakya University"],
            ["System Edition & Serving URL", "VeriSight AI v2.3 · Local HTTP `http://127.0.0.1:8000` (Swagger `/docs`)"],
            ["GitHub Source Repository", "https://github.com/Sonali-CU/VeriSight-AI"],
            ["Visual & GenAI Detectors", "Source-Disjoint FF++ `EfficientNet-B0` + Dual-Scale `2570-d` GenAI + 2D Hann-FFT/SRM"],
            ["Acoustic Anti-Spoof Hybrid", "64-Band `AudioSpoofCNN` (`45%`) + Frozen `WAV2VEC2_BASE` (`94.3M`) Trained Head (`55%`)"],
            ["Video & Fusion Pipeline", "16-Frame Face-ROI `TemporalLSTM` + Calibrated `35/35/30` Late Fusion (`ffprobe` `50/50`)"],
            ["Verification Benchmarks", "`80`-Clip Held-Out Bank (`10R/10F` × 4 Modalities) · `21/21` Pytest Passing · Vite `tsc -b` Clean"],
            ["External Benchmark Audit", "`nuriachandra/Deepfake-Eval-2024` (`HTTP 200` meta / `HTTP 403` awaiting author review; `CC-BY-SA-4.0`)"],
            ["Submission Date", "December 2026"],
        ],
        [2.25, 4.30],
        font_pt=8.9,
    )

    # =========================================================================
    # PAGE 2: CANDIDATE DECLARATION, SUPERVISOR CERTIFICATE, ACKNOWLEDGEMENT & ABSTRACT
    # =========================================================================
    doc.add_page_break()
    add_h2(doc, "Candidate Declaration")
    add_para(
        doc,
        "I, **Sonali Gupta** (Register No. `CU23BCA0060A`), a student of the Bachelor of Computer Applications (BCA) program at "
        "Chanakya University, Bengaluru, hereby declare that this capstone project dissertation titled \"VeriSight AI (v2.3): An Explainable "
        "Multimodal Deepfake and Generative AI Detection System with Dual-Evidence Forensics\" is an authentic record of architecture design, "
        "dataset partitioning, model training, explainability engineering, and empirical software evaluation executed by me under the guidance "
        "of **Dr. Bharath Setturu**. All confusion matrices, ROC-AUC scores, Equal Error Rates (EER), per-sample benchmark tables across "
        "the 80-clip evaluation bank, automated test outputs, and access gating statuses reflect direct executions on genuine files without "
        "fabricated or inflated figures."
    )

    add_h2(doc, "Faculty Supervisor Certificate")
    add_para(
        doc,
        "Certified that the software project and technical documentation presented herein were carried out by Ms. Sonali Gupta (`CU23BCA0060A`) "
        "under my supervision in fulfillment of the BCA curriculum at the School of Engineering, Chanakya University. The multi-modal inference "
        "modules, source-disjoint model checkpoints, held-out 10-Real/10-Fake benchmarks across all four modalities, dual-sided explainability "
        "outputs, and cryptographic chain-of-custody records have been inspected and validated."
    )
    add_styled_table(
        doc,
        ["Signatory Role", "Full Name & Affiliation", "Signature & Date"],
        [
            ["Project Supervisor", "Dr. Bharath Setturu · School of Engineering, Chanakya University", "________________________"],
            ["Student Investigator", "Sonali Gupta (Register No.: CU23BCA0060A) · BCA 2023–2027", "________________________"],
        ],
        [1.55, 3.25, 1.75],
        font_pt=8.8,
    )

    add_h2(doc, "Acknowledgement")
    add_para(
        doc,
        "I convey my deepest gratitude to **Dr. Bharath Setturu** for continuous scholarly mentorship, insistence on zero-leakage source-disjoint "
        "benchmarking, and guidance on balancing mathematical precision with plain-language forensic transparency. I also extend my appreciation "
        "to the faculty and peers at Chanakya University's School of Engineering and the open-source research communities behind FaceForensics++, "
        "ASVspoof 2019 LA, WaveFake, Hugging Face Datasets, PyTorch, FastAPI, Three.js, and MediaPipe."
    )

    add_h2(doc, "Executive Abstract")
    add_para(
        doc,
        "Synthetic media threats now span two fundamentally distinct paradigms: localized **facial manipulation** (face-swapping and puppeteering) "
        "and end-to-end **generative AI synthesis** (latent diffusion portraits, rectified-flow images, generative video clips, and zero-shot neural "
        "voice cloning). Closed-source black-box detectors offer a raw percentage without physical justification, leave non-technical investigators "
        "confused, and transmit private media to external servers. **VeriSight AI (v2.3)** resolves these failures through a local, CPU-deployable "
        "multimodal forensic platform spanning Image, Audio, Video, and Audio-Visual Late Fusion."
    )
    add_para(
        doc,
        "In v2.3, every classification endpoint returns **both** quantitative technical evidence supporting authenticity (`real_evidence[]`) and "
        "quantitative evidence indicating manipulation (`fake_evidence[]`), followed by a `technical_explanation` formula summary and a plain-English "
        "`layman_explanation` pointing directly to the observed metrics. The frontend was refactored into a scrollable three-section experience whose "
        "cards remain model-agnostic while reading live backend specifications via `GET /api/v1/system/overview`. Across an **80-sample strictly "
        "held-out benchmark (10 Real + 10 Fake per modality)**, VeriSight achieved **95.0% accuracy (0.98 AUC)** on Image, **85.0% (0.94 AUC)** on "
        "Audio, **60.0% (0.71 AUC)** on Video-only compressed frames, and **80.0% (0.93 AUC)** under Multimodal Fusion—demonstrating a +20-point "
        "accuracy recovery when voice and temporal streams reinforce visual detection. Larger cohort validations confirm **0.9682 GenAI test AUC** "
        "(`N=138`), **0.9819 audio hybrid AUC (5.38% EER)** across 390 unseen ASVspoof LA attacks (`A07–A19`), **93.75% FF++ temporal BiLSTM accuracy "
        "(0.9844 AUC)**, and **21/21 passing backend automated tests**."
    )

    # =========================================================================
    # PAGE 3: TABLE OF CONTENTS, LIST OF FIGURES & LIST OF TABLES
    # =========================================================================
    doc.add_page_break()
    add_h2(doc, "Table of Contents")
    add_styled_table(
        doc,
        ["Chapter / Section", "Title & Technical Coverage", "Page"],
        [
            ["Front Matter", "Cover Page, Declaration, Certificate, Acknowledgement & Executive Abstract", pg_label(toc_map, "front", "1–4")],
            ["Chapter 1", "Introduction, Problem Statement, Engineering Objectives & Decision Taxonomy", pg_label(toc_map, "ch1", "5")],
            ["Chapter 2", "Theoretical Foundations, Neural Architectures & Spectral Signal Physics", pg_label(toc_map, "ch2", "7")],
            ["Chapter 3", "End-to-End 4-Tier System Architecture, Gateway Security & REST API Design", pg_label(toc_map, "ch3", "10")],
            ["Chapter 4", "Multimodal Detection Engines: Visual, Acoustic, Temporal Video & Fusion", pg_label(toc_map, "ch4", "14")],
            ["Chapter 5", "Dual-Evidence Explainability Engine & Scrollable Frontend Engineering", pg_label(toc_map, "ch5", "16")],
            ["Chapter 6", "Dataset Curation, Source-Disjoint Splits & Deepfake-Eval-2024 Governance", pg_label(toc_map, "ch6", "22")],
            ["Chapter 7", "Empirical Quantitative Benchmarks, Complete 80-Clip Tables & Ablations", pg_label(toc_map, "ch7", "25")],
            ["Chapter 8", "Qualitative Live Forensic Case Studies & Signal Root-Cause Analyses", pg_label(toc_map, "ch8", "31")],
            ["Chapter 9", "Automated Pytest Suite, CPU Latency Profiling & Security Controls", pg_label(toc_map, "ch9", "35")],
            ["Chapter 10", "Honest Limitations, Deployment Guide, Future Scope, Conclusion & References", pg_label(toc_map, "ch10", "36")],
            ["Appendix A", "Complete Project Directory Structure & Engineering Deliverables", pg_label(toc_map, "appa", "38")],
            ["Appendix B", "Dual-Evidence API Schema Excerpt & Live Instructor Demo Playbook", pg_label(toc_map, "appb", "39")],
        ],
        [1.15, 4.70, 0.70],
        font_pt=8.4,
    )

    add_h2(doc, "List of Figures & Technical Diagrams")
    add_styled_table(
        doc,
        ["Figure", "Caption Summary", "Chapter"],
        [
            ["Figure 3.1", "VeriSight AI v2.3 Four-Tier Non-Blocking Multimodal Architecture Diagram", "Ch. 3"],
            ["Figure 3.2", "Dual-Evidence Explainability & Decoupled API Lifecycle Flow Diagram", "Ch. 3"],
            ["Figure 3.3", "Interactive FastAPI OpenAPI / Swagger Endpoint Documentation (`12_fastapi_swagger_docs.png`)", "Ch. 3"],
            ["Figure 4.1", "AudioSpoofCNN Convergence Curves: Train/Dev Loss & Dev ROC-AUC (`fig_doc_audio_training_curves.png`)", "Ch. 4"],
            ["Figure 4.2a–b", "MediaPipe 468-Point Facial Landmarks: Eye Aspect Ratio (EAR) & Mouth (MAR) Timelines", "Ch. 4"],
            ["Figure 5.1", "Live v2.3 UI: Dual Real/Fake Technical Proof + Layman Conclusion + Grad-CAM (`v23_dual_evidence_proof.png`)", "Ch. 5"],
            ["Figure 5.2", "Live v2.3 UI: Backend-Served Pipeline Stages & Session Verification Ledger (`v23_backend_overview_ledger.png`)", "Ch. 5"],
            ["Figure 5.3", "Interactive 3D Holographic Globe & Spatial Threat Network (`01_dashboard_globe.png`)", "Ch. 5"],
            ["Figure 5.4", "Interactive 3D Acoustic Mel Topography & Dual-Domain Telemetry (`06_analyze_audio_real_3d_spectrogram.png`)", "Ch. 5"],
            ["Figure 5.5", "Multimodal Late Fusion Convergence View & Audit Custody Panel (`09` & `10` screenshots)", "Ch. 5"],
            ["Figure 7.1", "10 Real vs. 10 Fake Held-Out Accuracy & ROC-AUC Comparison (`fig_v23_eval_bank_10v10.png`)", "Ch. 7"],
            ["Figure 7.2", "2x2 Confusion Matrix Grid Across All 80 Held-Out Samples (`fig_doc_confusion_matrices_80.png`)", "Ch. 7"],
            ["Figure 7.3", "Held-Out Fake Risk Score Separation & `[0.44, 0.56]` Uncertainty Zone (`fig_doc_score_separation_80.png`)", "Ch. 7"],
            ["Figure 7.4", "Dual-Scale GenAI Held-Out Per-Generator Accuracy & JPEG Q85 Robustness (`fig_v2_genai_benchmarks.png`)", "Ch. 7"],
            ["Figure 7.5", "Unseen ASVspoof LA Eval Ablation (N=390) & Per-Attack `A07–A19` Recall (`fig_v2_audio_unseen_attacks.png`)", "Ch. 7"],
            ["Figure 7.6", "Video Face-ROI Crop Impact & End-to-End CPU Latency Speedup (`fig_v2_video_and_latency.png`)", "Ch. 7"],
            ["Figures 8.1–8.4", "Case Study Captures: Real Portrait vs GPT-Image, AI Voice TTS & Video Frame Timeline", "Ch. 8"],
        ],
        [1.10, 4.75, 0.70],
        font_pt=8.1,
    )

    add_h2(doc, "List of Structured Tables")
    add_styled_table(
        doc,
        ["Table", "Table Description", "Chapter"],
        [
            ["Table 1.1", "Core Engineering Objectives vs. Implemented VeriSight v2.3 Resolutions", "Ch. 1"],
            ["Table 1.2", "Four-Class Forensic Decision Taxonomy (`AUTHENTIC_REAL` to `INCONCLUSIVE`)", "Ch. 1"],
            ["Table 2.1", "Comparative Literature & Paradigm Analysis vs. VeriSight AI", "Ch. 2"],
            ["Table 3.1", "Complete FastAPI REST Endpoint Contract Inventory (v2.3 Routes)", "Ch. 3"],
            ["Table 3.2", "Repository Codebase & Verified Model Checkpoint Inventory with Exact Sizes", "Ch. 3"],
            ["Table 4.1", "Visual Dual-Domain Feature Vector & Calibration Parameter Thresholds", "Ch. 4"],
            ["Table 4.2", "AudioSpoofCNN Epoch-by-Epoch Training & ASVspoof LA Dev Metrics (`N=400`)", "Ch. 4"],
            ["Table 4.3", "Dynamic Late Fusion Weight Re-Normalization & Category Routing Rules", "Ch. 4"],
            ["Table 5.1", "Dual-Evidence Real vs. Fake Technical Signal Partitioning Specification", "Ch. 5"],
            ["Table 6.1", "Multi-Domain Training & Evaluation Dataset Provenance Matrix (Anti-Leakage)", "Ch. 6"],
            ["Table 6.2", "Curated 80-Sample Held-Out Evaluation Bank Composition (`10R/10F` × 4 Modalities)", "Ch. 6"],
            ["Table 6.3", "`nuriachandra/Deepfake-Eval-2024` Access Audit & CC-BY-SA-4.0 Governance", "Ch. 6"],
            ["Table 7.1", "Consolidated Benchmark Summary Across Held-Out & Specialist Cohorts", "Ch. 7"],
            ["Table 7.2–7.5", "Complete Per-Sample Results (`80` Held-Out Items: Image, Audio, Video, AV Fusion)", "Ch. 7"],
            ["Table 7.6–7.8", "GenAI Per-Generator (`N=138`), ASVspoof `A07–A19` (`N=390`) & `AudioSpoofCNN` Report", "Ch. 7"],
            ["Table 8.1–8.2", "Verbatim Held-Out Plain-English Conclusions & Signal Conflict Resolution Matrix", "Ch. 8"],
            ["Table 9.1–9.2", "Complete 21/21 Pytest Verification Ledger & Before/After CPU Latency Table", "Ch. 9"],
            ["Table 10.1 & App. A–B", "Free Deployment Matrix, Repository Directory, Demo Playbook & CPU Timing", "Ch. 10 / App."],
        ],
        [1.10, 4.75, 0.70],
        font_pt=8.1,
    )

    # =========================================================================
    # CHAPTER 1: INTRODUCTION, PROBLEM STATEMENT & OBJECTIVES
    # =========================================================================
    add_chapter_heading(doc, "1", "Introduction, Problem Statement & Engineering Objectives")

    add_h2(doc, "1.1 Synthetic Media Disinformation Context")
    add_para(
        doc,
        "Digital evidence forms the backbone of modern journalism, identity verification, financial onboarding (e-KYC), and judicial review. "
        "Yet over the past four years, synthetic media generation has evolved across two diverging technological fronts. First-generation facial "
        "manipulation systems targeted selective identity replacement inside existing videos via autoencoder decoders (FaceSwap, DeepFaceLab) or "
        "expression reenactment (Face2Face, NeuralTextures), as systematized in the FaceForensics++ benchmark. While those attacks left spatial "
        "blending seams around jawlines, noses, and eyes, contemporary generative foundation architectures—such as Latent Diffusion Models "
        "(Stable Diffusion XL 1.0, SD 2.1, Midjourney v6), Rectified-Flow Transformers (FLUX.1-dev), autoregressive multimodal renderers (OpenAI GPT-Image), "
        "and neural acoustic vocoders (HiFi-GAN, WaveGlow, ElevenLabs-style TTS)—synthesize coherent faces, full scenes, video clips, and expressive voices "
        "directly from latent noise or text prompts without any underlying optical camera sensor or human vocal tract."
    )
    add_para(
        doc,
        "This rapid proliferation creates a dangerous trust deficit: human visual and auditory inspection cannot reliably separate high-resolution diffusion "
        "portraits or cloned voice notes from authentic recordings. At the same time, commercial cloud-only deepfake APIs violate data-privacy mandates "
        "(requiring users to upload confidential recordings to external infrastructure) and operate as opaque black boxes that emit an unexplained score "
        "such as '89% Fake'. **VeriSight AI (v2.3)** directly resolves both limitations through an offline, CPU-runnable, explainable multimodal forensic "
        "workbench built on FastAPI, PyTorch, and React 19 + Three.js."
    )

    add_h2(doc, "1.2 Formal Problem Statement")
    add_para(
        doc,
        "Systematic diagnostic auditing of prior baseline deepfake detectors exposed five interconnected technical failures that VeriSight AI v2.3 was engineered to solve:"
    )
    add_bullet(
        doc,
        "Problem 1 — Cross-Paradigm Visual Blindness (FaceSwap vs. Full-Scene Diffusion):",
        "Detectors trained solely on FaceForensics++ facial crops misclassify non-swapped generative AI portraits because diffusion models generate globally coherent faces lacking "
        "paste-boundary seams. Prior to v2.2/v2.3, `AI_InstaInfluencer.png` (an unseen `1254x1254` synthetic render) was misclassified as `REAL-LIKE` (`0.388`) and several OpenAI GPT-Image scenes produced ambiguous verdicts."
    )
    add_bullet(
        doc,
        "Problem 2 — Untrained Acoustic Heads & Cross-Attack Generalization Failures:",
        "While compact Log-Mel CNNs catch fixed vocoder artifacts on seen training generators (`A01–A06`), naive 50/50 blending with an untrained orthogonal `Wav2Vec 2.0` projection head injects ~47%–58% uniform noise and fails to exploit self-supervised speech transition features on unseen attacks (`A07–A19`, `WaveFake`)."
    )
    add_bullet(
        doc,
        "Problem 3 — Wide-Shot Video Resolution Dilution & Silent-Track Crashes:",
        "Evaluating spatial CNNs or temporal LSTMs on full-frame `1080p` room interviews (such as Google/Jigsaw `DeepfakeDetection`) compresses small facial ROIs below discriminative fidelity (`0.4691` uncropped ROC-AUC). Additionally, multimodal fusion pipelines often divide by zero or fail when uploaded videos omit an audio stream."
    )
    add_bullet(
        doc,
        "Problem 4 — Flawed Legacy Heuristics & Blocking CPU Execution:",
        "Naive quantile checkerboard metrics (`mean(diff > percentile(diff, 90))`) mathematically evaluate to constant `0.1000` on every image. Furthermore, eager neural loading at module import time froze server startup (~7s), random OpenCV seeks slowed video decoding, and high-res PNG Grad-CAM encoding pushed single requests beyond 18 seconds."
    )
    add_bullet(
        doc,
        "Problem 5 — Black-Box Explanations & Frontend-Model Coupling:",
        "Presenting only 'suspicious' alerts without listing countervailing authenticity signals causes confirmation bias, while cluttering UI components with neural network class names obscures plain-English understanding for non-technical examiners."
    )

    add_h2(doc, "1.3 Core Engineering Objectives")
    add_styled_table(
        doc,
        ["Objective Domain", "Target Engineering Specification", "Verified v2.3 Implementation"],
        [
            ["Source-Disjoint Partitioning", "Zero actor, identity, file, or speaker overlap across splits.", "Union-Find FF++ clustering; speaker/attack ASVspoof splits; grouped GenAI slices."],
            ["Visual & GenAI Generalization", "Detect FaceSwaps + SDXL, Midjourney, FLUX, GPT-Image cleanly.", "FF++ Face-ROI EfficientNet + Dual-Scale `2570-d` GenAI + JPEG Q70-94 aug (`0.9682` AUC)."],
            ["Audio Unseen-Vocoder Defense", "Train Wav2Vec 2.0 classification head + preserve CNN calibration.", "Trained `WAV2VEC2_BASE` head (`0.9611` AUC) fused `45/55` -> `0.9819` AUC (`5.38%` EER)."],
            ["Dual Real & Fake Transparency", "Show quantitative proofs for BOTH Authentic and Fake before concluding.", "`explainability.py` populates `real_evidence[]`, `fake_evidence[]`, technical & layman prose."],
            ["Decoupled Scrollable UX", "Keep frontend model-agnostic; feed architecture docs from backend.", "3-section UI reads `GET /api/v1/system/overview` & `GET /api/v1/eval/bank` live."],
            ["80-Clip Held-Out Suite & Audit", "Curate 10 Real + 10 Fake across Image, Audio, Video & Fusion.", "`build_eval_bank.py` & `run_eval_bank.py` + `Deepfake-Eval-2024` 403 gating tracker."],
        ],
        [1.45, 2.30, 2.80],
        font_pt=8.3,
    )

    add_h2(doc, "1.4 Four-Class Semantic Decision Taxonomy")
    add_para(
        doc,
        "Every prediction returned by VeriSight AI maps calibrated continuous probabilities into one of four transparent forensic categories (Table 1.2) accompanied by a cryptographic `SHA-256` digest:"
    )
    add_styled_table(
        doc,
        ["Category Label", "Forensic Definition", "Quantitative Activation Condition", "UI Visual Treatment"],
        [
            ["`AUTHENTIC_REAL`", "Genuine optical camera capture or human voice", "Spoof/AI composite probability below `0.44`; natural FFT `1/f` decay & organic speech formants", "Emerald Verification Banner"],
            ["`FACIAL_DEEPFAKE`", "Localized facial swap, splice, or temporal flicker", "Overall fake `> 0.56` AND Face-ROI Spatial/BiLSTM risk outweighs full-frame GenAI synthesis score", "Crimson Deepfake Alert"],
            ["`AI_GENERATED`", "Full-scene generative render or cloned speech", "Overall fake `> 0.56` AND Dual-Scale GenAI (+ FFT guard) or Audio Vocoder risk dominates", "Electric Violet/Magenta Alert"],
            ["`INCONCLUSIVE`", "Ambiguous compression or competing evidence", "Composite probability inside `[0.44, 0.56]` uncertainty buffer enforcing human review", "Amber Caution Advisory"],
        ],
        [1.30, 1.55, 2.45, 1.25],
        font_pt=8.1,
    )

    # =========================================================================
    # CHAPTER 2: THEORETICAL FOUNDATIONS & SIGNAL PHYSICS
    # =========================================================================
    add_chapter_heading(doc, "2", "Theoretical Foundations, Neural Architectures & Signal Physics")

    add_h2(doc, "2.1 Spatial CNN Feature Extraction & Layer-4 Grad-CAM")
    add_para(
        doc,
        "Facial manipulation artifacts—including geometric warping boundaries, subtle skin-blur transitions, and color-space mismatches—manifest as localized discriminative patterns across intermediate convolutional feature maps. VeriSight adopts **EfficientNet-B0**, which balances network depth `d`, channel width `w`, and input spatial resolution `r` via compound scaling (`224x224x3` input -> `1280`-dimensional global average-pooled feature embedding). Unlike opaque black-box pipelines, VeriSight registers forward and backward hooks on the final convolutional stage (`Layer 4`) to generate **Gradient-weighted Class Activation Mapping (Grad-CAM)** overlays:"
    )
    add_formula_box(
        doc,
        "Equation 2.1 — Layer-4 Grad-CAM Localization Map",
        "alpha_k^c = (1 / Z) * sum_i sum_j ( d(y^c) / d(A_ij^k) )\nL_GradCAM^c = ReLU( sum_k ( alpha_k^c * A^k ) )",
        "Weights channel activation maps A^k by spatial gradient importance alpha_k^c; resized and capped at 512px for rapid CPU base64 rendering."
    )

    add_h2(doc, "2.2 Dual-Scale Texture Preservation & 2D Hann-Windowed FFT Physics")
    add_para(
        doc,
        "Modern latent diffusion generators produce globally consistent anatomy with few visible blending borders. When a high-resolution 1254x1254 AI portrait is downscaled aggressively to 224x224 via bilinear interpolation, fine upsampling residuals and synthetic pore uniformity vanish. VeriSight preserves both semantic layout and sensor-scale micro-texture through a **Dual-Scale (2570-d) Representation**: concatenating L2-normalized 1280-d features from the global 224x224 image, 1280-d features from an aspect-preserved centered 256x256 crop, and 10 physical frequency/noise forensics measurements."
    )
    add_para(
        doc,
        "Physically, authentic optical lenses follow an inverse power-law (`~1/f^alpha`) spatial frequency decay: structural low frequencies hold high energy while stochastic fine detail attenuates smoothly toward high spatial frequencies. Deconvolution and latent-upsampling stages inside diffusion decoders distort this decay curve, leaving elevated high-frequency spectral floors and subtle periodic grid peaks. To measure this cleanly without boundary wrap-around leakage, VeriSight applies a **2D Hann window** `H(x,y) = h_x(x) * h_y(y)` on zero-mean grayscale patches before computing centered Fourier spectra:"
    )
    add_formula_box(
        doc,
        "Equation 2.2 — Hann-Windowed 2D FFT Spectral Ratio & Radial Decay Slope",
        "F(u, v) = fftshift( fft2( (Y - mean(Y)) * 255.0 * H_2D ) )\nM_dB(u, v) = 20 * log10(|F(u, v)| + 1e-8)\nspectral_ratio = mean(M_dB[76 <= r <= 128]) / mean(M_dB[3 <= r < 38])\nradial_decay_slope = OLS_Slope( E_radial(r) vs log10(r) ),  r in [8..119]",
        "Real camera optics yield steeper negative slopes (e.g., -102.8 dB/dec, ratio ~0.53); diffusion synthesis flattens decay above -55 dB/dec with ratio > 0.72."
    )

    add_h2(doc, "2.3 Spatial Rich Model (SRM) Sensor Residuals & Chromatic Coupling")
    add_para(
        doc,
        "Real CMOS/CCD camera hardware injects sensor shot noise and Bayer-demosaicing correlations across color channels (`R, G, B`). VeriSight applies a zero-sum `3x3` high-pass residual filter subtracting local 8-neighbor means (`R = I - mean_8(I)`) to compute: residual standard deviation `srm_residual_std`, peak-tail excess kurtosis `srm_kurtosis` (`[-3, 50]` clipped), cross-channel RGB noise correlation `rgb_noise_corr`, and chroma-to-luma high-frequency energy ratio `chroma_hf_ratio`."
    )

    add_h2(doc, "2.4 Acoustic Signal Physics: 64-Band Log-Mel & Self-Supervised Wav2Vec 2.0")
    add_para(
        doc,
        "Neural text-to-speech systems and voice-conversion vocoders often render credible vocal timbre in low frequencies while introducing unnatural stillness between adjacent frames or artificial energy drops above `4–7.2 kHz`. VeriSight evaluates two distinct representations across `16 kHz` mono waveforms:"
    )
    add_bullet(
        doc,
        "Frequency-Domain 64-Band Log-Mel CNN (`AudioSpoofCNN`, `45%` Weight):",
        "Transforms `[0:32000]` samples (`2.0s`) via Short-Time Fourier Transform (`n_fft=512`, `hop_length=160`, `64` Mel bins) -> `[1, 64, 201]` normalized tensors processed by a 3-stage `2D CNN` (`~75K` params) detecting high-frequency spectral voids and cutoff boundaries."
    )
    add_bullet(
        doc,
        "Self-Supervised `WAV2VEC2_BASE` Temporal Head (`55%` Weight):",
        "Extracts `768`-dim contextual hidden states across 12 transformer layers (`94.3M` frozen parameters pretrained on 960h speech), pools `[mean, std]` (`1536`-dim) + computes consecutive frame cosine smoothness `cos(h_t, h_{t+1})` to distinguish organic human articulatory micro-jitter from overly smooth or choppy vocoder phases."
    )

    add_h2(doc, "2.5 Recurrent Temporal Motion (`BiLSTM`) & Biological Landmark Telemetry")
    add_para(
        doc,
        "Single-frame detectors miss temporal inconsistencies across consecutive video timestamps—such as subtle face-mask jitter around the chin, discontinuous frame-to-frame lighting shifts, or abnormal eyelid dynamics. `TemporalLSTM` processes sequential sequences of `16` Face-ROI-cropped EfficientNet `1280`-dim embeddings through a Bidirectional LSTM, outputting temporal manipulation risk alongside pairwise embedding cosine coherence. Offline forensic modules (`backend/app/forensics/face_landmarks.py`, `behavior_analysis.py`) also track 468 3D MediaPipe facial landmarks to derive **Eye Aspect Ratio (EAR)** blink hysteresis and **Mouth Aspect Ratio (MAR)** articulation curves."
    )
    add_formula_box(
        doc,
        "Equation 2.3 — MediaPipe 6-Point Eye Aspect Ratio (EAR)",
        "EAR = ( ||p2 - p6|| + ||p3 - p5|| ) / ( 2 * ||p1 - p4|| )",
        "Tracks vertical eyelid opening vs horizontal span; hysteresis triggers at closure (0.12) and re-opening (0.18)."
    )

    add_h2(doc, "2.6 Comparative Literature & Paradigm Matrix")
    add_styled_table(
        doc,
        ["Approach Paradigm", "Strengths", "Key Weaknesses", "How VeriSight AI Advances It"],
        [
            ["Spatial-Only Facial CNN (FF++ Backbones)", "High accuracy on localized FaceSwap seams", "Fails on full-scene GPT-Image / diffusion portraits & wide 1080p shots", "Pairs Face-ROI `1.45x` crop with Dual-Scale `2570-d` GenAI + 2D Hann-FFT guard"],
            ["Spectral Heuristic Filters (Naive FFT)", "Fast, zero training weight overhead", "Sensitive to JPEG re-saving; quantile shortcuts collapse to constants", "Calibrated Hann-FFT radial OLS decay combined with JPEG Q70-94 trained classifier"],
            ["Unimodal Audio CNN (Spectrogram Only)", "Captures fixed high-band vocoder nulls rapidly", "Overfits training vocoders (`A01-A06`); misses phase-smooth neural clones", "Blends `45%` Log-Mel CNN with `55%` supervised `WAV2VEC2_BASE` (`5.38%` eval EER)"],
            ["Commercial Black-Box API Detectors", "Convenient SaaS endpoints", "High cloud privacy risk, no Real+Fake proof cards, binary judgment", "100% local CPU, returns dual Real/Fake evidence + plain-English explanation + SHA-256"],
        ],
        [1.45, 1.50, 1.75, 1.85],
        font_pt=8.0,
    )

    add_h2(doc, "2.7 Layer-by-Layer Neural Architecture & Tensor Specifications")
    add_para(
        doc,
        "For full reproducibility across CPU execution environments, Table 2.2 documents the exact neural layer topology verified in `backend/app/audio/model.py`, `wav2vec2_model.py`, `inference/temporal_video_detector.py`, and `inference/image_detector.py`. In addition, Equation 2.4 captures the supervised acoustic smoothness calibration implemented inside `Wav2Vec2AudioDetector.analyze_vocoder_telemetry()`:"
    )
    add_formula_box(
        doc,
        "Equation 2.4 — Wav2Vec 2.0 Temporal Transition Smoothness Calibration",
        "cos_t = F.cosine_similarity(h[:, t, :], h[:, t+1, :], dim=-1)\nsynthetic_indicator = clamp( (mean(cos_t) - 0.70) / 0.25, 0.0, 1.0 )\ncalibrated_spoof = 0.90 * P_mlp_head + 0.10 * synthetic_indicator",
        "Blends 90% trained ASVspoof classification probability with 10% latent frame cosine smoothness penalty across 768-dim frames."
    )
    add_styled_table(
        doc,
        ["Neural Network Module", "Exact Verified Layer Topology & Tensor Progression", "Activation / Norm", "Checkpoint Artifact"],
        [
            ["`AudioSpoofCNN` (`~75K` params)", "`[B,1,64,201]` -> `Conv2d(1,16,3)` -> `MaxPool(2)` -> `Conv2d(16,32,3)` -> `MaxPool(2)` -> `Conv2d(32,64,3)` -> `AdaptiveAvgPool2d((4,4))` -> `Linear(1024,64)` -> `Dropout(0.30)` -> `Linear(64,2)`", "`BatchNorm2d`, `ReLU`", "`verisight_audio_cnn_cpu.pth` (`367 KB`)"],
            ["`Wav2Vec2AudioDetector` (`94.3M` frozen + head)", "`16 kHz` waveform -> Frozen `WAV2VEC2_BASE` (`768-d`) -> `Mean+Std` pool `[B,1536]` -> `Linear(1536,256)` -> `Linear(256,64)` -> `Linear(64,2)`", "`LayerNorm(256)`, `ReLU`, `Dropout(0.35)`", "`verisight_wav2vec2_head.pth` (`1.65 MB`)"],
            ["`TemporalLSTM` (`16-Frame` Video)", "`[B,16,1280]` (`EfficientNet` ROI embeds) -> `Linear(1280,256)` -> `BiLSTM(in=256, hid=64, layers=1, bidir=True)` -> mean time pool `[B,128]` -> `Linear(128,1)`", "`ReLU`, `Dropout(0.3 / 0.4)`", "`verisight_temporal_lstm_best.pth` (`1.99 MB`)"],
            ["`FF++ EfficientNet-B0` (`image_detector.py`)", "`[B,3,224,224]` `1.45x` Face-ROI -> Inverted Residual MBConv stages + `Layer-4 Grad-CAM` hook -> `1280-d` -> `Linear(1280,2)`", "SiLU / BatchNorm / Swish", "`verisight_efficientnet_b0_ffpp_source_disjoint.pth` (`16.36 MB`)"],
            ["`Dual-Scale GenAI` (`genai_features.py`)", "`[global 224 embed (1280) || center 256 texture embed (1280) || 10 Hann-FFT/SRM features] = 2570-d` -> `StandardScaler` -> `Linear(C=6.0)`", "L2 Normalization (`dim=1`)", "`verisight_genai_classifier.pth` (`23.4 KB`)"],
        ],
        [1.30, 2.75, 1.15, 1.35],
        font_pt=7.5,
    )

    # =========================================================================
    # CHAPTER 3: FOUR-TIER SYSTEM ARCHITECTURE & DECOUPLED API DESIGN
    # =========================================================================
    add_chapter_heading(doc, "3", "End-to-End 4-Tier System Architecture & API Decoupling")

    add_h2(doc, "3.1 Architectural Overview & Single-Port Local Delivery")
    add_para(
        doc,
        "VeriSight AI v2.3 implements a cleanly modularized four-tier architecture tailored for local CPU workstations (`http://127.0.0.1:8000`). "
        "Because FastAPI serves compiled Vite production assets (`frontend/dist`) directly alongside `/api/v1/*` routes on port `8000`, users avoid multi-server CORS misconfigurations, broken localhost certificates, or cloud latency bottlenecks."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_system_architecture.png",
        "Figure 3.1: VeriSight AI v2.3 Four-Tier Non-Blocking Multimodal Architecture spanning React Web Client, FastAPI Gateway, Specialist Detectors, and Fusion Proof Engine.",
        width_in=6.40,
    )

    add_h2(doc, "3.2 Dual-Evidence & Model-Agnostic UI Lifecycle (v2.3 Upgrade)")
    add_para(
        doc,
        "A core design milestone in v2.3 is **strict architectural decoupling between frontend presentation and backend ML nomenclature**. Rather than hardcoding neural network architecture labels (`EfficientNet-B0`, `Wav2Vec 2.0`, `BiLSTM`, `PyTorch`) inside static React UI buttons, frontend views refer cleanly to physical signal domains (`Spatial & Frequency Scan`, `Waveform & Harmonic Check`), while Section 3B (`#how-it-works`) dynamically renders project workflows and technical model specifications returned live by `GET /api/v1/system/overview`."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_doc_dual_evidence_flow.png",
        "Figure 3.2: End-to-End Request, Dual-Evidence Partitioning (`real_evidence[]` vs `fake_evidence[]`), Plain-English Translation, and Decoupled Overview Lifecycle.",
        width_in=6.45,
    )

    add_h2(doc, "3.3 Non-Blocking Threadpool Concurrency, Lazy Loading & Security")
    add_bullet(
        doc,
        "Worker Threadpool Execution (`run_in_threadpool`):",
        "All CPU-intensive PyTorch forward passes (`predict_image`, `predict_audio`, `predict_video`, `predict_temporal_video`, `predict_fusion`, and `run_eval_batch`) execute inside Starlette's worker threadpool (`await run_in_threadpool(...)`), preserving responsive ASGI event-loop concurrency for `/health`, static files, and inspect requests."
    )
    add_bullet(
        doc,
        "Thread-Safe Lazy Checkpoints (`threading.Lock()`):",
        "Large PyTorch models (`verisight_efficientnet_b0_ffpp_source_disjoint.pth`, `verisight_temporal_lstm_best.pth`, `verisight_genai_classifier.pth`, `verisight_wav2vec2_head.pth`, and `WAV2VEC2_BASE`) load on first inference request behind double-checked locks rather than blocking module imports."
    )
    add_bullet(
        doc,
        "Input Sanitization & Evidentiary Bitstream Security:",
        "Incoming uploads enforce strict suffix allowlists (`.jpg/.jpeg/.png/.webp`, `.mp4/.mov/.avi`, `.wav/.mp3/.flac/.m4a/.ogg`), a `200 MB` file cap (`HTTP 413`), path traversal neutralization via `Path(filename).name`, automatic temp-file cleanup in `finally:` blocks, and immediate `SHA-256` hashing."
    )

    add_h2(doc, "3.4 Complete REST API Specification (v2.3)")
    add_styled_table(
        doc,
        ["Method", "Endpoint Route", "Purpose & Worker Behavior", "Key Payload Fields Returned"],
        [
            ["GET", "`/health`, `/api/v1/status`", "Service health & active modalities", "`status`, `service`, `model_status`, `active_modalities`"],
            ["GET", "`/api/v1/models`", "Model checkpoint registry reader", "`modality`, `status`, `architecture`, `weights_path`, `metrics`"],
            ["GET", "`/api/v1/audio/metrics`", "Audio CNN dev evaluation metrics", "`roc_auc`, `eer_approx`, confusion matrix, `training_history`"],
            ["POST", "`/api/v1/inspect`", "Pre-flight hash & container metadata", "`sha256`, `bytes`, `metadata`, `upload_id` (zero ML execution)"],
            ["POST", "`/api/v1/predict/image`", "Image spatial + GenAI + FFT + Grad-CAM", "`verdict`, `classification_category`, `real_evidence`, `fake_evidence`, `layman_explanation`, `gradcam_overlay`"],
            ["POST", "`/api/v1/predict/audio`", "45/55 Log-Mel CNN + Wav2Vec2 hybrid", "`real_evidence`, `fake_evidence`, `technical_explanation`, `layman_explanation`, `spectrogram_preview`"],
            ["POST", "`/api/v1/predict/video`", "8-frame sequential `grab()` scan", "`frame_results[]`, `real_evidence`, `fake_evidence`, `layman_explanation`"],
            ["POST", "`/api/v1/predict/video/temporal`", "16-frame Face-ROI BiLSTM + GenAI", "`temporal_deepfake_probability`, `genai_probability`, dual evidence + layman"],
            ["POST", "`/api/v1/predict/fusion`", "35/35/30 AV Fusion w/ `ffprobe` guard", "`effective_weights`, `modality_scores`, `real_evidence`, `fake_evidence`, `layman_explanation`"],
            ["GET", "`/api/v1/system/overview`", "Dynamic workflow & benchmark metadata", "`plain_language_how_it_works`, `pipeline_stages[]`, `eval_bank_summary`, `deepfake_eval_2024`"],
            ["GET", "`/api/v1/eval/bank`", "Lists 80-clip held-out bank + scores", "`bank` (`image/audio/video/fusion` x 20), `results`"],
            ["GET", "`/api/v1/eval/sample/{mod}/{file}`", "Serves curated 10R/10F media safely", "`FileResponse` sanitized via `Path(filename).name`"],
            ["POST", "`/api/v1/eval/run-batch`", "Live 20-clip evaluation runner", "`accuracy`, `roc_auc`, `confusion`, `elapsed_sec`, `samples[]`"],
        ],
        [0.55, 1.85, 1.75, 2.40],
        font_pt=7.7,
    )

    add_figure(
        doc,
        SHOT_DIR / "12_fastapi_swagger_docs.png",
        "Figure 3.3: FastAPI Interactive OpenAPI / Swagger UI Documentation served at http://127.0.0.1:8000/docs (v2.2 baseline endpoints; v2.3 adds /system/overview and /eval/*).",
        width_in=6.15,
    )

    add_h2(doc, "3.5 Verified Codebase Modules & Trained Checkpoint Artifacts")
    add_styled_table(
        doc,
        ["Layer / Subsystem", "Exact Workspace Files", "Size / Verification Role"],
        [
            ["FastAPI Gateway & Contracts", "`backend/app/main.py` (513 lines), `schemas.py`", "Static SPA serving + 13 REST endpoints + Pydantic validation"],
            ["Visual & Audio Inference", "`backend/app/inference/{image,audio}_detector.py`", "Lazy singletons, 2570-d GenAI, 45/55 acoustic ensemble + `explainability.py`"],
            ["Video & Fusion Inference", "`backend/app/inference/{video,temporal_video,late_fusion}.py`", "Sequential `grab()`, 1.45x Face-ROI BiLSTM, `ffprobe` silent renorm"],
            ["Explainability & Eval Suite", "`backend/app/forensics/{explainability,build_eval_bank,run_eval_bank,eval_deepfake2024}.py`", "Dual evidence builder, 80-clip curation/evaluation & gated HF runner"],
            ["React 19 Scrollable Frontend", "`frontend/src/{App.tsx,style.css,types/index.ts}`, `components/{DualEvidenceSection,*ForensicView}.tsx`", "3-section UI built cleanly via Vite (`tsc -b && vite build` zero errors)"],
            ["FF++ Spatial Visual Weights", "`models/image/verisight_efficientnet_b0_ffpp_source_disjoint.pth`", "`16,355,057` bytes (~16.35 MB) · Face-ROI spatial manipulation checkpoint"],
            ["GenAI Diffusion Head Weights", "`models/image/verisight_genai_classifier.pth`", "`23,421` bytes (~23.4 KB) · Linear `C=6.0` over `2570-d` features + scaler"],
            ["Audio CNN & W2V2 Heads", "`models/audio/verisight_audio_cnn_cpu.pth`, `verisight_wav2vec2_head.pth`", "`367,176` bytes + `1,646,061` bytes (`1536 -> 256 -> 64 -> 2`)"],
            ["Temporal Video & Landmarks", "`models/video/verisight_temporal_lstm_best.pth`, `models/face_landmarker/face_landmarker.task`", "`1,990,912` bytes (~1.99 MB) + `3,758,596` bytes (468-pt MediaPipe)"],
        ],
        [1.45, 2.75, 2.35],
        font_pt=7.7,
    )

    # =========================================================================
    # CHAPTER 4: MULTIMODAL DETECTION ENGINES — ALGORITHMIC DEEP DIVE
    # =========================================================================
    add_chapter_heading(doc, "4", "Multimodal Detection Engines: Algorithmic Design & Calibration")

    add_h2(doc, "4.1 Visual Dual-Domain Detector (`image_detector.py` & `genai_features.py`)")
    add_para(
        doc,
        "Visual inference evaluates two independent failure modes simultaneously so photorealistic diffusion images and traditional deepfake face swaps are both caught cleanly. First, OpenCV Haar Cascades (`detect_face_crop_if_small`, `minNeighbors=6`) inspect the image: if a detected face occupies less than 35% of the frame area, a `1.45x` padded bounding box isolates the facial ROI for `verisight_efficientnet_b0_ffpp_source_disjoint.pth`, preventing wide backgrounds from diluting facial manipulation scores. Simultaneously, full-frame semantics and a centered `256x256` crop feed the Dual-Scale GenAI classifier (`2570-d`), trained with in-memory `JPEG Q=70..94` recompression augmentation so PNG-vs-JPEG container differences cannot become spurious shortcuts."
    )
    add_styled_table(
        doc,
        ["Visual Signal / Parameter", "Algorithmic Extraction Formula / Setting", "Typical Authentic Range", "Synthetic / Manipulated Trigger"],
        [
            ["Dual-Scale GenAI Head", "L2 EfficientNet (`224` + `256` texture crop) + 10 physics features -> `linear_C6.0`", "`0.01 – 0.34`", "`>= 0.50` (or `>= 0.34` with FFT guard)"],
            ["FF++ Spatial Facial CNN", "Source-disjoint EfficientNet-B0 on `1.45x` Face-ROI (`224x224`)", "`0.02 – 0.44`", "`>= 0.56` (`FACIAL_DEEPFAKE` cue)"],
            ["2D Hann-FFT Spectral Ratio", "Mean dB energy `[76..128]` / `[3..37]` on windowed `256px` Y-patch", "`0.50 – 0.70`", "`>= 0.72` (`>= 0.76` activates guard)"],
            ["Azimuthal `1/f` Decay Slope", "OLS slope of log-radial azimuthal spectrum over radii `[8..119]`", "`-120` to `-65 dB/dec`", "`>= -55 dB/dec` (abnormally flat)"],
            ["Diagonal `checkerboard_score`", "Annular excess power on diagonal harmonic peaks vs radial median", "`0.00 – 0.14`", "`>= 0.18` (grid upsampling spikes)"],
            ["3x3 SRM Noise Kurtosis", "Excess kurtosis of `R = I - mean_8(I)` high-pass camera residual", "`10.0 – 50.0` (optical shot)", "Excessive smoothing or clipped tail anomalies"],
        ],
        [1.45, 2.15, 1.35, 1.60],
        font_pt=7.9,
    )

    add_h2(doc, "4.2 Hybrid Acoustic Anti-Spoofing (`AudioSpoofCNN` + `Wav2Vec 2.0`)")
    add_para(
        doc,
        "Uploaded speech files are standardized to `16,000 Hz` mono PCM. During development, altering cropping to skip leading pauses unexpectedly reduced authentic accuracy for `AudioSpoofCNN` because pause noise-floors carry discriminative mic signatures trained in `[0:32000]` windows; therefore exact `2.0s` (`32,000`-sample) `[64 x 201]` framing was strictly preserved for the `45%` Log-Mel CNN stream. Across a 5-epoch CPU training curve (`1,000` train / `400` dev clips from ASVspoof 2019 LA), `AudioSpoofCNN` achieved `0.9660` dev ROC-AUC (`threshold = 0.963`). For the `55%` `WAV2VEC2_BASE` stream, we trained `1536 -> 256 -> 64 -> 2` MLP weights (`best_epoch = 31` out of `45`, `AdamW`, label smoothing `0.05`) stored in `verisight_wav2vec2_head.pth`, blending `90%` classifier logit with `10%` frame cosine smoothness telemetry across an active `4s` cap."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_doc_audio_training_curves.png",
        "Figure 4.1: AudioSpoofCNN Training & ASVspoof 2019 LA Dev Loss Convergence (Left) and Dev ROC-AUC Progression Reaching 96.60% (Right).",
        width_in=6.20,
    )
    add_styled_table(
        doc,
        ["Epoch", "Train Loss", "ASVspoof LA Dev Loss", "Dev ROC-AUC", "CPU Epoch Runtime (s)"],
        [[r["epoch"], r["train_loss"], r["dev_loss"], f"{float(r['dev_auc'])*100:.2f}%", r["elapsed_sec"]] for r in audio_hist_rows],
        [0.90, 1.35, 1.60, 1.35, 1.35],
        font_pt=8.4,
    )

    add_h2(doc, "4.3 Video Temporal BiLSTM & Offline MediaPipe Biomarkers")
    add_para(
        doc,
        "VeriSight processes video streams along two execution modes. In `Frame Spatial Sampling` (`video_detector.py`), sequential `capture.grab()` skips non-key frames without redundant decode overhead, evaluating 8 uniform samples with `include_gradcam=False` (cutting scan time from `~10.6s` to `2.4–3.8s`). In `Temporal Motion Sequence` (`temporal_video_detector.py`), Haar detection locates the speaker on the center frame and applies consistent `1.45x` Face-ROI cropping across 16 consecutive frames passed through a `2-layer` Bidirectional LSTM (`TemporalLSTM`), paired with 3 full-scene GenAI frame probes so prompt-generated videos (e.g., Midjourney MP4) trigger detection even without face-swap artifacts. Offline forensic scripts (`face_landmarks.py`, `behavior_analysis.py`) extract 468-point EAR and MAR traces (Figures 4.2a–b)."
    )
    add_two_figures(
        doc,
        FORENSICS_DIR / "ear_timeline.png",
        "Figure 4.2a: Offline MediaPipe 468-pt Eye Aspect Ratio (EAR) Blink Hysteresis Curve (0.12 close / 0.18 reopen).",
        FORENSICS_DIR / "mar_timeline.png",
        "Figure 4.2b: Offline MediaPipe Mouth Aspect Ratio (MAR) Articulation Kinematics Timeline (0.60 active speech threshold).",
        each_w=3.10,
    )

    add_h2(doc, "4.4 Calibrated Multimodal Late Fusion Engine (`late_fusion.py`)")
    add_para(
        doc,
        "`MultimodalLateFusionDetector` aggregates up to three unimodal evidence streams with dynamic weight normalization (`w_hat_i = w_i / sum_j w_j`) whenever `ffprobe` reports an absent audio track. This prevents silent videos or camera-only surveillance footage from throwing null errors or artificially deflating risk scores."
    )
    add_styled_table(
        doc,
        ["Stream Configuration", "Visual Weight", "Temporal BiLSTM Weight", "Acoustic Hybrid Weight", "Uncertainty Buffer & Output"],
        [
            ["Full Audio-Visual Video (`ffprobe` audio OK)", "`35%` (`0.35`)", "`35%` (`0.35`)", "`30%` (`0.30`)", "`[0.44, 0.56]` -> `INCONCLUSIVE`; else `FACIAL_DEEPFAKE` / `AI_GENERATED` / `AUTHENTIC_REAL`"],
            ["Silent Video (`ffprobe` returns None)", "`50%` (`0.50`)", "`50%` (`0.50`)", "`0%` (excluded cleanly)", "Seamless missing-modality normalization without crash or bias"],
            ["Audio-Only Voice Inspection (`/predict/audio`)", "N/A", "N/A", "`45%` Log-Mel CNN + `55%` Wav2Vec2", "`>= 0.56` -> `AI_GENERATED`; `<= 0.44` -> `AUTHENTIC_REAL`"],
        ],
        [1.75, 0.90, 1.15, 1.15, 1.60],
        font_pt=8.0,
    )

    # =========================================================================
    # CHAPTER 5: DUAL-EVIDENCE EXPLAINABILITY & SCROLLABLE FRONTEND UX
    # =========================================================================
    add_chapter_heading(doc, "5", "Dual-Evidence Explainability Engine & Scrollable Frontend Engineering")

    add_h2(doc, "5.1 Real vs. Fake Evidence Partitioning (`explainability.py`)")
    add_para(
        doc,
        "A signature contribution of VeriSight AI v2.3 is replacing one-sided alert lists with a **balanced dual-evidence transparency architecture** implemented in `backend/app/forensics/explainability.py`. Rather than echoing only reasons supporting the winning verdict, every inference helper (`build_image_dual_evidence`, `build_audio_dual_evidence`, `build_video_dual_evidence`, `build_fusion_dual_evidence`) evaluates physical and neural measurements against calibrated bounds and partitions them explicitly into `real_evidence[]` and `fake_evidence[]`, followed by `technical_explanation` and a readable `layman_explanation`:"
    )
    add_styled_table(
        doc,
        ["Modality Engine", "Items Routed to `real_evidence[]` (Authentic Signals)", "Items Routed to `fake_evidence[]` (Manipulation / AI Signals)", "Plain-English Layman Mapping"],
        [
            ["Image", "Low facial warp (`< 0.50`), steep optical `1/f` FFT decay (`slope < -55`, `ratio < 0.72`), CMOS residual kurtosis", "Elevated Dual-Scale GenAI texture (`>= 0.50` or FFT guard), high-band spectral excess (`>= 0.72`), facial seam anomalies", "Connects lens fade & hardware grain directly against AI pixel smoothing & warp clues"],
            ["Audio", "Low CNN & Wav2Vec2 spoof probabilities, continuous speech overtones, organic frame jitter", "Spectral voids (`CNN >= 0.50`), neural vocoder smoothness anomalies (`Wav2Vec2 >= 0.50`), `> 4 kHz` cutoff deficiency", "Explains natural throat/formant vibration vs choppy or overly uniform synthetic vocoders"],
            ["Video", "High frame-to-frame facial coherence, consistent Eye-ROI texture stability, clean FFT ratios", "Flagged tampered key frames, 16-frame BiLSTM temporal flicker (`>= 0.50`), GenAI video texture anomalies", "Translates frame-by-frame flickering or generative softness into plain camera consistency terms"],
            ["AV Fusion", "Cross-stream agreement between authentic face, coherent motion & human speech harmonics", "Any individual stream breach (`Visual`, `Temporal`, or `Audio`) — catching dubbed voice clones on real camera video", "Highlights multi-stream corroboration or warns when sight & sound disagree"],
        ],
        [0.85, 1.85, 1.95, 1.90],
        font_pt=7.8,
    )

    add_h2(doc, "5.2 Scrollable 3-Section Frontend Architecture & Model Decoupling")
    add_para(
        doc,
        "Built with React 19, TypeScript 5.9, Three.js / React Three Fiber, and Vite 8.3, the client (`frontend/src/App.tsx`, `style.css`) was redesigned into a cohesive, sticky-navigation three-section scrollable experience (`Overview` · `Analyze & Dual Proof` · `10v10 Evaluation` · `How It Works`) tailored for 15.6-inch Full HD laptop screens (`max-width: 1360px` container, responsive `minmax(0, ...)` grid tracks avoiding overflow)."
    )
    add_bullet(
        doc,
        "Model-Agnostic UI Audit Compliance:",
        "Static frontend cards in `App.tsx`, `ImageForensicView.tsx`, `AudioForensicView.tsx`, `VideoForensicView.tsx`, `MultimodalFusionView.tsx`, `VerdictBanner.tsx`, and `HolographicGlobe.tsx` contain **zero** hardcoded model or framework strings (`EfficientNet`, `Wav2Vec`, `BiLSTM`, `FastAPI`, `PyTorch`). Instead, Section 3B (`#how-it-works`) dynamically renders all 4 plain-English + technical stage cards directly from `GET /api/v1/system/overview`."
    )
    add_bullet(
        doc,
        "Acoustic UI Weight Calibration Bug Fix:",
        "During frontend verification, `AudioForensicView.tsx` was updated to read live `result.ensemble_weights` (`45% / 55%`) rather than displaying a previously hardcoded `EQUAL 50/50 BLEND` badge."
    )

    add_h2(doc, "5.3 Verified Live UI & Interactive Forensic Component Captures")
    add_figure(
        doc,
        SHOT_DIR / "v23_dual_evidence_proof.png",
        "Figure 5.1: Live Verified v2.3 UI (Section 2, 1440x900) Showing Side-by-Side Technical Evidence for Authentic vs Fake Signals FIRST, Technical Decision Basis, Plain-English Conclusion SECOND, and Grad-CAM Heatmap.",
        width_in=6.30,
    )
    add_figure(
        doc,
        SHOT_DIR / "v23_backend_overview_ledger.png",
        "Figure 5.2: Live Verified v2.3 UI (Section 3B) Displaying Dynamic Backend-Served Pipeline Stages (Plain-English + Backend Architecture Details) and Current Session Verification Ledger with SHA-256 Seals.",
        width_in=6.30,
    )
    add_figure(
        doc,
        SHOT_DIR / "01_dashboard_globe.png",
        "Figure 5.3: Interactive Three.js Holographic Global Sensor Network Showcase (`01_dashboard_globe.png`, baseline visual capture).",
        width_in=6.05,
    )
    add_figure(
        doc,
        SHOT_DIR / "06_analyze_audio_real_3d_spectrogram.png",
        "Figure 5.4: Interactive 3D Three.js Log-Mel Acoustic Topography Surface (`06_analyze_audio_real_3d_spectrogram.png`).",
        width_in=6.05,
    )
    add_figure(
        doc,
        SHOT_DIR / "09_analyze_multimodal_fusion.png",
        "Figure 5.5a: Multimodal Late Fusion Stream Breakdown (Visual 35% / Temporal 35% / Audio 30%).",
        width_in=5.95,
    )
    add_figure(
        doc,
        SHOT_DIR / "10_forensic_reports_audit.png",
        "Figure 5.5b: Cryptographic SHA-256 Chain-of-Custody Log & 1-Click JSON Audit Certificate Export.",
        width_in=5.95,
    )
    add_figure(
        doc,
        SHOT_DIR / "03_analyze_image_ai_insta.png",
        "Figure 5.6a: Unseen Realistic Portrait (`AI_InstaInfluencer.png`) Flagged via +FFT Spectral Guard (`ratio 0.784 > 0.72`).",
        width_in=5.95,
    )
    add_figure(
        doc,
        SHOT_DIR / "07_analyze_video_midjourney_ai.png",
        "Figure 5.6b: Generative AI Video Detection (`08_Midjourney_AI_Video.mp4` -> `98.3% AI_GENERATED`, 16 frames).",
        width_in=5.95,
    )

    add_h2(doc, "5.4 React 19 UI Component Inventory & State Responsibilities")
    add_para(
        doc,
        "Table 5.2 catalogs the modular React TypeScript components orchestrating visual evidence, 3D WebGL geometry, cryptographic audit serialization, and backend-driven architectural documentation:"
    )
    add_styled_table(
        doc,
        ["Frontend Component (`frontend/src/`) ", "Primary Forensic Visualization & State Role", "APIs / Telemetry Rendered"],
        [
            ["`App.tsx` (Scrollable 3-Section Controller)", "Sticky top nav (`#overview`, `#analyze`, `#evaluation`, `#how-it-works`), upload/demo/eval-bank state, session history", "`/health`, `/api/v1/system/overview`, `/api/v1/eval/bank`, `/api/v1/inspect`, `/api/v1/predict/*`"],
            ["`components/DualEvidenceSection.tsx`", "Side-by-side Emerald vs Magenta proof cards FIRST -> Technical Formula strip -> Plain-English Conclusion SECOND", "`real_evidence[]`, `fake_evidence[]`, `technical_explanation`, `layman_explanation`"],
            ["`components/VerdictBanner.tsx`", "Color-coded category badge (`AUTHENTIC_REAL`, `FACIAL_DEEPFAKE`, `AI_GENERATED`, `INCONCLUSIVE`) + Real/Fake bars", "`verdict`, `confidence`, `realProbability`, `spoofProbability`"],
            ["`components/ImageForensicView.tsx`", "Side-by-Side & Alpha-Overlay Layer-4 Grad-CAM slider + 6-tile FFT/SRM telemetry strip", "`gradcam_overlay`, `spectral_ratio`, `radial_decay_slope`, `srm_residual_std`"],
            ["`components/AudioForensicView.tsx`", "HTML5 waveform player + 2D Mel heatmap / 3D Three.js surface toggle + calibrated `45/55` stream weights", "`spectrogram_preview`, `ensemble_weights`, `wav2vec2.vocoder_telemetry`"],
            ["`components/VideoForensicView.tsx`", "MP4 playback + Motion Continuity vs Key-Frame mode chip + color-coded per-frame risk grid", "`frame_results[]`, `frames_analyzed`"],
            ["`components/MultimodalFusionView.tsx`", "Visual / Temporal / Acoustic weighted breakdown cards with missing-audio `NO AUDIO TRACK` badge", "`effective_weights`, `modality_scores`"],
            ["`components/EvidencePanel.tsx`", "`SHA-256` copy box, byte payload inspector, ingest timestamp, and 1-click JSON audit dossier download", "`sha256`, `bytes`, full `result` certificate export"],
            ["`components/3d/{HolographicGlobe,SpectrogramVisualizer3D}.tsx`", "Interactive Three.js WebGL orbital sensor sphere and 64-band height-mapped Mel spectrogram mesh", "Interactive pointer orbit controls + fallback 2D radar"],
        ],
        [2.15, 2.35, 2.05],
        font_pt=7.5,
    )

    # =========================================================================
    # CHAPTER 6: DATASET CURATION, HELD-OUT SUITE & DEEPFAKE-EVAL-2024 AUDIT
    # =========================================================================
    add_chapter_heading(doc, "6", "Dataset Curation, Anti-Leakage Protocol & Deepfake-Eval-2024 Audit")

    add_h2(doc, "6.1 Source-Disjoint Training & Cross-Generator Datasets")
    add_para(
        doc,
        "Evaluating deepfake classifiers on random frame splits overestimates real-world reliability because identical actors, backgrounds, microphones, or codec settings leak across train and test folds. VeriSight enforces strict entity-disjoint dataset splits across every training pipeline (Table 6.1):"
    )
    add_styled_table(
        doc,
        ["Modality", "Dataset / Cohort Sources", "Split Counts", "Leakage Prevention Protocol"],
        [
            ["Visual Spatial & BiLSTM", "FaceForensics++ C23 (`200` videos: Original + Manipulated)", "140 Train / 28 Val / 32 Held-Out Test", "Union-Find actor/video clustering ensures disjoint subjects"],
            ["Visual GenAI Train/Val", "FFHQ, Flickr30k, Infinix Camera EXIF, DFD Real vs Midjourney v6, MJ Video, SDXL 1.0, SD 2.1, FLUX.1-dev, OpenAI GPT-Image", "872 augmented Train / 112 modern Val", "Grouped by video/source ID + `JPEG Q70-94` anti-PNG-shortcut aug"],
            ["Visual GenAI Held-Out", "Strict Unseen Slices (`11` cohorts) + Spotlight `AI_InstaInfluencer.png`", "`N=138` test + native/Q85 checks", "Zero image or seed overlap with Train/Val sets"],
            ["Audio `AudioSpoofCNN`", "ASVspoof 2019 Logical Access (`A01–A06` train/dev)", "`1,000` Train / `400` Dev (`50/50` bal.)", "Official ASVspoof speaker-disjoint train/dev protocols"],
            ["Audio `Wav2Vec2` Head", "ASVspoof 2019 LA Eval (`A07–A19` strictly unseen)", "`600` Train / `240` Dev / `390` Unseen Eval", "Unseen speakers AND 13 unseen neural vocoder algorithms"],
            ["Audio Cross-Dataset", "WaveFake (`ajaykarthick/wavefake-audio`: WF1–WF7)", "`12` neural vocoder utterances", "Pure out-of-distribution generalization stress probe"],
            ["Video In-The-Wild", "Google/Jigsaw DFD + Midjourney AI Videos + Demo `05/06`", "16 DFD (`8R/8F`) + 15 MJ (`7` unseen)", "Unseen Midjourney clips withheld completely from frame training"],
        ],
        [1.15, 2.05, 1.55, 1.80],
        font_pt=7.8,
    )

    add_h2(doc, "6.2 Curated 80-Clip Held-Out Benchmark (`10 Real + 10 Fake` per Modality)")
    add_para(
        doc,
        "To deliver reproducible live evaluation across all four modalities directly inside the web workbench and automated batch API (`POST /api/v1/eval/run-batch`), `build_eval_bank.py` curated `80` held-out test artifacts inside `data/eval_bank/` (`10 REAL` + `10 FAKE` per modality). Critically, during probe inspection (`probe_audio`), local Google DFD and Midjourney video files were confirmed silent; therefore, to build realistic **Multimodal Audio-Visual Fusion** stress tests, `build_eval_bank.py` paired native AV streams (`05`/`06`) with deterministic `ffmpeg` AAC muxing of held-out `LA_eval` bonafide speech onto real camera video (`real_02..10`) and realistic asymmetric attacks (cloning voice onto authentic camera clips `fake_08..10`) alongside deepfake/GenAI AV attacks (`fake_02..07`)."
    )
    mod_summaries = []
    for mod_k, label in [("image", "Image (10R / 10F)"), ("audio", "Audio (10R / 10F)"), ("video", "Video Only (10R / 10F)"), ("fusion", "AV Fusion (10R / 10F)")]:
        items = eval_manifest_json[mod_k]
        real_srcs = sorted({x["source"] for x in items if x["ground_truth"] == "REAL"})
        fake_srcs = sorted({x["source"] for x in items if x["ground_truth"] == "FAKE"})
        total_mb = sum(x["size_bytes"] for x in items) / (1024 * 1024)
        mod_summaries.append([label, ", ".join(real_srcs[:4]), ", ".join(fake_srcs[:4]), f"{total_mb:.2f} MB"])
    add_styled_table(
        doc,
        ["Bank Split", "Held-Out REAL Sources (n=10)", "Held-Out FAKE / AI Sources (n=10)", "Disk Footprint"],
        mod_summaries,
        [1.20, 2.15, 2.35, 0.85],
        font_pt=7.9,
    )

    add_h2(doc, "6.3 Transparent External Benchmark Audit: `nuriachandra/Deepfake-Eval-2024`")
    add_para(
        doc,
        "Users and researchers frequently request evaluation against **Deepfake-Eval-2024** (`nuriachandra/Deepfake-Eval-2024`), a 2024 multimodal benchmark licensed under `CC-BY-SA-4.0`. During this project, live Hugging Face authentication with a user-supplied Bearer token established two strict empirical facts (recorded in `dataset_manager/dataset_registry.json` and surfaced dynamically by `/api/v1/system/overview`):"
    )
    add_styled_table(
        doc,
        ["Audit Criterion", "Observed Behavior / Engineering Control", "Compliance & Deployment Status"],
        [
            ["Hugging Face Tree / README Probe", "`HTTP 200 OK` · Dataset repository confirmed `gated: manual`", "Authenticated identity confirmed valid on HF"],
            ["Gated Data / Metadata CSV Request", "`HTTP 403 Forbidden`: *'Your request to access dataset nuriachandra/Deepfake-Eval-2024 is awaiting a review from the repo authors.'*", "`awaiting_author_approval` — zero gate circumvention"],
            ["License & Non-Training Enforcement", "`CC-BY-SA-4.0` strict evaluation-only isolation (zero weight training allowed)", "Tracked inside `dataset_registry.json` (`deepfakeeval2024`)"],
            ["Staged Runner Script", "`backend/app/forensics/eval_deepfake2024.py` reads `HF_TOKEN` solely from OS environment", "Zero hardcoded credentials in code/JSON; ready once approved"],
        ],
        [1.65, 3.05, 1.85],
        font_pt=8.0,
    )

    add_h2(doc, "6.4 AV Fusion Asymmetric Cohort Design & Full Dataset Registry Matrix")
    add_para(
        doc,
        "During construction of the `20`-clip AV Fusion bank inside `build_eval_bank.py`, probing streams with `probe_audio()` confirmed that raw Google DFD (`deepfake-video`) and Midjourney `.mp4` files carry no embedded audio stream. Consequently, evaluating true multimodal fusion required pairing camera and synthetic visual streams with unseen `ASVspoof 2019 LA Eval` speech via deterministic `ffmpeg` AAC muxing (Table 6.4). This specifically tests asymmetric dubbing attacks—where an attacker clones a target's voice onto untouched authentic camera video (`fake_08..10`). Table 6.5 records every tracked dataset inside `dataset_manager/dataset_registry.json`."
    )
    add_styled_table(
        doc,
        ["AV Fusion Cohort (`n=20`)", "Sample IDs", "Visual Video Source", "Acoustic Audio Source (`AAC` Muxed)", "Targeted Threat Scenario"],
        [
            ["Native Real AV Interview", "`fus_real_01`", "`05_Video_Deepfake_Investigation.mp4`", "Native recorded human track", "Clean unmodified AV benchmark"],
            ["Camera Video + Unseen Bonafide", "`fus_real_02..10`", "9 held-out `Google DFD Real` clips", "9 distinct `ASVspoof LA Eval Bonafide` voices", "Tests false alarms under compressed camera video"],
            ["Native Manipulated AV Clip", "`fus_fake_01`", "`06_Multimodal_Video_Sample.mp4`", "Native spoofed audio stream", "Joint visual+audio manipulation benchmark"],
            ["Deepfake Face + Spoof Speech", "`fus_fake_02..04`", "3 `Google DFD Deepfake` face-swaps", "3 unseen `LA_eval` TTS spoofs (`A08..A18`)", "Dual face-swap + synthetic voice clone attack"],
            ["GenAI Video + Spoof Speech", "`fus_fake_05..07`", "3 unseen `Midjourney AI Videos`", "3 unseen `LA_eval` neural vocoders", "Full AI-generated visual & audio broadcast"],
            ["Asymmetric Voice Clone Dub", "`fus_fake_08..10`", "3 genuine `Google DFD Real` cameras", "3 unseen `LA_eval` voice clones", "Audio-only deepfake overlaid on real human footage"],
        ],
        [1.35, 0.85, 1.45, 1.45, 1.45],
        font_pt=7.5,
    )
    registry_list = json.loads((PROJECT_ROOT / "dataset_manager" / "dataset_registry.json").read_text(encoding="utf-8"))
    add_styled_table(
        doc,
        ["Registry ID", "Dataset Name", "Modality / Role", "License & Access Status", "Governance Notes"],
        [
            [r["id"], r["name"], f"{r['modality']} ({r['role']})", f"{r['license_review']} / {r['access_status']}", r["notes"]]
            for r in registry_list
        ],
        [1.00, 1.45, 1.25, 1.35, 1.50],
        font_pt=7.4,
    )

    # =========================================================================
    # CHAPTER 7: QUANTITATIVE BENCHMARKS, COMPLETE 80-SAMPLE TABLES & ABLATIONS
    # =========================================================================
    add_chapter_heading(doc, "7", "Empirical Quantitative Benchmarks, 80-Clip Tables & Ablation Studies")

    add_h2(doc, "7.1 10 Real vs. 10 Fake Held-Out Evaluation Overview (`n = 80`)")
    add_para(
        doc,
        "Running `python -m backend.app.forensics.run_eval_bank` across all 80 held-out clips produced the ground-truth verified metrics summarized in Table 7.1 and visualized in Figures 7.1–7.3. Crucially, observe the **Multimodal Fusion Rescue Effect**: compressed H.264 camera interviews caused single-stream `Video Only` to trigger `6` false positives (`60.0%` accuracy, `0.71` ROC-AUC), whereas combining Visual, Temporal Motion, and Audio streams in **AV Fusion** cut false positives down to `2` (`FP=2`) and raised overall performance to **80.0% accuracy and 0.93 ROC-AUC**."
    )
    m_res = eval_bank_json["modalities"]
    add_styled_table(
        doc,
        ["Modality Track", "Held-Out Count", "Accuracy", "ROC-AUC", "TP / TN / FP / FN", "Batch Time (CPU)"],
        [
            ["Image (`image`)", "10R / 10F (`20`)", f"{m_res['image']['accuracy']*100:.1f}%", f"{m_res['image']['roc_auc']:.2f}", f"{m_res['image']['confusion']['tp']} / {m_res['image']['confusion']['tn']} / {m_res['image']['confusion']['fp']} / {m_res['image']['confusion']['fn']}", f"{m_res['image']['elapsed_sec']:.2f}s"],
            ["Audio (`audio`)", "10R / 10F (`20`)", f"{m_res['audio']['accuracy']*100:.1f}%", f"{m_res['audio']['roc_auc']:.2f}", f"{m_res['audio']['confusion']['tp']} / {m_res['audio']['confusion']['tn']} / {m_res['audio']['confusion']['fp']} / {m_res['audio']['confusion']['fn']}", f"{m_res['audio']['elapsed_sec']:.2f}s"],
            ["Video Only (`video`)", "10R / 10F (`20`)", f"{m_res['video']['accuracy']*100:.1f}%", f"{m_res['video']['roc_auc']:.2f}", f"{m_res['video']['confusion']['tp']} / {m_res['video']['confusion']['tn']} / {m_res['video']['confusion']['fp']} / {m_res['video']['confusion']['fn']}", f"{m_res['video']['elapsed_sec']:.2f}s"],
            ["AV Fusion (`fusion`)", "10R / 10F (`20`)", f"{m_res['fusion']['accuracy']*100:.1f}%", f"{m_res['fusion']['roc_auc']:.2f}", f"{m_res['fusion']['confusion']['tp']} / {m_res['fusion']['confusion']['tn']} / {m_res['fusion']['confusion']['fp']} / {m_res['fusion']['confusion']['fn']}", f"{m_res['fusion']['elapsed_sec']:.2f}s"],
        ],
        [1.25, 1.05, 0.85, 0.80, 1.50, 1.10],
        font_pt=8.3,
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v23_eval_bank_10v10.png",
        "Figure 7.1: Held-Out 10 Real vs. 10 Fake Accuracy & ROC-AUC Across All Four Modalities (n = 80, models/eval_bank_results.json).",
        width_in=6.15,
    )
    add_figure(
        doc,
        FIG_DIR / "fig_doc_confusion_matrices_80.png",
        "Figure 7.2: 2x2 Confusion Matrices (TN / FP / FN / TP) Across Image, Audio, Video Only, and AV Fusion.",
        width_in=6.45,
    )
    add_figure(
        doc,
        FIG_DIR / "fig_doc_score_separation_80.png",
        "Figure 7.3: Predicted Risk Score Separation Across All 80 Evaluation Items with [0.44, 0.56] Inconclusive Buffer Shaded.",
        width_in=6.45,
    )

    def render_per_sample_table(mod_key: str, tbl_label: str):
        samples = eval_bank_json["modalities"][mod_key]["samples"]
        rows = []
        for s in samples:
            status = "PASS" if s["correct"] else "MISS"
            rows.append([
                s["id"],
                s["source"][:28],
                s["ground_truth"],
                f"{s['predicted_category']} ({s['predicted_verdict']})",
                f"{s['fake_score']*100:.1f}%",
                status,
            ])
        add_h3(doc, tbl_label)
        add_styled_table(
            doc,
            ["Sample ID", "Source Cohort / Attack", "Truth", "Predicted Category (Verdict)", "Fake %", "Match"],
            rows,
            [0.85, 1.85, 0.58, 2.05, 0.62, 0.60],
            font_pt=7.4,
        )

    add_h2(doc, "7.2 Complete Per-Sample Evaluation Tables (`80` Held-Out Items)")
    add_para(
        doc,
        "Tables 7.2 through 7.5 reproduce every individual item result generated verbatim by `models/eval_bank_results.json` for complete academic auditability:"
    )
    render_per_sample_table("image", "Table 7.2: Image Held-Out Evaluation Results (`10 Real + 10 Fake` -> `95.0%` Acc, `0.98` AUC)")
    render_per_sample_table("audio", "Table 7.3: Audio Held-Out Evaluation Results (`10 Real + 10 Fake` -> `85.0%` Acc, `0.94` AUC)")
    render_per_sample_table("video", "Table 7.4: Video Only Held-Out Evaluation Results (`10 Real + 10 Fake` -> `60.0%` Acc, `0.71` AUC)")
    render_per_sample_table("fusion", "Table 7.5: AV Fusion Held-Out Evaluation Results (`10 Real + 10 Fake` -> `80.0%` Acc, `0.93` AUC)")

    add_h2(doc, "7.3 Specialist Cohort Benchmarks: GenAI Diffusion, Unseen Audio & Video Speedup")
    add_para(
        doc,
        "Beyond the 80-clip interactive evaluation suite, larger specialist cohorts benchmark generalization across unseen image synthesis families (`N=138`), strictly unseen ASVspoof 2019 LA vocoders (`N=390`), and video face-ROI optimization:"
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_genai_benchmarks.png",
        "Figure 7.4: Dual-Scale GenAI Held-Out Per-Generator Accuracy (N=138, 0.9682 AUC) and JPEG Q85 Robustness (Right).",
        width_in=6.35,
    )
    genai_rows = []
    for k, v in genai_json["per_generator_test"].items():
        genai_rows.append([k, v["true_label"], str(v["count"]), f"{v['mean_ai_prob']:.4f}", f"{v['accuracy_at_0.50']*100:.1f}%"])
    genai_rows.append(["AI_InstaInfluencer (w/ +FFT Guard)", "AI_GENERATED", "1 (Spotlight)", "0.5760 (Q85: 0.5960)", "100.0%"])
    add_styled_table(
        doc,
        ["Held-Out Generator / Real Cohort (`N=138`)", "True Class", "Count", "Mean AI Prob", "Accuracy @0.50"],
        genai_rows,
        [2.35, 1.15, 0.95, 1.25, 0.85],
        font_pt=7.8,
    )

    add_figure(
        doc,
        FIG_DIR / "fig_v2_audio_unseen_attacks.png",
        "Figure 7.5: Unseen ASVspoof 2019 LA Eval Ablation (N=390 -> 0.9819 Hybrid AUC, 5.38% EER) & Per-Attack `A07–A19` Breakdown.",
        width_in=6.35,
    )
    w2v_rows = []
    for atk, vals in w2v_json["eval_per_unseen_attack"].items():
        w2v_rows.append([atk, str(vals["count"]), f"{vals['mean_spoof_prob']:.4f}", f"{vals['recall_at_0.5']*100:.2f}%"])
    add_styled_table(
        doc,
        ["ASVspoof LA Eval Attack (`A07–A19`)", "Clip Count", "Wav2Vec2 Mean Spoof Prob", "Wav2Vec2 Standalone Recall @0.50"],
        w2v_rows,
        [1.75, 1.15, 1.85, 1.80],
        font_pt=7.8,
    )

    add_h3(doc, "Table 7.8: AudioSpoofCNN Dev (`N=400`) Confusion & Classification Summary")
    cm_cnn = cnn_json["metrics"]["confusion_matrix"]
    rep_cnn = cnn_json["classification_report"]
    add_styled_table(
        doc,
        ["AudioSpoofCNN Dev Class (`N=400`, T*=0.963)", "Precision", "Recall", "F1-Score", "Support & Confusion Split"],
        [
            ["Bonafide (`0`)", f"{rep_cnn['bonafide']['precision']:.4f}", f"{rep_cnn['bonafide']['recall']:.4f}", f"{rep_cnn['bonafide']['f1-score']:.4f}", f"200 ({cm_cnn['bonafide']['predicted_bonafide']} TN / {cm_cnn['bonafide']['predicted_spoof']} FP)"],
            ["Spoof (`1`)", f"{rep_cnn['spoof']['precision']:.4f}", f"{rep_cnn['spoof']['recall']:.4f}", f"{rep_cnn['spoof']['f1-score']:.4f}", f"200 ({cm_cnn['spoof']['predicted_spoof']} TP / {cm_cnn['spoof']['predicted_bonafide']} FN)"],
            ["Overall Dev (`5` Epochs CPU)", f"Macro: {rep_cnn['macro avg']['precision']:.4f}", f"Acc: {cnn_json['metrics']['accuracy']*100:.1f}%", f"ROC-AUC: {cnn_json['metrics']['roc_auc']:.4f}", f"EER: {cnn_json['metrics']['eer_approx']*100:.1f}% · PR-AUC: {cnn_json['metrics']['pr_auc']:.4f}"],
        ],
        [1.90, 0.95, 0.95, 1.00, 1.75],
        font_pt=7.9,
    )

    add_figure(
        doc,
        FIG_DIR / "fig_v2_video_and_latency.png",
        "Figure 7.6: Google DFD Face-ROI Crop + Midjourney Detection Gain (Left) & End-to-End CPU Inference Latency Optimization (Right).",
        width_in=6.35,
    )

    # =========================================================================
    # CHAPTER 8: QUALITATIVE LIVE FORENSIC CASE STUDIES
    # =========================================================================
    add_chapter_heading(doc, "8", "Qualitative Live Forensic Case Studies & Signal Root-Cause Analyses")

    add_h2(doc, "8.1 Image Forensics: Genuine Camera Optics vs. AI Portrait Synthesis")
    add_para(
        doc,
        "Comparing `real_01_Demo_Authentic_Portrait.jpeg` against `07_ChatGPT_AI_Render.png` and `AI_InstaInfluencer.png` highlights why dual Real+Fake evidence is indispensable: the real camera portrait passes physical optical attenuation (`radial_decay_slope = -102.8 dB/dec`, `spectral_ratio = 0.535`, CMOS residual kurtosis `34.2`) giving `AUTHENTIC_REAL` (`75.2%` confidence), whereas the GPT-Image scene exhibits high-frequency spectral excess (`spectral_ratio = 0.814`, flattened `-41.8 dB/dec` decay), flagging `AI_GENERATED` (`86.5%` confidence)."
    )
    add_figure(
        doc,
        SHOT_DIR / "02_analyze_image_real_gradcam.png",
        "Figure 8.1: Genuine Camera Portrait (`01_Authentic_Human_Face.jpeg`) -> `AUTHENTIC_REAL` (75.2% real; slope -102.8 dB, ratio 0.535, kurtosis 34.2).",
        width_in=5.95,
    )
    add_figure(
        doc,
        SHOT_DIR / "04_analyze_image_chatgpt.png",
        "Figure 8.2: Generative AI Portrait (`07_ChatGPT_AI_Render.png`) -> `AI_GENERATED` (86.5% risk; FFT ratio 0.814, slope -41.8 dB, SRM std 0.0700).",
        width_in=5.95,
    )

    add_h2(doc, "8.2 Audio Anti-Spoofing & Waveform Root-Cause Discovery")
    add_para(
        doc,
        "Across bundled audio samples, `02_Authentic_Human_Voice.flac` cleared with `96.0%` authenticity (Log-Mel CNN `1.5%`, Wav2Vec2 `6.0%`), whereas `03_AI_Synthesized_Spoof_Voice.flac` tripped both streams (`99.9%` CNN, `85.0%` Wav2Vec2 -> `91.7% AI_GENERATED`). An insightful diagnostic occurred on legacy file `04_Authentic_Human_Speech.wav`: signal inspection revealed quantized `1s` RMS energy cycling (`[0.0913, 0.0646, 0.0915, 0.0646]`) with negligible energy above `8 kHz` (`e>=8k = 0.02`)—explaining why both detectors flagged synthetic processing rather than false failure, and prompting our exclusion of looped artifacts from clean benchmark claims."
    )
    add_figure(
        doc,
        SHOT_DIR / "05_analyze_audio_spoof_spectrogram.png",
        "Figure 8.3: Synthetic TTS Cloned Voice (`03_AI_Synthesized_Spoof_Voice.flac`) Flagged at 91.7% (`AI_GENERATED`) with High-Frequency Cutoff Signatures.",
        width_in=5.95,
    )
    add_figure(
        doc,
        SHOT_DIR / "08_analyze_video_frame_timeline.png",
        "Figure 8.4: Video Spatial Sampling Timeline (`06_Multimodal_Video_Sample.mp4`) Pinpointing Per-Frame Manipulation Risk Spikes (64%–92%).",
        width_in=5.95,
    )

    add_h2(doc, "8.3 Verbatim Plain-English Conclusions Generated on Held-Out Evaluation Cases")
    add_para(
        doc,
        "To demonstrate how `explainability.py` maps measured signals into transparent prose for non-technical examiners across every modality, Table 8.1 reproduces verbatim `layman_explanation` strings saved directly by `run_eval_bank.py` in `models/eval_bank_results.json`:"
    )
    showcase_ids = [
        ("image", "img_real_01"),
        ("image", "img_fake_01"),
        ("audio", "aud_real_01"),
        ("audio", "aud_fake_01"),
        ("video", "vid_fake_09"),
        ("fusion", "fus_fake_08"),
    ]
    showcase_rows = []
    for mod_k, sid in showcase_ids:
        match = next((x for x in eval_bank_json["modalities"][mod_k]["samples"] if x["id"] == sid), None)
        if match:
            showcase_rows.append([
                f"{sid}\n({mod_k.upper()})",
                f"Truth: {match['ground_truth']}\nPred: {match['predicted_category']}\nFake Risk: {match['fake_score']*100:.1f}%",
                match["layman_explanation"],
            ])
    add_styled_table(
        doc,
        ["Held-Out Case", "Verdict & Score", "Verbatim Plain-English Layman Conclusion Generated by Backend"],
        showcase_rows,
        [1.10, 1.40, 4.05],
        font_pt=7.7,
    )

    add_h2(doc, "8.4 Signal Calibration & Inter-Stream Conflict Resolution Protocol")
    add_para(
        doc,
        "Forensic investigators rarely encounter textbook clean samples: social-media uploads strip camera EXIF metadata, re-encode speech through narrowband codecs, or pair genuine human video with cloned dubbing. Relying on a single uncalibrated classifier causes brittle threshold flips. VeriSight AI resolves conflicting evidence across physical, spectral, spatial, and acoustic streams through explicit mathematical guardrails rather than silent score averaging."
    )
    add_para(
        doc,
        "First, when neural image classifiers hesitate near middle probabilities on high-resolution diffusion portraits whose textures evade spatial smoothing (such as AI_InstaInfluencer.png), physical 2D Hann-windowed FFT telemetry intervenes whenever radial decay flattens above -55 dB/dec or spectral excess crosses 0.72. Second, across video and audio-visual workloads, ffprobe inspects embedded stream headers so silent clips trigger deterministic renormalization (50% Visual / 50% Temporal) instead of penalizing missing sound, while any score falling inside [0.44, 0.56] is routed explicitly to INCONCLUSIVE so human analysts inspect both Real and Fake proof cards before acting (Table 8.2)."
    )
    add_styled_table(
        doc,
        ["Forensic Scenario / Conflict Mode", "Conflicting Signals Observed", "Active Guardrail / Rule Applied", "Final Calibrated Forensic Outcome"],
        [
            ["Diffuse AI Portrait w/ Weak Spatial Seams", "FF++ spatial tamper low (`< 0.20`), GenAI linear score borderline (`0.34–0.49`)", "`2D Hann FFT` Guard (`spectral_ratio >= 0.76` or flattened `> -55 dB/dec`)", "Promoted to `AI_GENERATED` with spectral proof citations"],
            ["Small Portrait Subject in Wide Frame", "Full-frame background dilutes facial manipulation features", "Haar Face-ROI detector (`face area < 35%` -> `1.45x` padded crop)", "Prevents wide-frame dilution & sharpens Face-ROI tamper scoring"],
            ["Asymmetric Cloned Voice on Real Video", "Genuine camera optics (`Visual < 0.25`) + cloned speech (`Audio > 0.75`)", "Late Fusion `35/35/30` stream fusion flags audio channel anomaly", "Catches dubbed threats (`fus_fake_08..10`) & cites acoustic conflict"],
            ["Silent Compressed Camera Footage", "Zero audio track + H.264 blockiness elevating temporal jitter", "`ffprobe` detects no audio -> renormalizes `Visual 50% / Temporal 50%`", "Prevents `30%` dead-weight dilution; flags video compression caveat"],
            ["Vocoded vs Genuine Speech Disagreement", "`AudioSpoofCNN` (`45%`) vs `Wav2Vec 2.0` (`55%`) diverge near cutoff", "Fixed `45/55` weighted calibration + `[0.44, 0.56]` margin", "Routes borderline clips (`0.44–0.56`) to `INCONCLUSIVE`"],
            ["Low-Bitrate Looped Speech (`<= 8 kHz`)", "Periodic `1s` RMS quantization & energy cutoff above `8 kHz`", "Acoustic real vs fake telemetry surfaces spectral cutoff & smoothness", "Root-cause artifact audit prevents distorting clean human benchmarks"],
        ],
        [1.45, 1.75, 1.75, 1.60],
        font_pt=7.7,
    )

    # =========================================================================
    # CHAPTER 9: AUTOMATED VERIFICATION, CPU LATENCY & SECURITY GOVERNANCE
    # =========================================================================
    add_chapter_heading(doc, "9", "Automated Software Verification, CPU Latency & Security Governance")

    add_h2(doc, "9.1 Automated Pytest Suite Verification (`21 / 21` Passing)")
    add_para(
        doc,
        "Running `.\\.venv\\Scripts\\python.exe -m pytest backend/tests -v` validates REST schemas, security sanitization, preprocessing shapes, checkpoint loading, non-constant spectral telemetry, dual Real/Fake evidence lists, layman explanation generation, and all 80 held-out bank manifest items (`21 passed` in `60.28s` CPU run)."
    )
    add_styled_table(
        doc,
        ["Pytest Test Module", "Verified Test Cases Included", "Count", "Status"],
        [
            ["`backend/tests/test_api.py`", "`test_health`, `test_models_endpoint`, `test_audio_metrics_endpoint`, `test_inspect_audio`, `test_audio_prediction_direct`, `test_audio_prediction_modality_route`, `test_unsupported_modality`", "7", "7 / 7 PASSED"],
            ["`backend/tests/test_dual_evidence_and_eval_bank.py`", "`test_eval_bank_manifest_has_10_real_10_fake_all_modalities`, `test_eval_bank_results_summary_valid`, `test_system_overview_and_eval_endpoints`, `test_dual_evidence_and_layman_proof_returned_for_image_and_audio`", "4", "4 / 4 PASSED"],
            ["`backend/tests/test_preprocessing.py`", "`test_face_cropper_synthetic_frame`, `test_audio_mel_preprocessor_synthetic_audio`", "2", "2 / 2 PASSED"],
            ["`backend/tests/test_realistic_forensics.py`", "`test_temporal_video_lazy_initialization`, `test_wav2vec2_loads_trained_head`, `test_hann_fft_and_checkerboard_not_constant`, `test_image_realistic_genai_proof_fields`, `test_audio_realistic_proof_fields`, `test_video_realistic_ai_generated_proof_fields`", "6", "6 / 6 PASSED"],
            ["`backend/tests/test_wav2vec2.py`", "`test_wav2vec2_detector_shapes`, `test_audio_detector_hybrid_ensemble`", "2", "2 / 2 PASSED"],
        ],
        [1.95, 3.15, 0.55, 0.90],
        font_pt=7.7,
    )

    add_h2(doc, "9.2 Frontend Production Build & Model-Agnostic Cleanliness Audit")
    add_bullet(
        doc,
        "Strict TypeScript & Vite Bundle Check:",
        "`cd frontend && npm run build` (`tsc -b && vite build`) compiles `2,648` modules with zero TypeScript errors (`dist/assets/index-Bsm0D5kR.css` `37.23 kB`, `index-Bmv6zbUw.js` `1,238.01 kB`)."
    )
    add_bullet(
        doc,
        "Zero Leaked Internal Labels Check:",
        "Grep verification across `App.tsx`, `DualEvidenceSection.tsx`, all four `*ForensicView.tsx` components, `VerdictBanner.tsx`, and `HolographicGlobe.tsx` confirms zero hardcoded references to internal model or backend framework identifiers."
    )

    add_h2(doc, "9.3 CPU Latency Optimization & Security / Custody Controls")
    add_styled_table(
        doc,
        ["Operational Bottleneck", "Baseline Latency / Behavior", "Optimized v2.3 Performance", "Technical Mechanism Applied"],
        [
            ["FastAPI Module Startup", "~7.0s cold import block", "Instant non-blocking import", "Lazy `threading.Lock()` getters (`_get_feature_extractor`, etc.)"],
            ["Frame Video Scan (`MP4`)", "9.16s – 10.65s (8 frames)", "2.39s – 3.79s", "Sequential `capture.grab()` skipping + `include_gradcam=False`"],
            ["Multimodal Fusion (`AV`)", "13.43s – 18.11s", "6.30s – 10.74s", "6-frame fusion sampling + `4s` Wav2Vec2 cap + threadpool"],
            ["High-Res Image Scan", "2.95s full PNG encoding", "0.55s – 1.24s (warmed CPU)", "`512px` Grad-CAM overlay cap + cached `EfficientNet-B0`"],
            ["Credential & Custody Hygiene", "External token risk if saved", "0 saved credentials; full SHA-256", "`os.environ.get('HF_TOKEN')` only + JSON custody export certificates"],
        ],
        [1.45, 1.45, 1.50, 2.15],
        font_pt=8.0,
    )

    # =========================================================================
    # CHAPTER 10: LIMITATIONS, DEPLOYMENT GUIDE, CONCLUSION & REFERENCES
    # =========================================================================
    add_chapter_heading(doc, "10", "Honest Limitations, Deployment Guide, Conclusion & References")

    add_h2(doc, "10.1 Honest Limitations & Domain Boundaries")
    add_bullet(
        doc,
        "1. Heavy Social-Media Video Recompression (`FP=6/10` on Video Only):",
        "H.264 re-encoding degrades pixel-level sharpness and high-frequency statistics on genuine camera interviews (such as Google DFD real clips), lowering single-stream video accuracy to `60.0%` (`0.71` AUC). Multimodal AV Fusion substantially compensates (`80.0%` accuracy, `0.93` AUC), yet unvoiced heavily transcoded footage remains challenging."
    )
    add_bullet(
        doc,
        "2. Audio Attack Asymmetry (A07, A10, A19):",
        "Standalone Wav2Vec 2.0 achieves lower recall (`46.67%`) on hidden waveform-concatenation attacks `A07, A10, A19`. Blending `45%` Log-Mel CNN covers most blind spots (`98.19%` combined AUC), though noisy multilingual recordings remain a target for broader fine-tuning."
    )
    add_bullet(
        doc,
        "3. Pending Third-Party Gated Benchmarks:",
        "Full evaluation on `nuriachandra/Deepfake-Eval-2024` awaits Hugging Face author review (`HTTP 403`) under `CC-BY-SA-4.0`, and official Celeb-DF v2 approval tracks similarly inside `dataset_registry.json`."
    )
    add_bullet(
        doc,
        "4. Offline MediaPipe EAR/MAR Decoupling:",
        "468-landmark eye-blink and lip-kinematics charts currently execute via standalone forensic tooling (`backend/app/forensics/`) rather than synchronously on every web video upload in order to preserve sub-7s CPU responsiveness."
    )

    add_h2(doc, "10.2 Local Execution & Reproducibility Guide")
    add_callout(
        doc,
        "Verified Windows PowerShell Launch & Verification Commands",
        "1. Start Production Server (API + Built React UI at http://127.0.0.1:8000):\n"
        "   cd VeriSight_AI_v2 && .\\.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000\n"
        "2. Execute Automated Backend Test Suite (`21/21` Passing):\n"
        "   .\\.venv\\Scripts\\python.exe -m pytest backend/tests -v\n"
        "3. Rebuild Frontend TypeScript & Vite Bundle:\n"
        "   cd frontend && npm run build\n"
        "4. Re-Run 80-Sample (10R/10F) Held-Out Evaluation:\n"
        "   .\\.venv\\Scripts\\python.exe -m backend.app.forensics.run_eval_bank",
        border_hex="13294B",
        bg_hex="F8FAFC",
    )

    add_h2(doc, "10.3 Free Deployment Architecture Considerations")
    add_para(
        doc,
        "Because VeriSight AI bundles full PyTorch + torchaudio (`WAV2VEC2_BASE`) weights cleanly inside Python without heavy external GPUs, deployment strategy depends primarily on RAM limits across free hosting providers (Table 10.1):"
    )
    add_styled_table(
        doc,
        ["Deployment Option", "Free Compute / Memory Allowance", "Fit for Full PyTorch Multimodal Inference", "Recommended Architecture Note"],
        [
            ["Local PowerShell Workstation (`127.0.0.1:8000`)", "Full host CPU + 8–16 GB local RAM", "Optimal (0 network latency, 100% private)", "Recommended for capstone defense & offline triage"],
            ["Hugging Face Spaces (Docker CPU Basic)", "`2 vCPU` · `16 GB RAM` persistent container", "Strong Fit (~350–400 MB+ `WAV2VEC2` fits cleanly)", "Single container serves FastAPI + `frontend/dist` cleanly"],
            ["Render Free Web Service + Vercel Frontend", "Vercel static free vs Render `512 MB RAM` cap", "Tight (`512 MB` OOM risk loading `WAV2VEC2_BASE`)", "Requires lightweight CNN-only profile or `16 GB` host"],
        ],
        [1.60, 1.45, 1.65, 1.85],
        font_pt=7.8,
    )

    add_h2(doc, "10.4 Conclusion & Future Engineering Roadmap")
    add_para(
        doc,
        "VeriSight AI v2.3 demonstrates that accurate, privacy-preserving multimodal deepfake and generative AI detection can operate smoothly on commodity CPU hardware while maintaining strict empirical and ethical transparency. By replacing black-box percentages with balanced Authentic vs. Fake technical signals, plain-English conclusions anchored to concrete physics and neural measurements, `SHA-256` custody manifests, a clean decoupled React/FastAPI architecture, and a verified 80-clip held-out evaluation suite, the platform bridges academic research and real-world digital forensic readiness."
    )
    add_para(doc, "Prioritized future engineering milestones include:", bold_prefix="Future Engineering Roadmap: ")
    add_bullet(doc, "1. Deepfake-Eval-2024 Execution Post-Approval:", "Run `eval_deepfake2024.py` once author access transitions from HTTP 403 to approved under strict `CC-BY-SA-4.0` eval-only terms.")
    add_bullet(doc, "2. Compression-Aware Temporal Fine-Tuning:", "Expand video training with multi-bitrate H.264/HEVC CRF compression augmentation to suppress false positives on heavily transcoded real camera footage.")
    add_bullet(doc, "3. C2PA Content Credentials Interoperability:", "Combine statistical forensic proofs with cryptographic C2PA provenance manifest verification when hardware camera signatures exist.")

    add_h2(doc, "10.5 Technical References")
    refs = [
        "[1] Rossler, A., Cozzolino, D., Verdoliva, L., Riess, C., Thies, J., & Niessner, M. (2019). FaceForensics++: Learning to Detect Manipulated Facial Images. IEEE/CVF ICCV.",
        "[2] Todisco, M., Wang, X., Vestman, V., et al. (2019). ASVspoof 2019: Future Horizons in Spoofed and Fake Audio Detection. INTERSPEECH.",
        "[3] Baevski, A., Zhou, Y., Mohamed, A., & Auli, M. (2020). wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations. NeurIPS.",
        "[4] Tan, M., & Le, Q. V. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML.",
        "[5] Selvaraju, R. R., et al. (2017). Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization. IEEE ICCV.",
        "[6] Frank, J., & Schonherr, L. (2021). WaveFake: A Data Set to Facilitate Audio Deepfake Detection. NeurIPS Datasets and Benchmarks.",
        "[7] Durall, R., Keuper, M., & Keuper, J. (2020). Watch Your Up-Convolution: CNN Based Generative Deep Neural Networks Are Failing to Reproduce Spectral Distributions. IEEE CVPR.",
        "[8] Lugaresi, C., et al. (2019). MediaPipe: A Framework for Perceiving and Processing Reality (468-Point Face Mesh EAR/MAR). Google AI.",
        "[9] Chandra, N., et al. (2024). Deepfake-Eval-2024: A Multi-Modal In-the-Wild Benchmark of Deepfakes Circulated in 2024. Hugging Face (`CC-BY-SA-4.0`).",
        "[10] Dufour, N., & Gully, A. (2019). Contributing Data to Deepfake Detection Research (`DeepfakeDetection` / Google & Jigsaw).",
    ]
    for rf in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2.8)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        add_rich_runs(p, rf, font_size=9.2, base_color=SLATE)

    add_chapter_heading(doc, "Appendix A", "Complete Project Directory Structure & Engineering Deliverables")
    add_para(
        doc,
        "Table A.1 indexes the complete top-level directory organization of `VeriSight_AI_v2/`, mapping backend inference modules, forensic signal extractors, frontend 3D visualizers, curated benchmarks, saved model weights, and academic project deliverables:"
    )
    add_styled_table(
        doc,
        ["Directory Path", "File / Submodule Summary", "Engineering Role"],
        [
            ["`backend/app/`", "`main.py`, `schemas.py`", "FastAPI REST API server, Pydantic validation, CORS, static SPA serving"],
            ["`backend/app/inference/`", "`image_detector.py`, `audio_detector.py`, `video_detector.py`, `temporal_video_detector.py`, `late_fusion.py`", "5 thread-safe lazy inference pipelines with calibration & error bounds"],
            ["`backend/app/forensics/`", "`explainability.py`, `genai_features.py`, `build_eval_bank.py`, `run_eval_bank.py`, `eval_deepfake2024.py`, `face_landmarks.py`, `behavior_analysis.py`", "Dual Real/Fake explainability, 2D FFT/SRM extraction, 10R/10F evaluation & EAR/MAR kinematics"],
            ["`backend/app/audio/`", "`model.py`, `wav2vec2_model.py`, `train_audio_cnn.py`, `train_wav2vec2_head.py`", "Log-Mel CNN & Wav2Vec 2.0 classification head architectures and CPU trainers"],
            ["`backend/tests/`", "`test_api.py`, `test_dual_evidence_and_eval_bank.py`, `test_preprocessing.py`, `test_realistic_forensics.py`, `test_wav2vec2.py`", "21 automated pytest integration & unit verification checks"],
            ["`frontend/src/`", "`App.tsx`, `style.css`, `types/index.ts`, `components/*.tsx`, `components/3d/*.tsx`", "Scrollable 3-section UI, Dual Evidence cards, 3D HoloGlobe & Spectrogram meshes"],
            ["`data/eval_bank/`", "`eval_bank_manifest.json`, `image/`, `audio/`, `video/`, `fusion/`", "80 curated held-out samples (`10 Real + 10 Fake` across all 4 modalities)"],
            ["`dataset_manager/`", "`dataset_registry.json`", "Dataset licensing, access gating & non-training compliance ledger"],
            ["`models/`", "`image/*.pth`, `audio/*.pth`, `video/*.pth`, `face_landmarker/face_landmarker.task`, `eval_bank_results.json`", "Saved neural checkpoints, MediaPipe task asset, and JSON evaluation outputs"],
            ["`docs/` & scripts", "`VeriSight_AI_Project_Report_40Pages.docx`, `VeriSight_AI_10Min_Demo_Pitch.pptx`, `figures/`, `screenshots/`", "40-page dissertation report, 10-min defense PPTX, charts, and live UI captures"],
        ],
        [1.30, 2.75, 2.50],
        font_pt=7.7,
    )

    add_chapter_heading(doc, "Appendix B", "Dual-Evidence API Contract & Live Instructor Demo Playbook")
    add_h2(doc, "B.1 Standardized Dual-Evidence Prediction Response Schema")
    add_para(
        doc,
        "Every prediction response generated across Image, Audio, Video, and Fusion endpoints conforms to the unified JSON fields documented in `backend/app/forensics/explainability.py` and consumed by `DualEvidenceSection.tsx`:"
    )
    add_formula_box(
        doc,
        "Schema B.1 — Unified Dual-Evidence & Layman Output Structure (Observed in /api/v1/predict/*)",
        "{\n"
        "  \"status\": \"ok\", \"modality\": \"image | audio | video | fusion\",\n"
        "  \"result\": {\n"
        "    \"verdict\": \"REAL-LIKE | SPOOF-LIKE | INCONCLUSIVE\",\n"
        "    \"classification_category\": \"AUTHENTIC_REAL | FACIAL_DEEPFAKE | AI_GENERATED | INCONCLUSIVE\",\n"
        "    \"real_evidence\": [ { \"signal\": \"...\", \"value\": \"...\", \"status\": \"normal|borderline\", \"detail\": \"...\" } ],\n"
        "    \"fake_evidence\": [ { \"signal\": \"...\", \"value\": \"...\", \"status\": \"anomaly|normal\", \"detail\": \"...\" } ],\n"
        "    \"technical_explanation\": \"Technical Analysis -> quantitative basis & exact metrics\",\n"
        "    \"layman_explanation\": \"In simple terms: plain-language conclusion pointing to measured signals\"\n"
        "  }\n"
        "}",
        "Populated cleanly across all five detector endpoints alongside SHA-256 chain-of-custody hashes."
    )

    add_h2(doc, "B.2 Live 5-Step Examiner Demonstration Protocol")
    add_para(
        doc,
        "Examiners reviewing VeriSight AI locally at `http://127.0.0.1:8000` can verify every architectural upgrade in under five minutes using the structured sequence in Table B.1:"
    )
    add_styled_table(
        doc,
        ["Demo Step", "Target UI Section / Route", "Recommended Action", "Expected Auditable Verification"],
        [
            ["Step 1", "`#overview` Hero & Modality Grid", "Inspect 3D Globe & 4 modality cards", "Zero hardcoded ML/backend framework strings in static UI cards"],
            ["Step 2", "`#analyze` -> `Real Portrait` vs `GenAI Render`", "Click both quick-demo buttons sequentially", "Emerald Real Proof vs Magenta AI Proof appear side-by-side ABOVE plain English"],
            ["Step 3", "`#analyze` -> Audio & AV Fusion tabs", "Test `Cloned Voice` (`3D Mesh`) & `Manipulated AV Clip`", "Calibrated `45/55` audio weights, `35/35/30` fusion weights & SHA-256 JSON export"],
            ["Step 4", "`#evaluation` (10R/10F Matrix) & `#how-it-works`", "Click any held-out sample -> `Inspect Live`; review Stages 1–4", "80-sample metrics (`95%` Img / `85%` Aud / `60%` Vid / `80%` Fus) + `Deepfake-Eval-2024` 403 notice"],
            ["Step 5", "Swagger OpenAPI `/docs` (`GET /api/v1/system/overview`)", "Execute overview endpoint cleanly in Swagger UI", "Proves model/stage docs are served live by FastAPI decoupled from React"],
        ],
        [0.75, 1.85, 1.85, 2.10],
        font_pt=7.7,
    )

    add_h2(doc, "B.3 Verified Evaluation Timing & Local Execution Profile")
    add_para(
        doc,
        "Table B.2 consolidates CPU execution timings recorded during `run_eval_bank.py` alongside verified production asset sizes:"
    )
    add_styled_table(
        doc,
        ["Evaluation / Subsystem Component", "Sample / Asset Count", "Measured CPU Time / Footprint", "Verified Artifact Reference"],
        [
            ["Image Held-Out Batch (`image`)", "20 images (10R / 10F)", "`30.13s` total (`~1.51s/img`)", "`models/eval_bank_results.json` (`95.0%` Acc, `0.98` AUC)"],
            ["Audio Held-Out Batch (`audio`)", "20 clips (10R / 10F)", "`33.85s` total (`~1.69s/clip`)", "`models/eval_bank_results.json` (`85.0%` Acc, `0.94` AUC)"],
            ["Video Only Held-Out Batch (`video`)", "20 videos (10R / 10F)", "`125.95s` total (`~6.30s/clip`)", "`models/eval_bank_results.json` (`60.0%` Acc, `0.71` AUC)"],
            ["AV Fusion Held-Out Batch (`fusion`)", "20 videos w/ audio (10R / 10F)", "`994.24s` total (all 3 streams)", "`models/eval_bank_results.json` (`80.0%` Acc, `0.93` AUC)"],
            ["Trained Neural Checkpoints (`models/`) & Frontend", "5 `.pth` + 1 `.task` + React `dist`", "`~24.1 MB` models · `1.28 MB` Vite dist", "`verisight_*` weights + `frontend/dist/assets/`"],
        ],
        [1.80, 1.35, 1.55, 1.85],
        font_pt=7.7,
    )

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"SAVED_40PAGE_DOCX={OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    build_report()
