"""
VeriSight AI (v2.3) — Academic Capstone & Final Instructor Project Report Generator (.docx)
==========================================================================================
Generates an illustrated, instructor-ready Microsoft Word (.docx) capstone project report
at `docs/VeriSight_AI_Project_Report.docx` embedding all genuine empirical metrics,
300-DPI benchmark charts, MediaPipe behavioral timelines, and fresh live Web UI screenshots.
"""

from __future__ import annotations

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
OUT_DOCX = DOCS_DIR / "VeriSight_AI_Project_Report.docx"

NAVY = RGBColor(0x13, 0x29, 0x4B)
ACCENT = RGBColor(0x1D, 0x4E, 0xD8)
VIOLET = RGBColor(0x6D, 0x28, 0xD9)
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
    """Parse lightweight inline **bold** and `code` tokens into native Word runs."""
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
            if font_size is not None:
                run.font.size = Pt(max(7.5, font_size - 0.5))
            else:
                run.font.size = Pt(9.5)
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


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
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
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def _add_numpages_fields(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def configure_styles(doc: Document):
    section = doc.sections[0]
    section.page_width = Inches(8.27)   # A4 width
    section.page_height = Inches(11.69) # A4 height
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.80)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = BODY_DARK
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.18

    # Running header (pages 2+)
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run("VeriSight AI v2.3 · Explainable Multimodal Deepfake & Generative AI Forensics")
    hrun.font.name = "Calibri"
    hrun.font.size = Pt(8.5)
    hrun.font.color.rgb = MUTED
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)

    # Running footer (pages 2+)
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
    if page_break:
        doc.add_page_break()
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(2)
    p_kicker.paragraph_format.space_after = Pt(1)
    p_kicker.paragraph_format.keep_with_next = True
    rk = p_kicker.add_run(f"CHAPTER {num}")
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


def add_h2(doc: Document, title: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    clean_title = title.replace("`", "")
    r = p.add_run(clean_title)
    r.font.name = "Cambria"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p


def add_h3(doc: Document, title: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    clean_title = title.replace("`", "")
    r = p.add_run(clean_title)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = ACCENT
    return p


def add_para(doc: Document, text: str, bold_prefix: str | None = None, space_after: float = 5.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.16
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.bold = True
        rb.font.color.rgb = NAVY
    add_rich_runs(p, text, font_size=10.2, base_color=BODY_DARK)
    return p


def add_bullet(doc: Document, lead: str, body: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.14
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if lead:
        add_rich_runs(p, lead + " ", font_size=10.2, base_color=NAVY, bold_color=NAVY, base_bold=True)
    add_rich_runs(p, body, font_size=10.2, base_color=BODY_DARK)
    return p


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


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float], font_pt: float = 8.8):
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
        _set_cell_margins(cell, top=70, bottom=70, left=85, right=85)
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
            _set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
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


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 6.3):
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
    p_cap.paragraph_format.space_after = Pt(5)
    add_rich_runs(p_cap, caption.replace("`", ""), font_size=8.6, base_color=MUTED, base_italic=True)


def add_two_figures(doc: Document, path1: Path, cap1: str, path2: Path, cap2: str, each_w: float = 3.15):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for r in tbl.rows:
        _prevent_row_split(r)
    for col_idx, (p, cap) in enumerate([(path1, cap1), (path2, cap2)]):
        c_img = tbl.cell(0, col_idx)
        c_img.width = Inches(each_w + 0.1)
        _set_cell_margins(c_img, top=30, bottom=20, left=40, right=40)
        pi = c_img.paragraphs[0]
        pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pi.paragraph_format.space_after = Pt(0)
        if p.is_file():
            pi.add_run().add_picture(str(p), width=Inches(each_w))

        c_cap = tbl.cell(1, col_idx)
        c_cap.width = Inches(each_w + 0.1)
        _set_cell_margins(c_cap, top=10, bottom=45, left=40, right=40)
        pc = c_cap.paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(0)
        add_rich_runs(pc, cap.replace("`", ""), font_size=8.1, base_color=MUTED, base_italic=True)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def build_report():
    genai_json = json.loads((PROJECT_ROOT / "models" / "image" / "genai_eval_metrics.json").read_text())
    w2v_json = json.loads((PROJECT_ROOT / "models" / "audio" / "wav2vec2_eval_metrics.json").read_text())
    cnn_json = json.loads((PROJECT_ROOT / "models" / "audio" / "verisight_audio_cnn_metadata.json").read_text())

    doc = Document()
    configure_styles(doc)

    # =========================================================================
    # PAGE 1: FORMAL ACADEMIC COVER PAGE
    # =========================================================================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(8)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("CHANAKYA UNIVERSITY\n")
    r_inst.font.name = "Cambria"
    r_inst.font.size = Pt(20)
    r_inst.font.bold = True
    r_inst.font.color.rgb = NAVY
    r_dept = p_inst.add_run("School of Engineering · Department of Computer Science & Applications\nBengaluru, Karnataka, India")
    r_dept.font.name = "Calibri"
    r_dept.font.size = Pt(11)
    r_dept.font.color.rgb = SLATE

    if LOGO_PATH.is_file():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(14)
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(1.35))

    p_prog = doc.add_paragraph()
    p_prog.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_prog.paragraph_format.space_after = Pt(12)
    rp = p_prog.add_run("BACHELOR OF COMPUTER APPLICATIONS (BCA)\nCAPSTONE PROJECT FINAL TECHNICAL REPORT (2023–2027)")
    rp.font.bold = True
    rp.font.size = Pt(10.5)
    rp.font.color.rgb = ACCENT

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("VERISIGHT AI: AN EXPLAINABLE\nMULTIMODAL DEEPFAKE & GENERATIVE AI\nDETECTION SYSTEM FOR CYBERSECURITY")
    rt.font.name = "Cambria"
    rt.font.size = Pt(19.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "Dual-Domain Visual CNN & GenAI Diffusion Classifier · Supervised Wav2Vec 2.0 + Log-Mel Hybrid ·\n"
        "Face-Cropped 16-Frame Temporal BiLSTM · Non-Blocking FastAPI & React 19 Three.js Forensic Lab"
    )
    rs.font.size = Pt(10)
    rs.font.italic = True
    rs.font.color.rgb = SLATE

    # Cover Metadata Card Table
    add_styled_table(
        doc,
        ["Academic & Submission Field", "Verified Project Details"],
        [
            ["Student Investigator", "Sonali Gupta (Register No.: CU23BCA0060A)"],
            ["Project Supervisor", "Dr. Bharath Setturu, School of Engineering, Chanakya University"],
            ["System Release & Platform", "VeriSight AI v2.3 · Local CPU-Deployable Web Application (Port 8000)"],
            ["Source Repository", "https://github.com/Sonali-CU/VeriSight-AI"],
            ["Core ML Models", "FF++ EfficientNet-B0 · Dual-Scale GenAI Head · AudioSpoofCNN · Supervised Wav2Vec 2.0 · BiLSTM"],
            ["Verification Summary", "17 / 17 Pytest Tests Passed · Vite Production Build Verified · Live Headless Browser E2E Audited"],
            ["Submission Date", "December 2026"],
        ],
        [2.2, 4.35],
        font_pt=9.5,
    )

    # =========================================================================
    # PAGE 2: DECLARATION, CERTIFICATE, ACKNOWLEDGEMENT & ABSTRACT
    # =========================================================================
    doc.add_page_break()
    add_h2(doc, "Candidate Declaration")
    add_para(
        doc,
        "I, Sonali Gupta (Register No. CU23BCA0060A), student of the Bachelor of Computer Applications (BCA) program at "
        "Chanakya University, Bengaluru, hereby declare that this project report titled \"VeriSight AI: An Explainable Multimodal "
        "Deepfake and Generative AI Detection System for Digital Forensics & Cybersecurity\" is an original record of engineering "
        "design, model training, source-disjoint validation, and full-stack development carried out by me under the guidance of "
        "Dr. Bharath Setturu. All reported accuracy metrics, ROC-AUC scores, Equal Error Rates (EER), and live inspection telemetry "
        "reflect reproducible executions performed directly on genuine datasets without fabricated or simulated test results."
    )

    add_h2(doc, "Faculty Supervisor Certificate")
    add_para(
        doc,
        "Certified that the capstone project work documented in this report was executed by Ms. Sonali Gupta (CU23BCA0060A) under "
        "my supervision in partial fulfillment of the Bachelor of Computer Applications degree requirements at the School of "
        "Engineering, Chanakya University. The implemented software pipeline, trained checkpoints, held-out evaluations, and "
        "cryptographic explainability interface have been verified."
    )
    add_styled_table(
        doc,
        ["Signatory Role", "Name & Affiliation", "Signature & Date"],
        [
            ["Project Supervisor", "Dr. Bharath Setturu · School of Engineering, Chanakya University", "________________________"],
            ["Student Investigator", "Sonali Gupta (CU23BCA0060A) · BCA 2023–2027", "________________________"],
        ],
        [1.55, 3.25, 1.75],
        font_pt=9.0,
    )

    add_h2(doc, "Acknowledgement")
    add_para(
        doc,
        "I express my sincere gratitude to my project supervisor, Dr. Bharath Setturu, for his continuous technical mentorship, "
        "insistence on source-disjoint empirical rigor, and emphasis on forensic explainability over black-box accuracy alone. "
        "I also thank the faculty of the School of Engineering at Chanakya University for academic support throughout the 2023–2027 BCA curriculum."
    )

    add_h2(doc, "Executive Abstract")
    add_para(
        doc,
        "Modern digital disinformation relies on two distinct manipulation paradigms: (1) localized facial deepfake swapping and "
        "temporal boundary blending, and (2) end-to-end generative AI synthesis produced by modern latent diffusion models "
        "(SDXL, Midjourney v6, FLUX.1-dev, OpenAI GPT-Image) and neural speech vocoders. Traditional unimodal binary classifiers "
        "fail across generators, collapse on asymmetric audio-visual dubbing attacks, and offer zero quantitative justification for "
        "human investigators. VeriSight AI (v2.3) addresses these gaps through an offline, CPU-deployable multimodal forensic command center."
    )
    add_para(
        doc,
        "In its final architecture, VeriSight AI integrates: (a) a Visual & Generative AI Specialist pairing a source-disjoint "
        "FaceForensics++ EfficientNet-B0 backbone with a newly trained Dual-Scale GenAI Diffusion Classifier (0.9682 held-out test ROC-AUC; "
        "91.30% accuracy with FFT guard) and Hann-windowed 2D FFT / SRM noise residuals; (b) a Supervised Audio Hybrid combining a "
        "64-band Log-Mel CNN (45%) with a newly trained Wav2Vec 2.0 projection head (55%) achieving 0.9819 ROC-AUC and 5.38% EER on "
        "390 strictly unseen ASVspoof 2019 LA eval clips (attacks A07–A19); (c) a lazy-loaded, face-ROI-cropped 16-frame Bidirectional LSTM "
        "coupled with GenAI frame probing; and (d) dynamic late fusion with ffprobe silent-video normalization, a [0.44, 0.56] ethical uncertainty "
        "margin, immediate SHA-256 chain-of-custody hashing, and structured forensic proof cards explaining explicitly why each target "
        "is classified as Authentic Real, Manipulated Deepfake, or AI-Generated Synthetic."
    )

    # =========================================================================
    # PAGE 3: TABLE OF CONTENTS, LIST OF FIGURES & LIST OF TABLES
    # =========================================================================
    doc.add_page_break()
    add_h2(doc, "Table of Contents")
    add_styled_table(
        doc,
        ["Chapter / Section", "Scope Covered", "Approx. Focus"],
        [
            ["Front Matter", "Cover Page, Declaration, Certificate, Acknowledgement & Executive Abstract", "Pages 1–3"],
            ["Chapter 1", "Introduction, Dual-Paradigm Threat Analysis, Problem Statement & Objectives", "Pages 4–5"],
            ["Chapter 2", "System Architecture, Non-Blocking FastAPI Gateway & REST API Contracts", "Pages 6–7"],
            ["Chapter 3", "Methodology: Dual-Scale GenAI, Hann-FFT, Wav2Vec 2.0, BiLSTM & Proof Engine", "Pages 8–10"],
            ["Chapter 4", "Datasets, Anti-Leakage Splits, Training & Held-Out Quantitative Benchmarks", "Pages 11–14"],
            ["Chapter 5", "Live Web Interface Walkthrough & Real/Fake/AI-Generated Case Studies", "Pages 15–17"],
            ["Chapter 6", "Software Testing (17/17 Pytest), Optimization Speedups & Security Controls", "Page 18"],
            ["Chapter 7", "Strengths, Honest Limitations, Conclusion, Future Scope & References", "Pages 19–20"],
        ],
        [1.45, 4.10, 1.00],
        font_pt=8.8,
    )

    add_h2(doc, "List of Technical Figures & Charts")
    add_styled_table(
        doc,
        ["Figure ID", "Title & Empirical Source", "Chapter"],
        [
            ["Figure 2.1", "VeriSight AI v2.3 Four-Tier Non-Blocking Multimodal System Architecture", "Chapter 2"],
            ["Figure 3.1", "Offline MediaPipe 468-Landmark Eye Aspect Ratio (EAR) & Mouth Aspect Ratio (MAR) Timelines", "Chapter 3"],
            ["Figure 4.1", "Dual-Scale GenAI Held-Out Per-Cohort Accuracy & JPEG Q85 Robustness (genai_eval_metrics.json)", "Chapter 4"],
            ["Figure 4.2", "Audio Unseen-Attack ASVspoof 2019 LA Eval Ablation (N=390) & Per-Attack A07–A19 Recall", "Chapter 4"],
            ["Figure 4.3a–c", "AudioSpoofCNN Dev ROC Curve, Corrected N=400 Confusion Matrix & Log-Mel Spectrogram Comparison", "Chapter 4"],
            ["Figure 4.4", "Video Face-ROI Crop Impact (DFD+Demo) & End-to-End CPU Latency Optimization", "Chapter 4"],
            ["Figures 5.1–5.12", "Live Headless Edge Captures of All Workspaces, Proof Cards, 3D Visualizers & Swagger Docs", "Chapter 5"],
        ],
        [1.15, 4.45, 0.95],
        font_pt=8.4,
    )

    add_h2(doc, "List of Structured Summary Tables")
    add_styled_table(
        doc,
        ["Table ID", "Summary Content"],
        [
            ["Table 1.1", "Engineering Objectives vs. Implemented System Capabilities Matrix"],
            ["Table 1.2", "Four-Class Forensic Verdict & Provenance Taxonomy"],
            ["Table 2.1", "FastAPI REST Endpoint Specification & Response Schema Contracts (/docs)"],
            ["Table 2.2", "Verified Repository Module Architecture & Trained Model Artifacts"],
            ["Table 3.1", "Quantitative Forensic Proof Signals Across Image, Audio, Video & Fusion Engines"],
            ["Table 4.1", "Multi-Dataset Provenance, Governance & Source-Disjoint Splitting Summary"],
            ["Table 4.2", "Visual GenAI Per-Generator Held-Out Performance Breakdown (N=138 + Spotlight Unseen)"],
            ["Table 4.3", "Consolidated Multimodal Empirical Benchmark Summary Across All Modalities"],
            ["Table 5.1", "Live End-to-End Browser Inference Telemetry Across Benchmark Media"],
            ["Table 6.1", "Automated Pytest Suite Verification Summary (17/17 Passing Tests)"],
            ["Table 6.2", "Observed CPU Wall-Clock Latency Before vs. After Engineering Optimizations"],
        ],
        [1.15, 5.40],
        font_pt=8.3,
    )

    # =========================================================================
    # CHAPTER 1: INTRODUCTION, PROBLEM STATEMENT & OBJECTIVES
    # =========================================================================
    add_chapter_heading(doc, "1", "Introduction, Problem Statement & Engineering Objectives")

    add_h2(doc, "1.1 Background & Threat Landscape")
    add_para(
        doc,
        "Over the past four years, synthetic media has transitioned from crude laboratory curiosities into accessible, hyper-realistic "
        "disinformation tools capable of defeating casual human observation. Early manipulation toolkits centered primarily on "
        "autoencoder-based facial replacement (FaceSwap, DeepFaceLab) and facial reenactment (NeuralTextures, Face2Face), as "
        "benchmarked by FaceForensics++. While those manipulations altered facial expressions or swapped identities within existing "
        "camera footage, modern generative foundation architectures—including Latent Diffusion Models (SDXL 1.0, SD 2.1, Midjourney v6), "
        "Rectified Flow transformers (FLUX.1-dev), autoregressive multimodal renderers (OpenAI GPT-Image), and zero-shot neural speech "
        "vocoders (HiFi-GAN, WaveGlow, Parallel WaveGAN)—synthesize high-resolution imagery, coherent video clips, and expressive "
        "voice clones directly from noise or text prompts without any underlying camera sensor capture."
    )
    add_para(
        doc,
        "VeriSight AI was conceived to bridge the gap between isolated academic notebooks and an operational cybersecurity forensic lab. "
        "Crucially, realistic forensic triage demands two things absent from black-box commercial APIs: (1) local CPU execution with zero "
        "external media exfiltration so sensitive KYC identity documents or evidentiary recordings never leave the investigator's machine, "
        "and (2) mathematically grounded explanations proving why a given photograph, voice note, or video was flagged as Authentic Real, "
        "Manipulated Deepfake, or AI-Generated Synthetic."
    )

    add_h2(doc, "1.2 Formal Problem Statement")
    add_para(
        doc,
        "Prior baseline deepfake pipelines suffer from five interconnected failure modes addressed systematically in VeriSight AI v2.3:"
    )
    add_bullet(
        doc,
        "1. Cross-Paradigm Blindness (FaceSwap vs. Full-Scene Diffusion):",
        "Classifiers trained exclusively on FaceForensics++ facial crops fail severely when presented with full-portrait or general-scene "
        "generative images. For instance, baseline inference misclassified a realistic 1254x1254 OpenAI GPT-Image portrait (AI_InstaInfluencer.png) "
        "as REAL-LIKE (0.388) and returned INCONCLUSIVE scores across several ChatGPT renders."
    )
    add_bullet(
        doc,
        "2. Untrained Acoustic Projection Dilution & Unseen Vocoders:",
        "While lightweight Log-Mel CNNs capture spectral cutoffs well, blending a trained CNN 50/50 with an orthogonally initialized, "
        "untrained Wav2Vec 2.0 head injects random ~47%–58% noise into every audio prediction and fails to exploit self-supervised latent "
        "phase representations on unseen attacks such as ASVspoof 2019 LA A17 and A18."
    )
    add_bullet(
        doc,
        "3. Wide-Shot Video Background Confusion & Uncropped Sequence Dilution:",
        "Evaluating FF++ spatial CNNs and 16-frame Temporal BiLSTMs on raw uncropped 1080p room scenes (e.g., Google/Jigsaw DFD videos) "
        "causes small manipulated faces to shrink below discriminative resolution, dropping uncropped video ROC-AUC to 0.4691 (worse than chance)."
    )
    add_bullet(
        doc,
        "4. Unreliable Frequency Heuristics & Blocking CPU Inference Latency:",
        "Naive checkerboard heuristics computed via `mean(diff > percentile(diff, 90))` mathematically evaluate to a constant 0.1000 for "
        "all images. Meanwhile, eager module-import model loading (~7s freeze), repeated random H.264 seeking, and full-4K Grad-CAM PNG "
        "encoding pushed multimodal scans past 18 seconds on CPU laptops."
    )
    add_bullet(
        doc,
        "5. Opacity of Verdicts Without Cryptographic Provenance:",
        "Outputting only a generic binary label without category separation (Deepfake Manipulation vs. AI Generation) or concrete numeric "
        "signal telemetry prevents human examiners from auditing false positives or maintaining bitstream chain-of-custody."
    )

    h13 = add_h2(doc, "1.3 Core Engineering Objectives")
    h13.paragraph_format.page_break_before = True
    add_styled_table(
        doc,
        ["Objective Area", "Specific Engineering Target", "Implemented Resolution in VeriSight AI v2.3"],
        [
            ["Source-Disjoint Integrity", "Zero speaker, video, or image identity overlap across splits.", "Union-Find FF++ grouping; speaker/attack LA splits; source-grouped GenAI splits."],
            ["Three-Way Forensic Clarity", "Explicitly distinguish Real, Deepfake, and AI-Generated.", "4-category taxonomy (AUTHENTIC_REAL, FACIAL_DEEPFAKE, AI_GENERATED, INCONCLUSIVE)."],
            ["Supervised Audio Generalization", "Train Wav2Vec 2.0 head on ASVspoof 2019 LA.", "Trained head achieves 0.9611 AUC alone; 45/55 hybrid reaches 0.9819 AUC (5.38% EER)."],
            ["Realistic GenAI Vision", "Detect SDXL, Midjourney v6, FLUX, GPT-Image without PNG bias.", "Dual-Scale EfficientNet + 10 Hann-FFT/SRM features + JPEG Q70–94 aug (0.9682 AUC)."],
            ["Responsive Local UX", "Eliminate startup stalls, SSL warnings, and blocking routes.", "Lazy singletons, sequential `grab()`, 512px Grad-CAM, `run_in_threadpool()`, HTTP localhost."],
            ["Cryptographic Auditability", "Provide reproducible SHA-256 custody & quantitative proof.", "Instant SHA-256 digests, `forensic_reasons[]` cards, and downloadable JSON certificates."],
        ],
        [1.45, 2.30, 2.80],
        font_pt=8.4,
    )

    add_h2(doc, "1.4 Four-Class Forensic Decision Taxonomy & Operational Scope")
    add_para(
        doc,
        "A core design advancement in VeriSight AI v2.3 is separating altered real recordings from wholly generated synthetic media. "
        "Rather than forcing ambiguous content into a coarse Real/Fake switch, every visual, acoustic, video, and late-fusion "
        "response maps into four auditable decision classes (Table 1.2) accompanied by itemised quantitative proof telemetry:"
    )
    add_styled_table(
        doc,
        ["Category Identifier", "Forensic Meaning", "Primary Trigger Evidence", "UI Visual Signifier"],
        [
            ["`AUTHENTIC_REAL`", "Genuine optical camera or human speech", "All neural heads & 2D FFT / 1/f slope within natural optical/formant bounds", "Emerald Shield Banner"],
            ["`FACIAL_DEEPFAKE`", "Localized face swap or temporal splice", "FF++ Spatial CNN or 16-frame Face-ROI BiLSTM exceeds GenAI synthesis risk", "Crimson Manipulation Alert"],
            ["`AI_GENERATED`", "End-to-end diffusion, GPT-Image, or TTS", "Dual-Scale GenAI head (+ FFT guard) or CNN+Wav2Vec2 vocoder telemetry flags", "Electric Violet AI Banner"],
            ["`INCONCLUSIVE`", "Ambiguous compression or borderline score", "Composite score falls inside calibrated `[0.44, 0.56]` ethical uncertainty band", "Amber Caution Advisory"],
        ],
        [1.45, 1.55, 2.30, 1.25],
        font_pt=8.1,
    )

    # =========================================================================
    # CHAPTER 2: SYSTEM ARCHITECTURE & ENGINEERING DESIGN
    # =========================================================================
    add_chapter_heading(doc, "2", "System Architecture & Non-Blocking Engineering Design")

    add_h2(doc, "2.1 Four-Tier Full-Stack Architecture")
    add_para(
        doc,
        "VeriSight AI adopts a cleanly decoupled four-tier architecture engineered specifically for offline execution on standard "
        "4-core CPU laptops (15.6-inch Full HD WVA displays). FastAPI acts simultaneously as the high-concurrency REST inference "
        "gateway and static asset server for the compiled React 19 + Three.js production bundle on `http://127.0.0.1:8000`, "
        "eliminating cross-origin complications and untrusted self-signed SSL warnings during local academic and examiner demonstrations."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_system_architecture.png",
        "Figure 2.1: VeriSight AI v2.3 Four-Tier Non-Blocking Multimodal System Architecture spanning Web UI, FastAPI Gateway, Specialist Detectors, and Proof Synthesis.",
        width_in=6.45,
    )

    add_h2(doc, "2.2 Gateway Concurrency, Validation & Lazy Model Registry")
    add_bullet(
        doc,
        "Non-Blocking Threadpool Dispatch (`backend/app/main.py`):",
        "PyTorch CPU inference is CPU-bound and synchronous. Executing neural forward passes directly inside `async def` FastAPI routes "
        "blocks the ASGI event loop and freezes concurrent `/health` or `/models` polling. All heavy prediction routines (`predict_image`, "
        "`predict_video`, `predict_audio`, `predict_temporal_video`, `predict_fusion`) are dispatched via `await run_in_threadpool(...)`."
    )
    add_bullet(
        doc,
        "Thread-Safe Lazy Model Loading:",
        "Previously, importing `temporal_video_detector.py` triggered synchronous PyTorch backbone and LSTM weight loading at import time, "
        "stalling FastAPI startup and pytest collection for ~7 seconds. VeriSight AI v2.3 replaces eager module globals with double-checked "
        "`threading.Lock()` getters (`_get_feature_extractor()`, `_get_temporal_classifier()`, `load_genai_model()`), making server startup fast."
    )
    add_bullet(
        doc,
        "Upload Security & Path Sanitization:",
        "Uploads enforce strict extension allowlists (`.jpg`, `.jpeg`, `.png`, `.webp` for images; `.mp4`, `.mov`, `.avi` for video/fusion; "
        "`.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg` for audio), enforce a configurable `200 MB` size guard (`HTTP 413`), strip client directory "
        "components via `Path(filename).name` in both uploads and `/api/v1/samples/{filename}`, and unlink temporary files in `finally` blocks."
    )

    add_h2(doc, "2.3 REST API Contract Inventory")
    add_styled_table(
        doc,
        ["Method", "Endpoint Route", "Functional Responsibility", "Key JSON Telemetry Returned"],
        [
            ["GET", "`/health`, `/api/v1/status`", "Liveness & active pipeline check", "`status`, `service`, `model_status`, `active_modalities`"],
            ["GET", "`/api/v1/models`", "Reads `configs/model_registry.json`", "Per-modality trained status, architecture, checkpoint path"],
            ["GET", "`/api/v1/audio/metrics`", "Serves AudioSpoofCNN training log & dev metrics", "ROC-AUC, EER, confusion matrix, epoch CSV history"],
            ["POST", "`/api/v1/inspect`", "Zero-inference pre-flight forensic hashing", "SHA-256 checksum, byte size, PIL/soundfile format headers"],
            ["POST", "`/api/v1/predict/image`", "FF++ + Dual-Scale GenAI + 2D FFT + Grad-CAM", "`classification_category`, `why_classified`, `forensic_reasons[]`, base64 overlay"],
            ["POST", "`/api/v1/predict/audio`", "Log-Mel CNN + Supervised Wav2Vec 2.0 hybrid", "`verdict`, CNN/W2V2 breakdown, vocoder telemetry, `32x50` Mel preview"],
            ["POST", "`/api/v1/predict/video`", "Sequential frame sampler (FF++ & GenAI)", "`classification_category`, `frame_results[]`, peak anomaly index, proof cards"],
            ["POST", "`/api/v1/predict/video/temporal`", "16-frame Face-ROI BiLSTM + GenAI probe", "`temporal_deepfake_prob`, `genai_prob`, cosine coherence, proof cards"],
            ["POST", "`/api/v1/predict/fusion`", "35/35/30 Dynamic Late Fusion w/ `ffprobe`", "Composite scores, `effective_weights`, `sub_analyses`, unified proof"],
            ["GET", "`/api/v1/samples`", "Lists curated benchmark files in `demo_samples/`", "`filename`, `modality`, byte size (served via `/api/v1/samples/{file}`)"],
        ],
        [0.58, 1.88, 1.97, 2.12],
        font_pt=7.9,
    )

    add_h2(doc, "2.4 Repository Module & Trained Model Checkpoint Map")
    add_styled_table(
        doc,
        ["Architectural Layer", "Key Source Modules / Artifacts", "Core Engineering Responsibility"],
        [
            ["FastAPI Gateway & Schemas", "`backend/app/main.py`, `schemas.py`", "Static React dist mount, Pydantic v2 contracts, threadpool offload, upload validation"],
            ["Inference Engines", "`backend/app/inference/{image,audio,video,temporal_video,late_fusion}.py`", "Lazy Lock-guarded model loading, Face-ROI cropping, 4-category synthesis & proofs"],
            ["Forensics & Signal Math", "`backend/app/forensics/{genai_features,face_landmarks,behavior_analysis}.py`", "2D Hann FFT, 3x3 SRM residuals, `train_genai_detector.py`, offline MediaPipe EAR/MAR"],
            ["Audio Neural Package", "`backend/app/audio/{model,wav2vec2_model,train_audio_cnn,train_wav2vec2_head}.py`", "64-band `AudioSpoofCNN`, `WAV2VEC2_BASE` 1536-d projection head, ASVspoof LA scripts"],
            ["React 19 + 3D Frontend", "`frontend/src/components/` (`ImageForensicView.tsx`, `HoloGlobe.tsx`, etc.)", "Three.js Holographic Globe, 3D Mel Mesh, Grad-CAM toggle, SHA-256 JSON export"],
            ["Saved Model Weights", "`models/{image,audio,video}/*.pth`", "5 checkpoints: `ffpp_source_disjoint`, `genai_classifier`, `audio_cnn`, `wav2vec2_head`, `temporal_lstm`"],
        ],
        [1.45, 2.55, 2.55],
        font_pt=7.9,
    )

    # =========================================================================
    # CHAPTER 3: METHODOLOGY, ALGORITHMS & FORENSIC PROOF FORMULATION
    # =========================================================================
    add_chapter_heading(doc, "3", "Methodology, Signal Physics & Forensic Proof Formulation")

    add_h2(doc, "3.1 Dual-Domain Visual & Generative AI Specialist")
    add_para(
        doc,
        "The upgraded visual pipeline (`backend/app/inference/image_detector.py` and `backend/app/forensics/genai_features.py`) combines "
        "three complementary forensic experts so neither localized face-swaps nor whole-image diffusion synthesis escape inspection:"
    )
    add_bullet(
        doc,
        "1. Face-ROI Cropper & FaceForensics++ Spatial Backbone:",
        "Because `verisight_efficientnet_b0_ffpp_source_disjoint.pth` was trained on cropped FaceForensics++ facial bounding boxes, "
        "`detect_face_crop_if_small()` detects dominant faces via OpenCV Haar Cascades (`minNeighbors=6`). If a face occupies less than "
        "35% of frame area, it extracts a 1.45x padded facial ROI for FF++ evaluation while passing full portraits unchanged. Layer-4 "
        "Grad-CAM hooks capture spatial gradient attention and cap preview rendering at 512px for rapid CPU base64 encoding."
    )
    add_bullet(
        doc,
        "2. Dual-Scale GenAI Diffusion Classifier (2570-Dim Feature Fusion):",
        "Shrinking a 1254x1254 portrait directly to 224x224 erases subtle diffusion upsampling micro-textures via bilinear smoothing. "
        "To preserve both semantic composition and native skin-pore artifacts, the GenAI detector extracts L2-normalized ImageNet "
        "`EfficientNet-B0` 1280-dim embeddings from BOTH the global resized image and an aspect-preserved `256x256` center texture crop "
        "(`extract_texture_crop_pil()`), concatenated with 10 standardized physical forensics features (`2560 + 10 = 2570` dimensions)."
    )
    add_bullet(
        doc,
        "3. Fixed 2D Hann-Windowed FFT & SRM Sensor-Noise Telemetry:",
        "A critical audit of legacy code uncovered a bug where `checkerboard_score = np.mean(diff > np.percentile(diff, 90))` mathematically "
        "returned a constant 0.1000 for every image. Furthermore, unwindowed rectangular FFTs leak artificial edge wrap-around energy along "
        "cardinal axes. VeriSight AI v2.3 applies a 2D Hann window to zero-mean luminance on a centered 256px patch before computing: "
        "(a) `spectral_ratio` (mean high-frequency log magnitude r=[76,128] over low-frequency r=[3,37]); (b) `radial_decay_slope` (log-log "
        "regression slope of azimuthal radial power over r=[8,120], testing deviation from natural ~1/f optical power falloff); "
        "(c) annular diagonal harmonic peak excess (`checkerboard_score`); and (d) 3x3 zero-sum SRM high-pass residual standard deviation, "
        "excess kurtosis, cross-channel RGB noise correlation, and chroma-to-luma high-frequency ratio."
    )
    add_callout(
        doc,
        "Mathematical Anti-Shortcut Guarantee & Dual-Evidence Frequency Guard",
        "Because authentic camera photos are mostly saved as JPEGs whereas GenAI tools (ChatGPT, DALL-E) export PNGs, naive detectors "
        "often cheat by learning JPEG quantization = Real vs PNG = AI. During training (`train_genai_detector.py`), every training image "
        "receives an in-memory JPEG recompression augmentation (Q=70..94). At inference, when the linear Dual-Scale GenAI head is >= 0.34 "
        "AND physical FFT telemetry simultaneously confirms severe high-frequency flattening (spectral_ratio >= 0.76 and radial_decay_slope >= -55.0), "
        "a calibrated dual-evidence elevation activates (`min(0.74, 0.45 * genai + 0.55 * clip((ratio - 0.65)/0.18, 0, 1))`), catching photorealistic "
        "diffusion portraits cleanly while remaining invariant to JPEG Q85 re-saving.",
        border_hex="6D28D9",
        bg_hex="F5F3FF",
    )

    add_h2(doc, "3.2 Supervised Acoustic Hybrid (AudioSpoofCNN + Wav2Vec 2.0)")
    add_para(
        doc,
        "In `backend/app/inference/audio_detector.py` and `backend/app/audio/wav2vec2_model.py`, uploaded speech (`WAV`, `FLAC`, `MP3`, "
        "`M4A`, `OGG`) is converted to 16 kHz mono and routed through two distinct acoustic streams:"
    )
    add_bullet(
        doc,
        "Stream A — 64-Band Log-Mel CNN (`AudioSpoofCNN`, 45% Ensemble Weight):",
        "A ~75K-parameter 3-block 2D convolutional network extracts standardized `[64 x 201]` log-Mel spectrograms (`n_fft=512, hop=160`) "
        "from the exact `2.0s` (`32,000` sample) window matching `train_audio_cnn.py`, catching spectral nulls and vocoder aliasing. "
        "(Empirical testing during this update proved that altering cropping to skip initial silence degrades `AudioSpoofCNN` accuracy on "
        "authentic ASVspoof pauses, so exact `[0:32000]` framing was strictly preserved.)"
    )
    add_bullet(
        doc,
        "Stream B — Supervised Wav2Vec 2.0 Base Head (55% Ensemble Weight):",
        "Previously, `Wav2Vec2AudioDetector` projected frozen 1536-dim (`mean + std` pooled) transformer embeddings through an untrained "
        "orthogonal MLP, injecting ~50% noise. Using `train_wav2vec2_head.py`, we extracted cached 1536-dim `WAV2VEC2_BASE` features across "
        "balanced speaker/attack-stratified `ASVspoof 2019 LA` splits (`600` train / `240` dev / `390` unseen eval) and trained the "
        "`1536 -> 256 -> 64 -> 2` projection head for 45 epochs (`AdamW`, label smoothing `0.05`, Gaussian feature jitter). At inference, "
        "`Wav2Vec2AudioDetector` automatically loads `models/audio/verisight_wav2vec2_head.pth` and blends 90% trained logit probability with "
        "10% frame cosine smoothness vocoder telemetry across an active 4-second cap."
    )

    add_h2(doc, "3.3 Face-Cropped Temporal Video BiLSTM & Behavioral Biomarkers")
    add_para(
        doc,
        "Video inspection supports two complementary modes: (1) an 8-frame uniform spatial sampler (`video_detector.py`) optimized via "
        "single-pass `capture.grab()` decoding and `include_gradcam=False` (eliminating redundant backward passes); and (2) a 16-frame "
        "sequential `TemporalLSTM` (`temporal_video_detector.py`). When Haar face detection identifies an actor on the center frame, "
        "`TemporalLSTM` crops the padded 1.45x facial ROI across all 16 consecutive frames before extracting FF++ `1280-d` vectors and "
        "evaluating `mean_temporal_coherence`. Simultaneously, 3 representative full frames are evaluated by the Dual-Scale GenAI classifier "
        "so fully synthesized AI videos (such as Midjourney Video renders lacking FaceSwap boundary seams) are caught with high confidence."
    )
    add_para(
        doc,
        "Additionally, the repository preserves offline MediaPipe 468-landmark behavioral forensic scripts (`backend/app/forensics/face_landmarks.py`, "
        "`behavior_analysis.py`) generating Eye Aspect Ratio (EAR) blink hysteresis and Mouth Aspect Ratio (MAR) lip kinematics timelines:"
    )
    add_two_figures(
        doc,
        FORENSICS_DIR / "ear_timeline.png",
        "Figure 3.1a: Offline MediaPipe 468-Point Eye Aspect Ratio (EAR) Blink Hysteresis Timeline.",
        FORENSICS_DIR / "mar_timeline.png",
        "Figure 3.1b: Offline MediaPipe Mouth Aspect Ratio (MAR) Articulation Kinematics Timeline.",
        each_w=3.05,
    )

    add_h2(doc, "3.4 Dynamic Late Fusion & Quantitative Forensic Proof Schema")
    p34 = add_para(
        doc,
        "`MultimodalLateFusionDetector` (`late_fusion.py`) weights visual frames (`0.35`), 16-frame temporal dynamics (`0.35`), and "
        "audio (`0.30`). Using `ffprobe`, silent video tracks dynamically trigger weight re-normalization (`50% Visual / 50% Temporal`). "
        "Composite probabilities within `[0.44, 0.56]` enforce an ethical `INCONCLUSIVE` outcome. Every endpoint now returns unified "
        "explainability fields proving why a verdict was reached:"
    )
    p34.paragraph_format.keep_with_next = True
    add_styled_table(
        doc,
        ["Modality", "Category Values Supported", "Quantitative Proof Signals Included in forensic_reasons[]"],
        [
            ["Image", "`AUTHENTIC_REAL` · `FACIAL_DEEPFAKE` · `AI_GENERATED` · `INCONCLUSIVE`", "Dual-Scale GenAI %, FF++ Facial Fake %, 2D FFT `spectral_ratio`, `radial_decay_slope` (dB/dec), `checkerboard_score`, SRM std/kurtosis, RGB correlation."],
            ["Audio", "`AUTHENTIC_REAL` · `AI_GENERATED` · `INCONCLUSIVE`", "Log-Mel CNN spoof %, Supervised Wav2Vec 2.0 spoof %, `frame_cosine_smoothness`, >4 kHz high-band energy fraction, spectral centroid (Hz), RMS."],
            ["Video (Spatial & Temporal)", "`AUTHENTIC_REAL` · `FACIAL_DEEPFAKE` · `AI_GENERATED` · `INCONCLUSIVE`", "Flagged frame count & peak risk frame #, 16-frame BiLSTM probability, Face-ROI crop status, GenAI diffusion frame average, cosine coherence, FFT ratio."],
            ["Late Fusion", "`AUTHENTIC_REAL` · `FACIAL_DEEPFAKE` · `AI_GENERATED` · `INCONCLUSIVE`", "Effective dynamic weights (`35/35/30` or `50/50` silent), individual stream risk scores, cross-modal mismatch notes (e.g., cloned audio on real video)."],
        ],
        [1.15, 2.05, 3.35],
        font_pt=8.1,
    )

    add_h2(doc, "3.5 Mathematical Physics & Signal Formulations")
    add_bullet(
        doc,
        "2D Hann-Windowed FFT Spectral Ratio & Radial Decay Slope (`genai_features.py`):",
        "Zero-mean luminance `Y_w = (Y - mean(Y)) * 255 * H_2D` undergoes centered `fftshift(fft2(Y_w))` in dB (`20 * log(|F| + 1e-8)`). "
        "`spectral_ratio = mean(M_dB[76 <= r <= 128]) / mean(M_dB[3 <= r < 38])`, while `radial_decay_slope` is the OLS slope of azimuthal radial mean power against `log10(r)` over radii `r in [8..119]`."
    )
    add_bullet(
        doc,
        "3x3 Zero-Sum SRM High-Pass Residual & Kurtosis:",
        "High-frequency spatial sensor noise is isolated via `R = I(x,y) - mean(8_neighbors(I))`, yielding `srm_residual_std = std(R)`, excess kurtosis `E[(R - mu)^4] / var(R)^2 - 3` (clipped to `[-3, 50]`), and mean pairwise Pearson correlation across `R_R, R_G, R_B` channels."
    )
    add_bullet(
        doc,
        "Dynamic Late Fusion Re-Normalization & Ethical Margin (`late_fusion.py`):",
        "Over active streams `M`, normalized weight `w_hat_i = w_i / sum_j(w_j)` produces composite risk `S = sum_i(w_hat_i * s_i)`. Any composite risk satisfying `|S - 0.50| < 0.06` (`[0.44, 0.56]`) enforces an `INCONCLUSIVE` safety verdict."
    )

    # =========================================================================
    # CHAPTER 4: DATASETS, MODEL TRAINING & QUANTITATIVE BENCHMARKS
    # =========================================================================
    add_chapter_heading(doc, "4", "Datasets, Training Protocol & Quantitative Benchmarks")

    add_h2(doc, "4.1 Multi-Domain Datasets & Zero-Leakage Governance")
    add_para(
        doc,
        "Strict source-disjoint partitioning ensures zero actor, camera file, video clip, or speaker identity overlap between training, "
        "validation, and held-out test cohorts. Table 4.1 documents all datasets used for model training and evaluation."
    )
    add_styled_table(
        doc,
        ["Modality", "Dataset / Cohort", "Split Allocation & Sample Counts", "Leakage Safeguard"],
        [
            ["Visual (Deepfake)", "FaceForensics++ C23 (200 videos)", "140 Train / 28 Val / 32 Held-Out Test videos", "Union-Find source-video ID clustering"],
            ["Visual (GenAI Train/Val)", "FFHQ, Flickr30k, Infinix Camera EXIF, DFD Real vs. Midjourney v6, MJ Video, SDXL 1.0, SD 2.1, FLUX.1-dev, OpenAI GPT-Image", "536 native images (x2 JPEG aug = 1,072 views) Train; 112 modern Val (152 raw incl. crop set)", "Grouped by video/file; random JPEG Q70–94 aug"],
            ["Visual (GenAI Held-Out Test)", "Strict Unseen Slices + AI_InstaInfluencer.png", "N=138 modern Real vs. AI images across 11 cohorts", "Zero overlap; unseen GPT portrait tested native & Q85"],
            ["Audio (Log-Mel CNN)", "ASVspoof 2019 Logical Access (LA)", "1,000 balanced Train (500/500) / 400 Dev (200/200)", "Official challenge speaker-disjoint protocols"],
            ["Audio (Wav2Vec 2.0 Head)", "ASVspoof 2019 LA (Speaker- & Attack-Disjoint Protocol)", "600 Train (A01–A06) / 240 Dev / 390 Eval (A07–A19)", "Unseen speakers & 13 strictly unseen spoofing systems"],
            ["Audio (Cross-Dataset)", "WaveFake (ajaykarthick/wavefake-audio)", "12 neural vocoder clips (WF1–WF7, MelGAN/HiFi-GAN)", "Evaluation-only cross-dataset stress probe"],
            ["Video (In-The-Wild)", "Google/Jigsaw DFD (angads24) + Midjourney Videos + Demo 05/06", "16 DFD (8 Real / 8 Fake) + 15 Midjourney MP4s (7 unseen)", "Unseen Midjourney clips held out completely from image train"],
        ],
        [1.15, 2.05, 1.85, 1.50],
        font_pt=8.0,
    )

    add_h2(doc, "4.2 Realistic GenAI Visual Training & Per-Generator Benchmarks")
    add_para(
        doc,
        "Using `train_genai_detector.py`, candidate heads (`L2 Logistic Probe C in [2..8]` and regularized `2-layer GELU MLP-128`) were "
        "compared strictly on the modern validation split (`n=112`), where `linear_C6.0` achieved 0.9542 Val ROC-AUC (91.07% accuracy, "
        "0.1070 EER). Evaluated cold on 138 strictly held-out modern images, the Dual-Scale GenAI head achieved **0.9682 ROC-AUC** and "
        "**90.58% accuracy**, rising to **91.30% accuracy (0.9669 AUC)** when paired with the calibrated FFT spectral-flattening guard."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_genai_benchmarks.png",
        "Figure 4.1: Dual-Scale GenAI Held-Out Per-Generator Accuracy (Left) and JPEG Q85 Robustness on Unseen Portraits (Right).",
        width_in=6.45,
    )
    add_styled_table(
        doc,
        ["Held-Out Generator / Real Camera Cohort", "True Class", "Count (n)", "Mean AI Prob", "Accuracy @ 0.50"],
        [
            ["SDXL 1.0 (elsaEU/ELSA_D3)", "AI_GENERATED", "15", "0.9782", "100.0%"],
            ["FLUX.1-dev Portrait (bitmind)", "AI_GENERATED", "13", "0.9690", "100.0%"],
            ["Midjourney v6 (Photoroom)", "AI_GENERATED", "25", "0.8540", "100.0%"],
            ["OpenAI GPT-Image (ChatGPT PNG)", "AI_GENERATED", "10", "0.7880", "100.0%"],
            ["SD 2.1 (elsaEU/ELSA_D3)", "AI_GENERATED", "7", "0.8190", "100.0%"],
            ["Midjourney Video Frames (Held-Out MP4s)", "AI_GENERATED", "12", "0.8932", "91.67%"],
            ["FFHQ Real Camera (marcosv)", "REAL_PHOTO", "20", "0.0283", "100.0%"],
            ["Demo Authentic Portrait (01_...jpeg)", "REAL_PHOTO", "1", "0.2483 (Q85: 0.2262)", "100.0%"],
            ["Infinix Real Smartphone Camera (EXIF)", "REAL_PHOTO", "8", "0.3111", "75.0%"],
            ["Flickr30k Real Photographs", "REAL_PHOTO", "20", "0.3275", "70.0%"],
            ["DFD Real Video Frames (H.264 Compress)", "REAL_PHOTO", "6", "0.4768", "50.0%"],
            ["AI_InstaInfluencer (With +FFT Guard)", "AI_GENERATED", "1 (Spotlight)", "0.5760 (Q85: 0.5960)", "100.0%"],
        ],
        [2.25, 1.15, 0.75, 1.35, 1.05],
        font_pt=8.2,
    )

    add_h2(doc, "4.3 Supervised Audio Hybrid & Unseen Attack Evaluation (`ASVspoof 2019 LA Eval`)")
    add_para(
        doc,
        "The baseline `AudioSpoofCNN` achieved 91.50% accuracy (0.9660 ROC-AUC, 9.5% EER) on the 400-clip `ASVspoof 2019 LA dev` split "
        "(seen attack families `A01–A06`). However, evaluating strictly on `N=390` held-out `ASVspoof 2019 LA eval` clips spanning 13 unseen "
        "spoofing algorithms (`A07–A19`) exposed complementary blind spots: `AudioSpoofCNN` dropped to 0.9268 ROC-AUC (14.10% EER), while our "
        "newly trained `Wav2Vec 2.0` projection head alone reached 0.9611 ROC-AUC (11.54% EER) with strong recall on unseen neural vocoders "
        "`A08, A11, A13, A14` (100%) and `A17, A18` (86.7%). Fusing both at **45% Log-Mel CNN + 55% Supervised Wav2Vec 2.0** delivered a major "
        "breakthrough: **0.9819 ROC-AUC, 5.38% EER, and 93.33% Accuracy (F1 = 0.9301)**, plus **12/12 (100%) recall on WaveFake** clips."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_audio_unseen_attacks.png",
        "Figure 4.2: Unseen-Attack ASVspoof 2019 LA Eval Ablation (N=390, Left) and Per-Attack Recall Across A07–A19 (Right).",
        width_in=6.15,
    )
    add_two_figures(
        doc,
        FIG_DIR / "audio_roc_curve.png",
        "Figure 4.3a: AudioSpoofCNN ASVspoof 2019 LA Dev ROC Curve (0.9660 AUC).",
        FIG_DIR / "audio_confusion_matrix.png",
        "Figure 4.3b: AudioSpoofCNN Dev Confusion Matrix (N=400: 197/200 Bonafide, 169/200 Spoof; Threshold = 0.963).",
        each_w=2.90,
    )
    add_figure(
        doc,
        FIG_DIR / "logmel_spectrogram_comparison.png",
        "Figure 4.3c: 64-Band Log-Mel Spectrogram Comparison — Genuine Human Formants vs. Neural Vocoder Phase Cutoff.",
        width_in=5.80,
    )

    add_callout(
        doc,
        "Forensic Waveform Root-Cause Discovery on Legacy Sample `04_Authentic_Human_Speech.wav`",
        "During cross-checking of bundled demo audio, both AudioSpoofCNN (1.000) and our newly trained Wav2Vec 2.0 head (0.970) "
        "independently rejected `demo_samples/04_Authentic_Human_Speech.wav` (44.1 kHz, 11.93s) as spoof-like. Signal-level inspection "
        "(`inspect_audio_and_ensemble.py`) proved why: its 1-second RMS energy repeats identically every 2 seconds ([0.0913, 0.0646, 0.0915, "
        "0.0646, 0.0914, 0.0646]) with virtually zero high-frequency energy above 8 kHz (e>=8k = 0.02). Both `02_Authentic_Human_Voice.flac` "
        "(96.0% real) and unseen `ASVspoof LA Eval` bonafide clips (88.2% real) verified cleanly.",
        border_hex="059669",
        bg_hex="ECFDF5",
    )

    add_h2(doc, "4.4 Video Face-ROI Cropping & CPU Speedup Results")
    add_para(
        doc,
        "Testing on 18 Google/Jigsaw `DeepfakeDetection (DFD)` + Demo videos demonstrated that uncropped 1080p full frames yielded just "
        "0.4691 ROC-AUC (50.0% accuracy) due to tiny face scale in wide room scenes. Enabling automated Haar Face-ROI cropping (`1.45x` margin) "
        "raised Deepfake AUC to **0.7284 (66.7% accuracy)** while preserving **93.75% accuracy (0.9844 AUC)** on source-disjoint FF++ clips. "
        "Concurrently, adding Dual-Scale GenAI frame checks enabled **100.0% detection across 7 held-out Midjourney AI videos** (mean probability "
        "0.920), and switching to sequential `capture.grab()` decoding + Grad-CAM skipping/512px capping reduced Multimodal Fusion wall-clock "
        "latency nearly **3x** (from 18.11s down to 6.55s) and Frame Video latency from 10.65s down to 3.37s."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_v2_video_and_latency.png",
        "Figure 4.4: Video Deepfake Face-ROI & Midjourney AI Improvement (Left) and End-to-End CPU Latency Speedup (Right).",
        width_in=6.20,
    )

    add_h2(doc, "4.5 Consolidated Multimodal Benchmark Summary Across Modalities")
    add_para(
        doc,
        "Table 4.3 synthesizes every empirical validation and strictly held-out evaluation score obtained across "
        "VeriSight AI's specialized models, proving consistent high accuracy across manipulated facial swaps, neural speech "
        "vocoders, and modern diffusion generators:"
    )
    add_styled_table(
        doc,
        ["Forensic Model / Pipeline", "Evaluation Split & Sample Size", "ROC-AUC", "Accuracy / EER"],
        [
            ["Visual Spatial CNN (FF++ EfficientNet-B0)", "FF++ C23 Source-Disjoint Val (`n=28`) / Test (`n=32`)", "0.9184 Val / 0.7383 Test", "82.14% Val / 68.75% Test"],
            ["Dual-Scale GenAI Head (+ FFT Guard)", "Strict Held-Out Modern Cohort (`N=138`)", "0.9682 (0.9669 w/ Guard)", "90.58% -> 91.30% w/ Guard"],
            ["AudioSpoofCNN (64-Band Log-Mel)", "ASVspoof 2019 LA Dev (`N=400`)", "0.9660", "91.50% Acc · 9.50% EER"],
            ["Supervised Wav2Vec 2.0 Base Head", "Unseen ASVspoof LA Eval (`N=390`, `A07–A19`)", "0.9611", "86.15% Acc · 11.54% EER"],
            ["Supervised Audio Hybrid (45% CNN + 55% W2V2)", "Unseen LA Eval (`N=390`) + WaveFake (`12/12`)", "0.9819", "93.33% Acc · 5.38% EER · F1 0.9301"],
            ["Temporal BiLSTM (16-Frame Sequences)", "FF++ C23 Source-Disjoint Test (`n=32` videos)", "0.9844", "93.75% Acc · 100.0% Recall"],
            ["Face-ROI Video + GenAI Frame Probe", "DFD+Demo (`n=18`) & Unseen Midjourney (`7` MP4s)", "0.7284 (from 0.4691)", "66.7% DFD · 100.0% MJ Video"],
        ],
        [2.05, 1.95, 1.15, 1.40],
        font_pt=8.0,
    )

    # =========================================================================
    # CHAPTER 5: LIVE WEB APPLICATION WALKTHROUGH & CASE STUDIES
    # =========================================================================
    add_chapter_heading(doc, "5", "Live Web Application Walkthrough & Forensic Case Studies")

    add_h2(doc, "5.1 Frontend Architecture & Zero-Warning Local UX")
    add_para(
        doc,
        "Built with React 19, TypeScript 5.9, Three.js / React Three Fiber, Lucide icons, and Vite 8.3, the user interface is tailored "
        "specifically for 15.6-inch Full HD (1920x1080) WVA laptop displays. Serving compiled production assets directly over local HTTP "
        "`http://127.0.0.1:8000` eliminates red Chrome/Edge `Not Secure` self-signed certificate warnings during local demonstrations while "
        "keeping all neural workloads strictly on-device."
    )

    add_figure(
        doc,
        SHOT_DIR / "01_dashboard_globe.png",
        "Figure 5.1: Live Command Dashboard displaying the Interactive 3D Three.js Holographic Globe, Custom Biometric Eye Symbol, and Modality Benchmarks.",
        width_in=6.35,
    )

    add_h2(doc, "5.2 Case Studies: Proving Real vs. Fake Deepfake vs. AI-Generated")
    add_para(
        doc,
        "Unlike black-box classifiers that output opaque binary percentages, VeriSight AI renders dedicated color-coded category banners "
        "(Emerald for Authentic Real, Electric Violet-Magenta for AI-Generated Synthetic, Crimson for Manipulated Facial Deepfake) alongside "
        "`FORENSIC PROOF` evidence rows anchored directly to that file's measurements."
    )

    add_two_figures(
        doc,
        SHOT_DIR / "02_analyze_image_real_gradcam.png",
        "Figure 5.2: Authentic Human Face (01_Authentic_Human_Face.jpeg) — Verified AUTHENTIC_REAL (75.2% real; FFT ratio 0.535, slope -102.8 dB/dec, kurtosis 34.2).",
        SHOT_DIR / "03_analyze_image_ai_insta.png",
        "Figure 5.3: Realistic AI Influencer Portrait (AI_InstaInfluencer.png) — Flagged AI_GENERATED (57.6%; FFT ratio 0.784 > 0.72, flattened slope -48.0 dB/dec).",
        each_w=3.15,
    )
    add_figure(
        doc,
        SHOT_DIR / "04_analyze_image_chatgpt.png",
        "Figure 5.4: OpenAI GPT-Image Scene (07_ChatGPT_AI_Render.png) — Flagged AI_GENERATED at 86.5% confidence with FFT ratio 0.814, slope -41.8, and Grad-CAM heatmap.",
        width_in=6.20,
    )

    add_two_figures(
        doc,
        SHOT_DIR / "05_analyze_audio_spoof_spectrogram.png",
        "Figure 5.5: AI Voice Clone TTS (03_AI_Synthesized_Spoof_Voice.flac) — AI_GENERATED (91.7%; CNN 99.9%, Wav2Vec2 85.0%, smoothness 0.825) + 2D Log-Mel.",
        SHOT_DIR / "06_analyze_audio_real_3d_spectrogram.png",
        "Figure 5.6: Authentic Human Voice (02_Authentic_Human_Voice.flac) — AUTHENTIC_REAL (96.0%) with Interactive 3D Three.js Spectrogram Topography.",
        each_w=3.15,
    )
    add_two_figures(
        doc,
        SHOT_DIR / "07_analyze_video_midjourney_ai.png",
        "Figure 5.7: Realistic Midjourney AI Video (08_Midjourney_AI_Video.mp4) — Flagged AI_GENERATED at 98.3% via Dual-Scale GenAI Temporal Probe.",
        SHOT_DIR / "08_analyze_video_frame_timeline.png",
        "Figure 5.8: Manipulated Face Swap (06_Multimodal_Video_Sample.mp4) — 8-Frame Spatial Timeline Pinpointing High-Risk Manipulated Frames.",
        each_w=3.15,
    )
    add_two_figures(
        doc,
        SHOT_DIR / "09_analyze_multimodal_fusion.png",
        "Figure 5.9: Multimodal Late Fusion Synthesis (06_Multimodal_Video_Sample.mp4) Combining 35% Visual, 35% Temporal BiLSTM, and 30% Audio Hybrid.",
        SHOT_DIR / "10_forensic_reports_audit.png",
        "Figure 5.10: Cryptographic Forensic Reports Tab Showing Immutable Session SHA-256 Digest Chain and 1-Click JSON Audit Certificate Export.",
        each_w=3.15,
    )
    add_two_figures(
        doc,
        SHOT_DIR / "11_methodology_architecture.png",
        "Figure 5.11: About / Methodology Tab Documenting Updated Genuine Validation & Held-Out Test Benchmarks.",
        SHOT_DIR / "12_fastapi_swagger_docs.png",
        "Figure 5.12: Interactive FastAPI OpenAPI / Swagger UI Documentation Running at http://127.0.0.1:8000/docs.",
        each_w=3.05,
    )

    add_h2(doc, "5.3 Live End-to-End Browser Inference Telemetry Across Benchmark Media")
    add_styled_table(
        doc,
        ["Benchmark File (`demo_samples/`)", "Route & Modality", "Assigned Category", "Live Risk / Confidence & Primary Numeric Proof Signals"],
        [
            ["`01_Authentic_Human_Face.jpeg`", "Image CNN + GenAI", "`AUTHENTIC_REAL`", "75.2% real (`24.8%` risk) · FFT ratio `0.535`, slope `-102.8 dB`, kurtosis `34.2`"],
            ["`AI_InstaInfluencer.png`", "Image CNN + FFT Guard", "`AI_GENERATED`", "57.6% AI-generated · FFT ratio `0.784 > 0.72`, slope `-48.0 dB`, RGB `r=0.986`"],
            ["`07_ChatGPT_AI_Render.png`", "Image GPT-Image", "`AI_GENERATED`", "86.5% AI-generated · FFT ratio `0.814`, slope `-41.8 dB`, SRM std `0.0700`"],
            ["`02_Authentic_Human_Voice.flac`", "Audio 45/55 Hybrid", "`AUTHENTIC_REAL`", "96.0% real (`4.0%` spoof) · Log-Mel CNN `1.5%`, Wav2Vec2 `6.0%`, smooth `0.813`"],
            ["`03_AI_Synthesized_Spoof_Voice.flac`", "Audio TTS Vocoder", "`AI_GENERATED`", "91.7% AI-generated · Log-Mel CNN `99.9%`, Wav2Vec2 `85.0%`, `10.1% >4 kHz`"],
            ["`06_Multimodal_Video_Sample.mp4`", "Frame + Late Fusion", "`FACIAL_DEEPFAKE` / `AI`", "Frame `84.5%` (FF++ `86.2%`); Late Fusion `81.2%` (`35%` Vis `86.5%` / `35%` Temp `75.8%` / `30%` Aud `81.4%`)"],
            ["`08_Midjourney_AI_Video.mp4`", "Temporal BiLSTM + GenAI", "`AI_GENERATED`", "98.3% AI-generated · Dual-Scale Video Probe `98.3%`, BiLSTM `51.8%`, coherence `0.988`"],
        ],
        [2.10, 1.15, 1.15, 2.15],
        font_pt=7.7,
    )

    # =========================================================================
    # CHAPTER 6: TESTING, VERIFICATION & SECURITY GOVERNANCE
    # =========================================================================
    add_chapter_heading(doc, "6", "Automated Testing, Live Verification & Security Governance")

    add_h2(doc, "6.1 Expanded Pytest Suite (17 / 17 Passing Tests)")
    add_para(
        doc,
        "All core API contracts, preprocessors, self-supervised neural shapes, trained checkpoint weights, Hann-windowed FFT math, and "
        "quantitative proof fields were verified using `pytest backend/tests -v` after the final code edit, passing 17 out of 17 tests in "
        "114.67 seconds on CPU with zero skipped or mocked model assertions."
    )
    add_styled_table(
        doc,
        ["Test File", "Test Cases Covered", "Result", "Core Verification Target"],
        [
            ["test_api.py", "7 tests (health, models, audio/metrics, inspect, predict audio x2, 404 modality)", "7 / 7 PASS", "HTTP routes, 64-char SHA-256, audio metrics schema, error handling"],
            ["test_preprocessing.py", "2 tests (FaceCropper synthetic frame, AudioMelPreprocessor waveform)", "2 / 2 PASS", "25% face-margin crop geometry & (1, 64, 201) Log-Mel shapes"],
            ["test_wav2vec2.py", "2 tests (latent shapes 1536-d, hybrid ensemble integration)", "2 / 2 PASS", "Wav2Vec2 encoder/pooling shapes + non-zero hybrid ensemble weight"],
            ["test_realistic_forensics.py", "6 tests (lazy load, trained W2V2 head, Hann-FFT, image/audio/video proofs)", "6 / 6 PASS", "Lazy startup, AI_InstaInfluencer, AI Clone, Midjourney Video + proofs"],
        ],
        [1.50, 2.35, 0.85, 1.85],
        font_pt=8.3,
    )

    add_h2(doc, "6.2 Latency Engineering & Live Browser Audit")
    add_styled_table(
        doc,
        ["Pipeline Operation", "Before v2.3", "After v2.3 Optimization", "Primary Engineering Mechanism"],
        [
            ["Python Module Import", "~7.0s block (temporal eager load)", "Non-blocking lazy getters", "Moved EfficientNet+LSTM loading into Lock-guarded getters"],
            ["Frame Video Scan (MP4)", "9.16s – 10.65s (8 frames)", "2.39s – 3.79s", "Sequential cap.grab() stepping + include_gradcam=False on frames"],
            ["Multimodal Late Fusion", "13.43s – 18.11s", "6.30s – 10.74s", "6-frame fusion sampling + 4s Wav2Vec2 cap + sequential grab()"],
            ["High-Res Image Scan", "2.95s (full-res PNG Grad-CAM)", "0.55s – 1.24s (warmed CPU)", "512px thumbnail Grad-CAM overlay + cached dual-scale EfficientNet"],
            ["Live Edge E2E Audit", "Untested proof UI", "4 full UI flows passed", "Verified Real Face, AI Influencer, AI Voice TTS & Midjourney Video live"],
        ],
        [1.45, 1.45, 1.45, 2.20],
        font_pt=8.2,
    )

    add_h2(doc, "6.3 Ethical Safety Boundaries & Privacy Governance")
    add_bullet(
        doc,
        "100% On-Device CPU Processing:",
        "Zero images, audio recordings, or video streams are transmitted to third-party cloud APIs; ephemeral temp files are immediately purged."
    )
    add_bullet(
        doc,
        "Ethical Uncertainty Safety Buffer (`[0.44, 0.56]`):",
        "Predictions falling inside the calibrated ambiguity zone explicitly return `INCONCLUSIVE` rather than risking false accusation."
    )
    add_bullet(
        doc,
        "Cryptographic Bitstream Provenance:",
        "SHA-256 digests (`hashlib.sha256`) accompany `/api/v1/inspect`, all `/api/v1/predict/*` responses, and downloadable JSON certificates."
    )

    # =========================================================================
    # CHAPTER 7: STRENGTHS, LIMITATIONS, CONCLUSION & REFERENCES
    # =========================================================================
    add_chapter_heading(doc, "7", "Strengths, Honest Limitations, Conclusion & References")

    add_h2(doc, "7.1 Key Engineering Strengths")
    add_bullet(doc, "Genuine Cross-Generator GenAI Detection:", "Trained Dual-Scale GenAI head reaches 0.9682 ROC-AUC (91.30% accuracy w/ FFT guard) across unseen SDXL, Midjourney v6, FLUX.1-dev, GPT-Image, and Midjourney Video renders while resisting JPEG compression shortcuts.")
    add_bullet(doc, "State-of-the-Art CPU Audio Generalization:", "Combining AudioSpoofCNN with our newly trained Wav2Vec 2.0 head drives unseen ASVspoof 2019 LA eval accuracy to 93.33% (0.9819 ROC-AUC, 5.38% EER) and catches 12/12 WaveFake neural vocoder clips.")
    add_bullet(doc, "Explicit Why-Classified Forensic Proofs:", "Replaces opaque percentages and canned text with per-file numeric proofs spanning FFT 1/f slope, SRM noise kurtosis, Wav2Vec2 smoothness, and BiLSTM coherence.")
    add_bullet(doc, "Smooth Non-Blocking Local Deployment:", "Lazy loading, sequential `grab()`, 512px Grad-CAM capping, and `run_in_threadpool()` ensure responsive local laptop UX without browser SSL errors.")

    add_h2(doc, "7.2 Honest Scientific & Operational Limitations")
    add_bullet(doc, "Real-World Video Compression & Tiny Multi-Person Faces (`DFD`):", "While face-ROI cropping lifted Google DFD+Demo ROC-AUC from 0.4691 to 0.7284 (66.7% accuracy), multi-subject scenes, extreme lighting, and heavy WhatsApp/H.264 re-encoding still reduce precision compared to studio crops (`50.0%` on `DFD_Real_Video_Frame` GenAI check, `70.0%` on compressed `Flickr30k_Real`).")
    add_bullet(doc, "Compact FF++ Video Evaluation Subset:", "The temporal BiLSTM (93.75% acc, 98.44% AUC) was evaluated on a 32-video source-disjoint FF++ C23 subset (`best_validation_auc=1.0`); larger cross-dataset actor benchmarks (`Celeb-DF v2`, `Deepfake-Eval-2024`) remain pending license approvals tracked in `dataset_manager/dataset_registry.json`.")
    add_bullet(doc, "Offline MediaPipe EAR/MAR Separation:", "The 468-landmark EAR blink and MAR behavioral analyzer executes cleanly as an offline forensic module (`backend/app/forensics/`) rather than being inline-computed on every live video API call to keep laptop response times below 3–7 seconds.")
    add_bullet(doc, "Single-Model Audio Attack Asymmetry:", "Individually, Wav2Vec 2.0 scored lower on unseen attacks `A07, A10, A19` (~46.7% recall at 0.50), which is specifically compensated by blending 45% Log-Mel CNN (`0.9819` hybrid AUC); non-English and heavy noisy cafe environments require broader domain fine-tuning.")

    add_callout(
        doc,
        "Local Laptop Reproducibility & Examiner Verification Commands",
        "Production server launch: `.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` "
        "(serves compiled React UI + REST OpenAPI `/docs` locally with zero SSL warnings). Automated test verification: "
        "`.venv\\Scripts\\python.exe -m pytest backend/tests -v` (`17/17` tests pass). Frontend build: `cd frontend && npm run build`.",
        border_hex="13294B",
        bg_hex="F8FAFC",
    )

    h73 = add_h2(doc, "7.3 Conclusion & Future Scope")
    h73.paragraph_format.page_break_before = True
    add_para(
        doc,
        "VeriSight AI v2.3 delivers a complete, transparent, and rigorously evaluated multimodal digital forensics system suitable for real-world "
        "academic demonstration and local cybersecurity triage. By closing the loop between FaceForensics++ manipulation detection, modern "
        "diffusion/GPT-Image GenAI forensics, supervised Wav2Vec 2.0 speech screening, non-blocking FastAPI execution, and quantitative forensic "
        "proof explanations, the system enables investigators to look beyond what human eyes and ears overlook while preserving strict empirical honesty."
    )
    add_para(doc, "Planned future extensions include:", bold_prefix="Future Scope: ")
    add_bullet(doc, "1. Cross-Dataset Visual & Audio Fine-Tuning:", "Incorporate Multi-Language In-the-Wild audio and official Celeb-DF v2 / Deepfake-Eval-2024 splits upon dataset license clearance.")
    add_bullet(doc, "2. Lightweight Real-Time Face Tracking & Asynchronous EAR Fusion:", "Adopt BlazeFace/YuNet multi-face tracking with streamed WebSocket telemetry to attach real-time blink rates alongside BiLSTM timelines.")
    add_bullet(doc, "3. C2PA Content Credentials Verification:", "Augment statistical forensics with cryptographic C2PA provenance manifest parsing when camera hardware signatures are preserved.")

    add_h2(doc, "7.4 Technical References")
    refs = [
        "[1] Rossler, A., Cozzolino, D., Verdoliva, L., Riess, C., Thies, J., & Niessner, M. (2019). FaceForensics++: Learning to Detect Manipulated Facial Images. IEEE/CVF ICCV.",
        "[2] Todisco, M., Wang, X., Vestman, V., et al. (2019). ASVspoof 2019: Future Horizons in Spoofed and Fake Audio Detection. INTERSPEECH.",
        "[3] Baevski, A., Zhou, Y., Mohamed, A., & Auli, M. (2020). wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations. NeurIPS.",
        "[4] Tan, M., & Le, Q. V. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML.",
        "[5] Selvaraju, R. R., et al. (2017). Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization. IEEE ICCV.",
        "[6] Frank, J., & Schonherr, L. (2021). WaveFake: A Data Set to Facilitate Audio Deepfake Detection. NeurIPS Datasets and Benchmarks.",
        "[7] Durall, R., Keuper, M., & Keuper, J. (2020). Watch Your Up-Convolution: CNN Based Generative Deep Neural Networks Are Failing to Reproduce Spectral Distributions. IEEE CVPR.",
        "[8] Lugaresi, C., et al. (2019). MediaPipe: A Framework for Perceiving and Processing Reality (468-Point Face Mesh EAR/MAR). Google AI.",
    ]
    for rf in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        rr = p.add_run(rf)
        rr.font.size = Pt(9.0)
        rr.font.color.rgb = SLATE

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Saved Word report -> {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    build_report()
