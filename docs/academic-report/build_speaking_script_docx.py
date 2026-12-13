# -*- coding: utf-8 -*-
"""Generate and validate the comprehensive feature-by-feature presentation script .docx.

Strictly enforces:
- All features of LexiLingo explained in spoken script + detailed how-it-works bullets
- ONLY verified, fully loaded UI screenshots from screenshots_clean/ (ZERO Use Case or technical diagrams)
- 100% skillbaocao Word formatting rules:
  - A4 (21.0 x 29.7 cm), margins Top 2.0 cm, Bottom 2.5 cm, Left 3.0 cm, Right 2.0 cm
  - Times New Roman everywhere (16pt Bold H1, 14pt Bold H2, 14pt Italic H3, 13pt body)
  - Line spacing 1.5, justified body paragraphs with 1.27 cm first-line indent
  - Bullet lists use '- ' only, bold=False on all runs, 0 indent, never combined with numbering
  - Zero '&', zero backticks, zero 'USD' (always VNĐ), zero 'Tech'/'KTV', zero Use Case jargon
  - All tables uniform 16.0 cm (9071 dxa), plain white background, bold=False, 10pt, black single borders
  - Centered automatic PAGE field in footer
  - Real verified UI screenshots embedded cleanly with centered Bold-Italic captions below
"""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

SHOTS_DIR = Path(r"D:\LexiLingo\LexiLingo\docs\academic-report\figures\screenshots_clean")
OUTPUT_DOCX = Path(
    r"D:\LexiLingo\LexiLingo\docs\academic-report\Kich_Ban_Noi_Va_Trinh_Chieu_LexiLingo_30_11_2026.docx"
)

BLACK = RGBColor(0x00, 0x00, 0x00)
TABLE_WIDTH_DXA = 9071  # 16.0 cm = 21.0 - 3.0 - 2.0 cm

FORBIDDEN_PHRASES = (
    "use case",
    "usecase",
    "13 actor",
    "51 use",
    "41 use",
    "50k+",
    "qwen",
    "3 lỗi 503",
    "3 ảnh bìa",
    "200+ lessons",
    "98% satisfaction",
)


def _set_run_font(run, *, size_pt: float, bold: bool = False, italic: bool = False) -> None:
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.font.color.rgb = BLACK
    run.bold = bold
    run.italic = italic
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        r_fonts.set(qn(f"w:{attr}"), "Times New Roman")


def _configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = BLACK
    r_pr = normal.element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        r_fonts.set(qn(f"w:{attr}"), "Times New Roman")

    style_specs = [
        ("Heading 1", 16, True, False, 10, 6),
        ("Heading 2", 14, True, False, 8, 4),
        ("Heading 3", 14, False, True, 6, 3),
    ]
    for name, size, is_bold, is_italic, sb, sa in style_specs:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.color.rgb = BLACK
        st.font.bold = is_bold
        st.font.italic = is_italic
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.keep_with_next = True
        sr = st.element.get_or_add_rPr()
        sfonts = sr.find(qn("w:rFonts"))
        if sfonts is None:
            sfonts = OxmlElement("w:rFonts")
            sr.insert(0, sfonts)
        for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
            sfonts.set(qn(f"w:{attr}"), "Times New Roman")


def _configure_page_and_footer(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = False

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    r_begin = p.add_run()
    _set_run_font(r_begin, size_pt=11)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld_begin)

    r_instr = p.add_run()
    _set_run_font(r_instr, size_pt=11)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    r_instr._r.append(instr)

    r_sep = p.add_run()
    _set_run_font(r_sep, size_pt=11)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    r_num = p.add_run("1")
    _set_run_font(r_num, size_pt=11)

    r_end = p.add_run()
    _set_run_font(r_end, size_pt=11)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def _assert_clean_text(text: str) -> str:
    if "&" in text:
        raise ValueError(f"Forbidden '&' found in text: {text}")
    if "`" in text:
        raise ValueError(f"Forbidden backtick found in text: {text}")
    if "USD" in text:
        raise ValueError(f"Forbidden 'USD' found in text: {text}")
    if re.search(r"\b(?:Tech|KTV)\b", text):
        raise ValueError(f"Forbidden role word found in text: {text}")
    low = text.lower()
    for phrase in FORBIDDEN_PHRASES:
        if phrase in low:
            raise ValueError(f"Forbidden phrase '{phrase}' found in text: {text}")
    if re.search(r"\bUC\d{2}\b", text):
        raise ValueError(f"Forbidden UC identifier found in text: {text}")
    return text


def add_heading_1(doc: Document, text: str, *, page_break_before: bool = False) -> None:
    _assert_clean_text(text)
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=16, bold=True)


def add_heading_2(doc: Document, text: str) -> None:
    _assert_clean_text(text)
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=14, bold=True)


def add_heading_3(doc: Document, text: str) -> None:
    _assert_clean_text(text)
    p = doc.add_paragraph(style="Heading 3")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=14, bold=False, italic=True)


def add_prose(
    doc: Document,
    text: str,
    *,
    indent: bool = True,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    bold: bool = False,
    italic: bool = False,
) -> None:
    _assert_clean_text(text)
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(1.27) if indent else Cm(0)
    r = p.add_run(text)
    _set_run_font(r, size_pt=13, bold=bold, italic=italic)


def add_speech(doc: Document, quote_text: str) -> None:
    """Add spoken-word narrative formatted uniformly per skillbaocao prose rules."""
    _assert_clean_text(quote_text)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(1.27)
    r = p.add_run(quote_text)
    _set_run_font(r, size_pt=13, bold=False, italic=False)


def add_bullet(doc: Document, text: str) -> None:
    _assert_clean_text(text)
    if re.match(r"^\s*\d+[\.\)]\s+", text):
        raise ValueError(f"Bullet text must not start with numbering: {text}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(f"- {text}")
    _set_run_font(r, size_pt=13, bold=False)


def _set_cell_borders(cell) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tcBorders>"
    )
    tc_pr.append(borders)


def add_simple_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    col_dxa: list[int],
) -> None:
    _assert_clean_text(caption)
    if sum(col_dxa) != TABLE_WIDTH_DXA:
        raise ValueError(f"Column widths sum to {sum(col_dxa)} != {TABLE_WIDTH_DXA}")

    cap_p = doc.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.line_spacing = 1.5
    cap_p.paragraph_format.space_before = Pt(6)
    cap_p.paragraph_format.space_after = Pt(3)
    cap_p.paragraph_format.left_indent = Cm(0)
    cap_p.paragraph_format.first_line_indent = Cm(0)
    cap_p.paragraph_format.keep_with_next = True
    cap_r = cap_p.add_run(caption)
    _set_run_font(cap_r, size_pt=13, bold=True, italic=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    tbl_pr = table._tbl.tblPr
    for child in list(tbl_pr):
        if child.tag in {qn("w:tblW"), qn("w:tblLayout"), qn("w:tblBorders")}:
            tbl_pr.remove(child)

    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(TABLE_WIDTH_DXA))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)

    tbl_layout = OxmlElement("w:tblLayout")
    tbl_layout.set(qn("w:type"), "fixed")
    tbl_pr.append(tbl_layout)

    tbl_borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(tbl_borders)

    old_grid = table._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        table._tbl.remove(old_grid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_dxa:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        new_grid.append(gc)
    tbl_pr.addnext(new_grid)

    all_rows = [headers, *rows]
    for r_idx, row_vals in enumerate(all_rows):
        row = table.rows[r_idx]
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0:
            tr_pr.append(OxmlElement("w:tblHeader"))

        for c_idx, val in enumerate(row_vals):
            _assert_clean_text(val)
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tc_pr = cell._tc.get_or_add_tcPr()
            for child in list(tc_pr):
                if child.tag in {qn("w:tcW"), qn("w:shd"), qn("w:tcBorders")}:
                    tc_pr.remove(child)
            tc_w = OxmlElement("w:tcW")
            tc_w.set(qn("w:w"), str(col_dxa[c_idx]))
            tc_w.set(qn("w:type"), "dxa")
            tc_pr.append(tc_w)
            _set_cell_borders(cell)

            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.first_line_indent = Cm(0)
            run = p.add_run(val)
            _set_run_font(run, size_pt=10, bold=False, italic=False)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)
    spacer.paragraph_format.line_spacing = 1.0


def add_figure(
    doc: Document,
    image_path: Path,
    caption: str,
    *,
    max_width_cm: float = 14.5,
    max_height_cm: float = 9.2,
) -> None:
    _assert_clean_text(caption)
    if not image_path.exists():
        raise FileNotFoundError(f"Missing screenshot: {image_path}")
    with Image.open(image_path) as im:
        w_px, h_px = im.size
    if w_px <= 0 or h_px <= 0:
        raise ValueError(f"Invalid image dimensions for {image_path}")

    scale = min(max_width_cm / w_px, max_height_cm / h_px)
    target_w_cm = w_px * scale
    target_h_cm = h_px * scale

    img_p = doc.add_paragraph()
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_p.paragraph_format.space_before = Pt(4)
    img_p.paragraph_format.space_after = Pt(2)
    img_p.paragraph_format.left_indent = Cm(0)
    img_p.paragraph_format.first_line_indent = Cm(0)
    img_p.paragraph_format.keep_with_next = True
    img_run = img_p.add_run()
    img_run.add_picture(str(image_path), width=Cm(target_w_cm), height=Cm(target_h_cm))

    cap_p = doc.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.line_spacing = 1.5
    cap_p.paragraph_format.space_before = Pt(1)
    cap_p.paragraph_format.space_after = Pt(6)
    cap_p.paragraph_format.left_indent = Cm(0)
    cap_p.paragraph_format.first_line_indent = Cm(0)
    cap_r = cap_p.add_run(caption)
    _set_run_font(cap_r, size_pt=12, bold=True, italic=True)


def add_section_block(
    doc: Document,
    *,
    title: str,
    speech: str,
    bullets: list[str],
    demo_steps: list[str],
    figures: list[tuple[str, str]],
    page_break: bool = True,
) -> None:
    sec_num = title.split(".", 1)[0].strip()
    add_heading_1(doc, title, page_break_before=page_break)

    add_heading_2(doc, f"{sec_num}.1. Lời nói trình bày")
    add_speech(doc, speech)

    add_heading_2(doc, f"{sec_num}.2. Chức năng và cách thức hoạt động chi tiết")
    for b in bullets:
        add_bullet(doc, b)

    add_heading_2(doc, f"{sec_num}.3. Chỉ dẫn mở màn hình khi trình chiếu và hình ảnh thực tế")
    for step in demo_steps:
        add_bullet(doc, step)
    for fname, cap in figures:
        add_figure(doc, SHOTS_DIR / fname, cap)


def build_document() -> Document:
    doc = Document()
    _configure_styles(doc)
    _configure_page_and_footer(doc)

    # ===== TRANG MỞ ĐẦU =====
    header_blocks = [
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ TP.HCM (HUTECH)", 14, True, False),
        ("KHOA CÔNG NGHỆ THÔNG TIN", 14, True, False),
        ("", 13, False, False),
        ("KỊCH BẢN NÓI VÀ TRÌNH CHIẾU HÌNH ẢNH BẢO VỆ ĐỒ ÁN", 16, True, False),
        ("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG HỌC TIẾNG ANH TÍCH HỢP TRÍ TUỆ NHÂN TẠO – LEXILINGO", 15, True, False),
    ]
    for text, sz, bld, itl in header_blocks:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0)
        p.paragraph_format.first_line_indent = Cm(0)
        if text:
            r = p.add_run(text)
            _set_run_font(r, size_pt=sz, bold=bld, italic=itl)

    meta_lines = [
        "Sinh viên thực hiện: <HỌ VÀ TÊN SINH VIÊN> - MSSV: <MÃ SỐ SV> - Lớp: <MÃ LỚP>",
        "Giảng viên hướng dẫn: <HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN>",
        "Ngày báo cáo: Thứ Hai, ngày 30/11/2026",
        "Trạng thái hệ thống: Đã kiểm thử tự động, kiểm tra API trực tiếp và kiểm thử E2E trên trình duyệt Chrome ngày 29/11/2026",
    ]
    for line in meta_lines:
        add_prose(doc, line, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

    add_prose(
        doc,
        "Tài liệu này tổng hợp đầy đủ kịch bản nói tự nhiên khi trình bày trước Hội đồng, mô tả chi tiết cơ chế hoạt động bên trong của từng phân hệ, hướng dẫn thao tác demo từng màn hình và chỉ sử dụng ảnh chụp màn hình thực tế từ hệ thống LexiLingo đang vận hành.",
    )

    add_heading_2(doc, "0.1. Chuẩn bị môi trường Demo trước khi vào phòng báo cáo")
    add_bullet(doc, "Khởi động Docker Desktop và xác nhận 3 container lexilingo-postgres, lexilingo-redis, lexilingo-mongodb đang chạy ở trạng thái healthy.")
    add_bullet(doc, "Tại thư mục gốc D:\\LexiLingo\\LexiLingo, chạy lệnh powershell -ExecutionPolicy Bypass -File .\\scripts\\start-demo.ps1 -DbMode demo -SkipSeed để khởi động đồng thời 4 dịch vụ trên cơ sở dữ liệu thử nghiệm lexilingo_demo, giữ nguyên dữ liệu gốc lexilingo.")
    add_bullet(doc, "Điều chỉnh thời lượng trình bày linh hoạt: nếu Hội đồng cho 12 đến 15 phút thì trình bày đủ từ Phần 1 đến Phần 13; nếu chỉ có 7 đến 8 phút thì giữ Phần 1, 2, 4, 5, 8, 10, 11, 12 và giới thiệu nhanh các phân hệ còn lại bằng hình ảnh.")

    add_simple_table(
        doc,
        "Bảng 0.1: Danh sách cổng dịch vụ và tài khoản mở sẵn khi trình chiếu trực tiếp",
        ["Thành phần trình chiếu", "Đường dẫn mở trên Chrome", "Vai trò và dữ liệu đang gắn", "Tài khoản đăng nhập Demo"],
        [
            ["Learner Web (Flutter)", "http://127.0.0.1:5174", "Ứng dụng học viên trên Web (CSDL lexilingo_demo)", "demo.learner@lexilingo.dev / DemoLearner2026!"],
            ["Admin Console (React)", "http://127.0.0.1:5173", "Cổng Quản trị viên và Super Admin", "demo.admin@lexilingo.dev / DemoAdmin2026!"],
            ["Backend Core API", "http://127.0.0.1:8000/docs", "API nghiệp vụ, FSRS, Mini-game, Sách, RBAC", "Xác thực Bearer JWT qua /api/v1/auth/login"],
            ["AI Service", "http://127.0.0.1:8001/health", "Trợ lý AI Lexi, TRACE-CAG KuzuDB, TTS/STT", "Mở kiểm tra nhanh trạng thái connected"],
        ],
        [2000, 2200, 2500, 2371],
    )

    # ===== PHẦN 1 =====
    add_section_block(
        doc,
        title="1. TỔNG QUAN DỰ ÁN, BÀI TOÁN THỰC TẾ VÀ CÁCH CÁC DỊCH VỤ PHỐI HỢP (KHOẢNG 1 PHÚT)",
        speech=(
            '"Dạ em chào thầy. Hôm nay em xin trình bày dự án LexiLingo, hệ thống học tiếng Anh tích hợp trí tuệ nhân tạo. '
            'Trước đây người học tiếng Anh thường gặp ba vướng mắc chính: lộ trình học chưa bám sát trình độ cá nhân từ A1 đến C2, giải thích ngữ pháp khó hiểu với người mới bắt đầu, và thiếu môi trường luyện tập phản hồi nhanh. '
            'Em xây dựng LexiLingo gồm 5 thành phần chạy song song: giao diện người học bằng Flutter Web ở cổng 5174, trang quản trị bằng React ở cổng 5173, máy chủ nghiệp vụ FastAPI ở cổng 8000, máy chủ AI riêng biệt ở cổng 8001, và bộ xử lý tác vụ nền Celery Worker cùng Celery Beat. '
            'Ở tầng dữ liệu, hệ thống kết hợp PostgreSQL với 79 bảng để lưu người dùng, khóa học, từ vựng và điểm thưởng; MongoDB lưu lịch sử hội thoại AI; Redis làm bộ nhớ đệm, lưu danh sách token thu hồi và kiểm soát hạn mức; cùng đồ thị tri thức KuzuDB hơn 15.100 khái niệm giúp trợ lý AI suy luận ngữ cảnh chính xác."'
        ),
        bullets=[
            "Kiến trúc tách đôi Backend cổng 8000 và AI Service cổng 8001 giúp các tác vụ CRUD, lưu tiến độ học, tính XP và chấm game chạy nhanh ổn định mà không bị nghẽn khi AI gọi mô hình ngôn ngữ lớn hoặc xử lý âm thanh.",
            "Tầng giao diện người học tại Trang chủ Khám phá tự động nạp tổng quan tài khoản (XP, đá quý Gems, chuỗi ngày học Streak, cấp độ CEFR hiện tại), đồng bộ kế hoạch học hôm nay và cung cấp lối vào nhanh tới Khóa học, Thư viện từ, Mini-game, Six-Skill Studio, Đa phương tiện và Trợ lý AI Lexi.",
            "Bộ xử lý nền Celery Beat và Celery Worker đảm nhiệm các công việc định kỳ như tổng kết thử thách hằng ngày, kiểm tra chuỗi ngày học và cập nhật bảng xếp hạng mà không cần người dùng chờ phản hồi trực tiếp trên trình duyệt.",
        ],
        demo_steps=[
            "Mở tab trình duyệt http://127.0.0.1:5174 ở Trang chủ Khám phá sau khi đã đăng nhập sẵn tài khoản học viên demo.",
            "Chỉ cho Hội đồng xem thanh bên trái (Khám phá, Học tập, Lexi, Chủ đề, Tài khoản), thẻ lộ trình hiện tại, khối Kế hoạch hôm nay, thẻ Chuỗi 7 ngày và khối Truy cập nhanh.",
        ],
        figures=[
            ("home.png", "Hình 1.1: Màn hình Trang chủ Khám phá của người học trên nền tảng Flutter Web"),
        ],
        page_break=True,
    )

    # ===== PHẦN 2 =====
    add_section_block(
        doc,
        title="2. ĐĂNG NHẬP, ĐĂNG KÝ, XÁC THỰC GOOGLE FIREBASE, HỌC THỬ VÀ GIAO DIỆN THEO MÙA (KHOẢNG 1 PHÚT)",
        speech=(
            '"Về phân hệ xác thực và bảo mật nền tảng, hệ thống hỗ trợ đầy đủ luồng đăng ký mới, xác thực qua email, quên và đặt lại mật khẩu, đăng nhập bằng tài khoản mật khẩu chuẩn JWT kèm Refresh Token, và đăng nhập một chạm với Google thông qua Firebase Authentication. '
            'Trong đợt hoàn thiện bản Web, em đã chuyển cấu hình Firebase sang project mới lexilingo-6ede8, cấp phép tên miền localhost và 127.0.0.1, đưa khóa quản trị Firebase Admin ra tệp cấu hình bên ngoài mã nguồn và xử lý triệt để lỗi 401 AUTH_INVALID trước đây. '
            'Ngoài ra em đã loại bỏ nút đăng nhập Facebook theo định hướng tinh gọn luồng xác thực, bổ sung chế độ Học thử ngay cho khách chưa tạo tài khoản, và nâng cấp giao diện mùa đông với thẻ form nền trắng rõ nét để chữ luôn dễ đọc trên ảnh nền Giáng sinh."'
        ),
        bullets=[
            "Đăng nhập bằng Email và Mật khẩu: máy chủ Backend băm kiểm tra mật khẩu bằng bcrypt, đối chiếu quyền từ bảng roles và trả về cặp Access JWT cùng Refresh Token; khi tải lại trang trình duyệt bằng F5, ứng dụng tự giữ phiên làm việc ổn định.",
            "Đăng nhập Google Firebase: trình duyệt xác thực OAuth với project lexilingo-6ede8 rồi gửi ID Token lên Backend; Backend dùng Firebase Admin SDK kiểm tra chữ ký token, tự tạo hoặc liên kết tài khoản người học tương ứng trong PostgreSQL.",
            "Đăng ký tài khoản mới, xác thực Email và Quên mật khẩu: hỗ trợ kiểm tra độ mạnh mật khẩu theo thời gian thực, gửi liên kết xác thực hoặc đặt lại mật khẩu qua SMTP email và khóa người dùng nhập trùng email.",
            "Chế độ Khách học thử ngay và Onboarding: người chưa có tài khoản có thể bấm Học thử ngay để vào xem khóa học công khai và khảo sát mục tiêu học ban đầu trước khi quyết định đăng ký; giao diện theo mùa Lexi Mùa Đông đặt toàn bộ ô nhập liệu và liên kết trong khung nền sáng độ tương phản cao.",
        ],
        demo_steps=[
            "Bật màn hình Đăng nhập tại http://127.0.0.1:5174 để chỉ ô nhập Email, Mật khẩu, nút Tiếp tục với Google, liên kết Đăng ký miễn phí, nút Học thử ngay và xác nhận không còn nút Facebook.",
            "Nhấp sang màn hình Đăng ký để cho thấy thẻ nền trắng rõ chữ trên nền tuyết Giáng sinh, sau đó quay lại đăng nhập tài khoản demo và nhấn F5 để minh chứng phiên đăng nhập được giữ nguyên.",
        ],
        figures=[
            ("learner_login.png", "Hình 2.1: Màn hình Đăng nhập với khung nền sáng rõ nét, hỗ trợ Google và Học thử ngay"),
            ("learner_register.png", "Hình 2.2: Màn hình Đăng ký tài khoản mới trong giao diện Lexi Mùa Đông"),
        ],
    )

    # ===== PHẦN 3 =====
    add_section_block(
        doc,
        title="3. ĐÁNH GIÁ TRÌNH ĐỘ 6 KỸ NĂNG, KẾ HOẠCH HÔM NAY VÀ LỘ TRÌNH KHÓA HỌC A1 ĐẾN C2 (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Để cá nhân hóa đúng trình độ cho từng người học, người mới vào hệ thống có thể thực hiện bài kiểm tra đánh giá trình độ 6 kỹ năng theo khung tham chiếu CEFR từ A1 đến C2 ngay trên Web. '
            'Sau khi hoàn thành, hệ thống tính điểm ước lượng theo từng kỹ năng, cập nhật hồ sơ năng lực và gợi ý lộ trình khóa học phù hợp trong không gian Lexi Galaxy gồm 6 hành tinh ứng với 6 cấp độ A1 đến C2, tổng cộng 18 đơn vị học và 60 bài học chi tiết. '
            'Trong từng khóa học, các bài học được bố trí theo lộ trình trực quan, mở khóa tuần tự theo tiến độ và tổng hợp tự động vào mục Kế hoạch hôm nay để người học biết chính xác mình cần ôn gì tiếp theo."'
        ),
        bullets=[
            "Kiểm tra đánh giá trình độ 6 kỹ năng (Placement Test): hiển thị bộ đếm thời gian làm bài, thanh tiến độ câu hỏi, phân loại rõ kỹ năng và cấp độ từng câu (Nghe, Nói, Đọc, Viết, Ngữ pháp, Từ vựng); sau khi nộp bài, Backend tính điểm thành phần và lưu vào bảng user_proficiency_profiles.",
            "Kế hoạch hôm nay (Today Plan): tự động kết hợp số từ vựng đến hạn ôn tập FSRS, bài luyện kỹ năng đang dở và thử thách ngày để tạo danh sách nhiệm vụ ưu tiên kèm phần trăm hoàn thành.",
            "Không gian khóa học Lexi Galaxy: hiển thị 6 cấp độ từ A1 Launch Station đến C2 Infinity Horizon với phần trăm tiến độ từng hành tinh, đồng thời có nút chuyển đổi giữa chế độ Thiên hà và chế độ Danh sách truyền thống.",
            "Lộ trình chi tiết từng khóa và Phiên học bài (Learning Roadmap và Session): chia thành từng Unit nối tiếp bằng các nút bài học tròn; khi mở một bài học, hệ thống tải tuần tự các bài tập tương tác và cộng điểm XP ngay sau khi hoàn tất.",
        ],
        demo_steps=[
            "Mở nhanh đường dẫn Đánh giá trình độ để cho thầy xem cấu trúc câu hỏi phân cấp và thanh đếm giờ.",
            "Bấm tab Học tập bên trái để thấy đủ 6 hành tinh CEFR A1 đến C2, sau đó nhấp vào khóa A1 - English Foundations để xem danh sách các Unit và mở một bài học mẫu.",
        ],
        figures=[
            ("placement_test.png", "Hình 3.1: Giao diện Bài kiểm tra đánh giá trình độ 6 kỹ năng theo khung chuẩn CEFR"),
            ("courses_loaded.png", "Hình 3.2: Không gian Lexi Galaxy hiển thị đầy đủ 6 khóa học từ trình độ A1 đến C2"),
            ("roadmap_loaded.png", "Hình 3.3: Lộ trình đơn vị học và các nút bài học bên trong khóa A1 - English Foundations"),
        ],
    )

    # ===== PHẦN 4 =====
    add_section_block(
        doc,
        title="4. KHO TỪ VỰNG, THẺ GHI NHỚ THÔNG MINH FSRS, TỪ VỰNG CỦA NGÀY VÀ SỔ LỖI SAI (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Ở phân hệ Từ vựng, cơ sở dữ liệu demo đang quản lý 8.722 mục từ trải đều từ A1 đến C2 để người học tra cứu theo từ khóa, lọc theo 6 cấp độ CEFR hoặc 12 chủ đề thực tế, và xem mục Từ vựng hôm nay ngay từ Trang chủ. '
            'Đối với phần Thẻ từ vựng ôn tập sử dụng thuật toán lặp lại ngắt quãng FSRS, trước đây danh sách thẻ dễ lặp lại một nhóm từ cũ giữa các ngày; em đã chỉnh lại cơ chế xoay vòng để mỗi ngày hệ thống làm mới bộ thẻ ôn tập, cho phép người học bấm đánh dấu Đã thuộc hoặc Chưa thuộc để lọc lại nhanh chóng, đồng thời chỉnh tốc độ phát âm mẫu. '
            'Ngoài ra, chức năng Ôn tập hằng ngày sau khi hoàn thành vẫn cho phép mở xem lại toàn bộ những từ và câu vừa học trong ngày hôm nay, còn Sổ lỗi sai tự động lưu mọi câu trả lời sai từ bài học, sách và tin tức kèm giải thích tiếng Việt để người học luyện khắc phục dứt điểm."'
        ),
        bullets=[
            "Thư viện từ vựng và Từ vựng hôm nay (Word of the Day): hỗ trợ tìm kiếm trực tiếp theo từ tiếng Anh hoặc nghĩa tiếng Việt, lọc đa tầng theo cấp độ A1 đến C2, 12 chủ đề đời sống và trạng thái nguồn học liệu.",
            "Thẻ ghi nhớ thông minh FSRS / SM-2 (Flashcard và Quiz Review): mặt trước hiển thị từ vựng, loại từ, phiên âm IPA và nút loa đọc mẫu; khi lật thẻ sẽ hiện định nghĩa tiếng Anh, nghĩa tiếng Việt, câu ví dụ kèm 4 nút tự đánh giá mức độ nhớ (Lại, Khó, Tốt, Dễ).",
            "Cơ chế tính lịch ôn tập tự động và đổi mới mỗi ngày: mỗi lượt đánh giá được gửi lên Backend để tính lại hệ số ổn định trí nhớ và ngày hẹn ôn tiếp theo; nút Đã thuộc / Chưa thuộc lưu trạng thái cá nhân, còn bộ xoay vòng ngày bảo đảm người học luôn được phân bổ đều thẻ mới và thẻ đến hạn.",
            "Ôn tập hằng ngày và Sổ lỗi sai (Mistake Notebook): phiên ôn sau khi kết thúc vẫn mở được màn hình tổng kết để xem lại các từ đã ôn trong ngày; mọi câu làm sai được lưu tự động kèm đáp án bạn chọn, đáp án đúng, giải thích tiếng Việt và nút Đánh dấu đã ôn.",
        ],
        demo_steps=[
            "Mở mục Từ vựng từ Trang chủ để chỉ bộ lọc CEFR A1-C2, 12 chủ đề và danh sách từ kèm nghĩa, sau đó bấm Bắt đầu ôn để vào phiên Flashcard.",
            "Bấm nút loa nghe phát âm, chọn thử trạng thái Chưa thuộc hoặc Đã thuộc và lật thẻ chỉ 4 nút Lại, Khó, Tốt, Dễ, rồi mở nhanh màn hình Sổ lỗi sai cho Hội đồng thấy phần giải thích tiếng Việt tự động lưu lại.",
        ],
        figures=[
            ("vocab_library.png", "Hình 4.1: Giao diện Thư viện từ vựng hỗ trợ tìm kiếm, lọc theo cấp độ CEFR và chủ đề"),
            ("flashcard.png", "Hình 4.2: Phiên ôn tập Flashcard theo thuật toán FSRS kèm đánh dấu Đã thuộc và Chưa thuộc"),
            ("mistake_notebook.png", "Hình 4.3: Sổ tay lỗi sai tự động lưu câu sai kèm giải thích tiếng Việt để ôn luyện lại"),
        ],
    )

    # ===== PHẦN 5 =====
    add_section_block(
        doc,
        title="5. HỆ THỐNG 6 MINI-GAME HỌC TẬP, GIẢI THÍCH TIẾNG VIỆT VÀ LỊCH SỬ TỪ ĐÃ CHƠI (KHOẢNG 2 PHÚT)",
        speech=(
            '"Để việc ôn từ vựng và ngữ pháp không bị nhàm chán, em phát triển trung tâm 6 mini-game tương tác dùng chung nguồn 1.688 từ vựng đã làm sạch trên DB, gồm Xếp chữ Word Scramble, Đoán chữ Hangman, Đánh vần Spelling Bee, Ghép đôi Matching, Điền khuyết Fill in the Blank và Trắc nghiệm ngữ pháp Grammar Quiz theo đủ cấp độ từ A1 đến C2. '
            'Quá trình kiểm tra chi tiết đã giúp em vá nhiều điểm rất thực tế ở cụm game này: ở Spelling Bee em sửa lỗi âm thanh và loại bỏ các chuỗi khóa thô chưa dịch; ở Trắc nghiệm ngữ pháp và quy tắc em bổ sung đáp án kèm hộp giải thích tiếng Việt rõ ràng và sửa các câu bị thiếu từ như câu điều kiện If it does not rain; ở Ghép đôi người chơi được kéo thả hoặc chọn ghép cặp linh hoạt thay vì bị khóa từng câu; và ở Đoán chữ chữ đoán sai sẽ chuyển phím màu đỏ, khóa lại, trừ mạng và vẽ thêm bộ phận hình treo cổ, chữ đúng vị trí hiện màu xanh còn chữ có trong từ nhưng sai vị trí hiện màu vàng. '
            'Đồng thời phần gợi ý chỉ diễn giải ngữ nghĩa để người học tự suy luận chứ không lộ đáp án, và mọi từ từng gặp đều tự động lưu vào kho Từ vựng đã từng chơi để lọc ôn lại."'
        ),
        bullets=[
            "Trung tâm Trò chơi (Games Hub): phân tách khu vực Ngữ pháp theo CEFR và Đấu trường 6 Mini-game, hiển thị thanh XP lên cấp hiện tại, chuỗi ngày chơi game và bảng Thử thách hằng ngày thưởng nhân đôi XP.",
            "Đoán chữ (Hangman): bàn phím chữ cái đổi màu trực quan (xám/đỏ và khóa khi đoán sai, xanh khi đúng vị trí, vàng khi đúng chữ nhưng lệch vị trí ở chế độ từ gợi ý), vẽ thêm từng nét hình treo cổ khi trừ mạng và cung cấp 3 bậc Gợi ý giải thích ngữ nghĩa hoặc ngữ cảnh thay vì in thẳng đáp án.",
            "Ghép đôi (Matching) và Xếp chữ (Word Scramble): chia vòng chơi thích ứng (ví dụ 4 từ mới và 2 từ ôn tập), cho phép kéo thả hoặc chạm nối linh hoạt giữa cột Từ tiếng Anh và cột Định nghĩa tiếng Anh/tiếng Việt, tính thời gian và thưởng combo.",
            "Đánh vần (Spelling Bee), Điền khuyết (Fill in the Blank) và Trắc nghiệm ngữ pháp (Grammar Quiz): phát âm từ cần đánh vần kèm gợi ý; khi chọn đáp án sẽ bật hộp Giải thích tiếng Việt ngay bên dưới, hỗ trợ bấm Giải thích kỹ hơn, Lưu vào sổ tay hoặc Ôn lại câu này.",
            "Kho Từ vựng đã từng chơi (Played Vocabulary): thống kê tổng từ đã gặp trong tất cả mini-game (hiện ghi nhận 41 từ trên tài khoản demo), đếm số lần đúng/sai theo từng từ và cho lọc nhanh Từ trả lời sai, Từ chưa thuộc, Từ cần ôn lại để mở vòng chơi mới trên đúng nhóm từ yếu.",
        ],
        demo_steps=[
            "Mở Trung tâm Trò chơi từ Trang chủ để cho thấy đủ 6 mini-game và thẻ Từ vựng đã từng chơi.",
            "Vào trò Đoán chữ bấm 1 chữ sai (như chữ Z) để phím chuyển màu đỏ và hình vẽ thêm đầu người, bấm Gợi ý 1 để chứng minh chỉ giải thích ngữ cảnh; sau đó mở nhanh Ghép đôi và Trắc nghiệm ngữ pháp chỉ hộp Giải thích tiếng Việt rồi bật màn hình Từ vựng đã từng chơi.",
        ],
        figures=[
            ("games_hub.png", "Hình 5.1: Trung tâm 6 Mini-game, thanh tiến độ cấp độ và Thử thách hằng ngày"),
            ("game_hangman.png", "Hình 5.2: Trò chơi Đoán chữ hiển thị gợi ý ngữ cảnh, phím Z sai màu đỏ bị khóa và nét vẽ trừ mạng"),
            ("game_matching.png", "Hình 5.3: Trò chơi Ghép đôi từ và định nghĩa phân bổ thích ứng từ mới cùng từ ôn tập"),
            ("grammar_quiz.png", "Hình 5.4: Câu hỏi điền khuyết ngữ pháp kèm phần giải thích chi tiết bằng tiếng Việt"),
            ("played_vocab.png", "Hình 5.5: Kho từ vựng đã từng chơi thống kê 41 từ đã gặp kèm bộ lọc từ hay sai"),
        ],
    )

    # ===== PHẦN 6 =====
    add_section_block(
        doc,
        title="6. PHÒNG LUYỆN 6 KỸ NĂNG, LUYỆN NÓI CHẤM PHÁT ÂM VÀ ĐỀ THI IELTS (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Ở khu vực rèn luyện kỹ năng chuyên sâu, em xây dựng Phòng luyện 6 kỹ năng Six-Skill Studio kết nối trực tiếp với kho 1.800 học liệu đã kiểm duyệt xuất bản trong Ngân hàng học liệu Content Bank, bao phủ đủ Từ vựng, Ngữ pháp, Nghe, Đọc, Viết và Nói theo 6 mức CEFR A1 đến C2. '
            'Riêng phân hệ Luyện nói Speaking Studio trước đây thường gặp lỗi khi gọi dịch vụ đọc mẫu TTS và lỗi xin quyền micro trên trình duyệt; em đã nối lại luồng nghe mẫu với 3 mức tốc độ chậm, chuẩn, nhanh kèm cơ chế dự phòng an toàn khi dịch vụ TTS ngoài bị gián đoạn, đồng thời xử lý mượt luồng thu âm micro gửi về AI Service chấm phát âm. '
            'Ngoài ra hệ thống cũng hoàn thiện giao diện làm bài và chấm band điểm IELTS 4 kỹ năng; riêng đề thi mẫu duy nhất trong cơ sở dữ liệu hiện được giữ ở trạng thái chưa xuất bản để chờ bổ sung tệp âm thanh gốc chuẩn bản quyền."'
        ),
        bullets=[
            "Six-Skill Studio (Phòng luyện 6 kỹ năng): người học chọn kỹ năng muốn luyện, trình độ A1 đến C2 và chủ đề cụ thể; Backend lọc duy nhất các học liệu đạt trạng thái VERIFIED và PUBLISHED từ bảng content_bank_items để tránh tuyệt đối dữ liệu thô chưa kiểm duyệt.",
            "Speaking Studio 12 chế độ: hiển thị câu mẫu kèm phiên âm IPA và nút Ẩn hoặc Hiện nghĩa tiếng Việt, bộ nút Nghe mẫu cùng tốc độ 0.75x, 1x, 1.25x, và nút Nhấn để ghi âm thu âm thanh từ trình duyệt gửi sang máy chủ phân tích phát âm.",
            "Cơ chế dự phòng giọng đọc và chấm điểm âm thanh: khi người dùng bấm Nghe mẫu, hệ thống gọi dịch vụ tổng hợp giọng nói của AI Service và tự động fallback an toàn nếu kết nối ngoài gặp trục trặc, tránh đứng giao diện.",
            "Hệ thống luyện đề thi IELTS 4 kỹ năng: đã xây dựng đầy đủ cấu trúc bài thi Listening, Reading, Writing, Speaking kèm trang làm bài và trang trả kết quả band điểm; trên môi trường hiện tại 1 đề mẫu ielts-academic-practice-test-1 đang tắt cờ xuất bản theo đúng quy trình kiểm soát bản quyền.",
        ],
        demo_steps=[
            "Mở Phòng luyện 6 kỹ năng từ Truy cập nhanh hoặc Khám phá, chuyển qua lại giữa thẻ Vocabulary, Grammar, Reading và tab Speaking.",
            "Mở Speaking Studio, bấm nút Nghe mẫu với các mức tốc độ 0.75x hoặc 1x và chỉ nút Micro ghi âm phía dưới để Hội đồng quan sát luồng luyện nói.",
        ],
        figures=[
            ("six_skills.png", "Hình 6.1: Giao diện Six-Skill Studio cho phép chuyển đổi 6 kỹ năng và trình độ A1 đến C2"),
            ("speaking_practice.png", "Hình 6.2: Giao diện Speaking Studio 12 chế độ với Nghe mẫu đa tốc độ và Micro ghi âm"),
        ],
    )

    # ===== PHẦN 7 =====
    add_section_block(
        doc,
        title="7. TRUNG TÂM ĐA PHƯƠNG TIỆN: THƯ VIỆN SÁCH, TIN TỨC, PODCAST, YOUTUBE VÀ HỌC NGOẠI TUYẾN (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Bên cạnh các bài học cấu trúc chặt chẽ, LexiLingo tích hợp trọn bộ Trung tâm Đa phương tiện giúp người học đắm mình trong tiếng Anh tự nhiên qua 4 kênh: Thư viện sách kinh điển, Tin tức song ngữ theo trình độ CEFR, Podcast luyện nghe và Học qua Video YouTube kèm phụ đề, đi kèm Trung tâm Đồng bộ Ngoại tuyến. '
            'Ở Thư viện sách trước đây việc tải bìa và mở đọc văn bản từ máy chủ Gutenberg bên ngoài hay bị chặn CORS, lỗi 503 IPv6 hoặc treo quá 40 giây; em đã sửa tuyến proxy phía Backend để ưu tiên kết nối IPv4, giới hạn thời gian chờ tối đa 5,5 đến 6,5 giây và chuẩn bị sẵn ảnh bìa dự phòng cùng văn bản chương mở đầu của 24 đầu sách từ A1 đến C2. '
            'Nhờ vậy hôm nay toàn bộ ảnh bìa lẫn trình đọc sách đều mở mượt với 0 lỗi 503, người học có thể đánh dấu trang, đổi cỡ chữ và làm ngay bài kiểm tra đọc hiểu cuối chương."'
        ),
        bullets=[
            "Thư viện sách 24 đầu sách A1 đến C2: Backend cung cấp API tìm kiếm, duyệt sách theo cấp độ và tuyến proxy ảnh/văn bản vượt CORS; khi máy chủ Gutenberg phản hồi chậm hoặc lỗi, Backend lập tức trả bìa PNG tự dựng và chương truyện dự phòng rồi lưu cache Redis để lần mở sau chỉ tốn vài chục mili-giây.",
            "Trình đọc sách (Book Reader và Quiz): hỗ trợ phân trang gọn gàng, lưu dấu trang, tùy chỉnh cỡ chữ và chuyển sang màn hình làm bài kiểm tra đọc hiểu để củng cố từ vựng trong truyện; câu làm sai tự động đẩy về Sổ lỗi sai.",
            "Tin tức tiếng Anh (News): tổng hợp tin tức thực tế theo nhiều chuyên mục (Technology, Science, Health, Business, World, Education) gắn nhãn độ khó A1 đến C2, tích hợp câu hỏi đọc hiểu ngay dưới bài báo.",
            "Podcast và Video YouTube: chuyên mục Podcast phân nhóm Beginner A1-A2 và Intermediate B1-B2 với các kênh uy tín như BBC Learning English kèm trình phát audio và phụ đề; chuyên mục Video YouTube có 4 tab Khám phá, Đề xuất, Đã lưu, Lịch sử giúp xem video học tiếng Anh ngắn kèm transcript.",
            "Trung tâm đồng bộ ngoại tuyến (Offline Sync Center): cho phép người học tải trước bộ từ vựng hoặc nội dung sách để sử dụng khi kết nối mạng không ổn định.",
        ],
        demo_steps=[
            "Mở Thư viện sách từ Truy cập nhanh để thấy cả 4 cuốn sách A1 đầu tiên đều tải đầy đủ bìa đẹp và nhấn vào cuốn Grimms' Fairy Tales rồi bấm Bắt đầu đọc.",
            "Lướt nhanh qua từng màn hình Tin tức, Podcast và Video YouTube để chứng minh toàn bộ nội dung đa phương tiện đều nạp dữ liệu thật.",
        ],
        figures=[
            ("books_library.png", "Hình 7.1: Thư viện 24 đầu sách phân cấp A1 đến C2 tải ảnh bìa ổn định qua proxy Backend"),
            ("book_reader.png", "Hình 7.2: Màn hình đọc nội dung chương truyện kèm công cụ đánh dấu trang và đổi cỡ chữ"),
            ("news_list.png", "Hình 7.3: Chuyên mục Tin tức tiếng Anh phân nhóm chủ đề và cấp độ CEFR"),
            ("podcast_explore.png", "Hình 7.4: Thư viện Podcast luyện nghe tiếng Anh phân cấp từ A1 đến C2"),
            ("youtube_explore.png", "Hình 7.5: Học qua Video YouTube với các tab Khám phá, Đề xuất, Đã lưu và Lịch sử"),
        ],
    )

    # ===== PHẦN 8 =====
    add_section_block(
        doc,
        title="8. TRỢ LÝ AI LEXI 9 CHẾ ĐỘ, 68 KỊCH BẢN HỘI THOẠI VÀ LÕI TRACE-CAG KUZUDB (KHOẢNG 2 PHÚT)",
        speech=(
            '"Trọng tâm trí tuệ nhân tạo của đồ án nằm ở Trợ lý AI Lexi và hệ thống 68 Kịch bản Hội thoại theo chủ đề thực tế. '
            'Trước đây khung chat Lexi trên bản Web đôi lúc bị kẹt trạng thái Đang đồng bộ không trả chữ; em đã nối lại hoàn chỉnh luồng phản hồi streaming theo thời gian thực đồng bộ đúng theo từng tài khoản, đồng thời hỗ trợ 9 chế độ trò chuyện từ Tự động, Gia sư, Luyện nói, Ngữ pháp, Viết bài, Dịch thuật đến Nhập vai và Phỏng vấn. '
            'Bên dưới cổng 8001, hệ thống không gửi câu hỏi thô lên mô hình ngôn ngữ mà chạy qua quy trình TRACE-CAG trên đồ thị tri thức KuzuDB hơn 15.100 khái niệm: hệ thống chẩn đoán nhanh lỗi ngữ pháp, truy xuất điểm yếu của người học trong khung thời gian giới hạn rồi mới kết hợp Google Gemini để trả lời song ngữ kèm bảng ví dụ, ghi chú sửa lỗi và âm thanh đọc mẫu."'
        ),
        bullets=[
            "9 chế độ của Trợ lý AI Lexi: ngoài chế độ Tự động thông minh, người học có thể chủ động chọn Trò chuyện, Gia sư, Luyện nói, Ngữ pháp, Viết bài, Dịch thuật, Nhập vai hoặc Phỏng vấn để Lexi điều chỉnh văn phong và cấu trúc phản hồi đúng mục đích.",
            "Luồng Streaming SSE và cơ chế dự phòng: câu trả lời được truyền từng phần (stream) từ cổng 8001 về giao diện giúp người học đọc ngay lập tức; toàn bộ phiên chat và tin nhắn lưu trên MongoDB để quản lý lịch sử, đổi tên hoặc xóa phiên.",
            "Quy trình suy luận TRACE-CAG và Đồ thị tri thức KuzuDB: khi người học nhắn tin, AI Service chẩn đoán ý định và lỗi sai, truy vấn đồ thị KuzuDB với embedding từ models/gemini-embedding-001 (tự chuyển về hash embedding khi chạm hạn mức API miễn phí), tổng hợp phản hồi kèm nút Xem ghi chú và nút Loa phát âm.",
            "68 Kịch bản Hội thoại và Nhập vai (Chủ đề): cung cấp sẵn 68 tình huống thực tế như check-in sân bay, phỏng vấn xin việc, gọi món nhà hàng hay khám bệnh, phân cấp Sơ cấp, Trung cấp và Nâng cao để người học luyện phản xạ giao tiếp theo ngữ cảnh.",
        ],
        demo_steps=[
            "Bấm tab Lexi trên thanh bên trái, chọn chế độ Tự động hoặc Gia sư rồi gõ thử một câu hỏi ngữ pháp ngắn hoặc một câu tiếng Anh có lỗi nhỏ để AI trả lời trực tiếp trước Hội đồng.",
            "Chỉ nút Xem ghi chú và nút Loa phát âm trong khung chat, sau đó bấm tiếp sang tab Chủ đề để lướt danh sách 68 kịch bản hội thoại thực tế.",
        ],
        figures=[
            ("lexi_chat.png", "Hình 8.1: Khung chat Trợ lý AI Lexi 9 chế độ phản hồi song ngữ kèm bảng ví dụ và nút Xem ghi chú"),
            ("topics_learner.png", "Hình 8.2: Danh mục 68 kịch bản hội thoại nhập vai theo chủ đề và trình độ"),
        ],
    )

    # ===== PHẦN 9 =====
    add_section_block(
        doc,
        title="9. TIẾN ĐỘ CÁ NHÂN, HUY HIỆU THÀNH TỰU, BẢNG XẾP HẠNG, CỬA HÀNG, PREMIUM VÀ CÀI ĐẶT (KHOẢNG 1 PHÚT)",
        speech=(
            '"Để giữ thói quen học đều đặn mỗi ngày, LexiLingo tích hợp hệ sinh thái trò chơi hóa gồm màn hình Tiến độ của tôi, 48 huy hiệu thành tựu, Bảng xếp hạng cộng đồng, mạng xã hội kết bạn, ví Gems cùng Cửa hàng 55 vật phẩm, gói nâng cấp Premium và Cài đặt đa ngôn ngữ. '
            'Trong đợt rà soát cuối, em đã nối lại đúng số liệu thật từ PostgreSQL cho màn hình Tiến độ của tôi như tổng XP, chuỗi ngày học hiện tại, chuỗi dài nhất và biểu đồ tuần thay vì trả về 0; điều chỉnh bố cục Bảng xếp hạng gọn gàng hơn; và hoàn thiện luồng màn hình Nâng cấp gói Premium.'
            'Riêng phần thanh toán trực tuyến trên Web Beta được khóa chủ động bằng cờ cấu hình để chờ tích hợp hoàn chỉnh cổng thanh toán Mobile qua RevenueCat."'
        ),
        bullets=[
            "Tiến độ của tôi (My Progress): đọc trực tiếp dữ liệu từ PostgreSQL để thống kê Tổng XP, số khóa đang theo học, số bài đã hoàn thành, chuỗi ngày hiện tại, chuỗi dài nhất và biểu đồ theo dõi XP hoặc số bài theo tuần.",
            "Hệ thống 48 huy hiệu thành tựu (Achievements): chia thành 11 nhóm như Khóa học, Bài học, Chuỗi ngày, Trò chơi, Từ vựng với các hạng độ hiếm Common, Rare, Epic, Legendary tự động mở khóa khi đạt mốc.",
            "Cộng đồng, Bạn bè và Bảng xếp hạng (Social và Leaderboard): cho phép tìm bạn bè theo gợi ý cùng trình độ hoặc cùng ngôn ngữ mục tiêu, theo dõi hoạt động và đua thứ hạng tuần trong các giải đấu (Leagues).",
            "Ví Gems, Cửa hàng vật phẩm và Gói Premium: người học dùng Gems tích lũy để mua vật phẩm hỗ trợ như đóng băng giữ chuỗi ngày học trong danh mục 55 vật phẩm; màn hình LexiLingo Premium trình bày rõ quyền lợi mở khóa Lexi AI và tải sách offline với gói Năm 799.000 VNĐ và gói Tháng 99.000 VNĐ.",
            "Hồ sơ cá nhân và Cài đặt (Profile và Settings): hỗ trợ chỉnh sửa thông tin cá nhân, chọn giữa 7 ngôn ngữ giao diện ứng dụng (Tiếng Việt, English, Nhật, Hàn, Trung, Pháp, Tây Ban Nha), quản lý thông báo và chuyển đổi giao diện theo mùa.",
        ],
        demo_steps=[
            "Mở tab Tài khoản để truy cập Tiến độ của tôi, Thành tựu và Bạn bè / Bảng xếp hạng nhằm chứng minh toàn bộ số liệu XP, Streak và huy hiệu khớp nhau trên toàn hệ thống.",
            "Mở nhanh màn hình LexiLingo Premium để giới thiệu hai gói 799.000 VNĐ / năm và 99.000 VNĐ / tháng, sau đó bật trang Cài đặt chỉ bộ chọn 7 ngôn ngữ giao diện.",
        ],
        figures=[
            ("progress_ach.png", "Hình 9.1: Màn hình Tiến độ của tôi hiển thị XP, chuỗi ngày học và biểu đồ thống kê tuần"),
            ("achievements.png", "Hình 9.2: Bộ sưu tập huy hiệu thành tựu phân nhóm và mức độ hiếm"),
            ("social_leaderboard.png", "Hình 9.3: Khu vực Bạn bè và gợi ý kết bạn theo cùng trình độ học tập"),
            ("premium_screen.png", "Hình 9.4: Giao diện giới thiệu gói nâng cấp LexiLingo Premium trên bản Web Beta"),
            ("profile_settings.png", "Hình 9.5: Màn hình Cài đặt hỗ trợ 7 ngôn ngữ giao diện và quản lý thông báo"),
        ],
    )

    # ===== PHẦN 10 =====
    add_section_block(
        doc,
        title="10. CỔNG QUẢN TRỊ ADMIN CONSOLE: TỔNG QUAN, NGƯỜI DÙNG, KHÓA HỌC, TỪ VỰNG, QA HỌC LIỆU VÀ GIÁM SÁT (KHOẢNG 2 PHÚT)",
        speech=(
            '"Phía sau ứng dụng người học là cổng Quản trị Admin Console tách biệt chạy trên React TypeScript ở cổng 5173 với cơ chế phân quyền chặt chẽ bằng JWT cho hai vai trò Admin và Super Admin. '
            'Tại đây người quản trị kiểm soát toàn bộ vòng đời dữ liệu từ Tổng quan KPI tăng trưởng, Quản lý Người dùng, 6 Khóa học và bài tập đi kèm, Kho Từ vựng, Ngân hàng học liệu Content Bank có cổng kiểm duyệt QA nghiêm ngặt, 68 Kịch bản hội thoại AI đến hệ thống Giám sát tài nguyên theo thời gian thực. '
            'Nhờ cổng kiểm duyệt QA Gate này, toàn bộ 5.380 học liệu ở trạng thái Draft Needs Review được cô lập hoàn toàn trong hàng đợi biên tập, đảm bảo người học chỉ tiếp cận đúng 1.800 học liệu đã xác minh và xuất bản sạch."'
        ),
        bullets=[
            "Trang Đăng nhập Admin Console và Phân quyền: kiểm tra vai trò từ JWT, hiển thị đúng thông số nền tảng thực tế gồm A1 đến C2 CEFR Levels, 6 Skills Adaptive Practice và TRACE-CAG Graph AI Engine.",
            "Dashboard Tổng quan và Content Analytics: trình bày 4 thẻ KPI (Tổng người dùng, Số khóa học, Trung bình người dùng hằng ngày, Thành tựu), biểu đồ tăng trưởng 30 ngày, biểu đồ Engagement DAU/WAU/MAU, phễu hoàn thành khóa học và Ma trận độ phủ CEFR A1-C2 theo từng kỹ năng.",
            "Quản lý Người dùng (User Management): tìm kiếm theo tên hoặc email, lọc theo vai trò và trạng thái, theo dõi chính xác XP và Streak của từng tài khoản (ví dụ Lexi Demo Learner đạt 1.980 XP và chuỗi 8 ngày), hỗ trợ khóa hoặc phân quyền tài khoản.",
            "Quản lý Khóa học, Đơn vị, Bài học và Bài tập (Courses, Units, Lessons, Exercises): CRUD đầy đủ 6 khóa học A1-C2, 18 đơn vị, 60 bài học cùng tùy chọn Import/Export CSV.",
            "Quản lý Kho từ vựng (Vocabulary Management): hỗ trợ tìm kiếm, lọc theo CEFR, chủ đề, trạng thái QA, nguồn audit, chuyển nhanh giữa Kho từ DB và Staging Catalog, đồng thời Import CSV/PDF hoặc Export CSV.",
            "Ngân hàng học liệu (Content Bank) và Hàng đợi QA (Content QA Queue): tách bạch rõ 3 trạng thái Staged/Draft (5.380 mục trong DB và tập tin đĩa), Verified QA (1.800 mục) và Published cho người học (1.800 mục), có nút Preview, Edit, Approve, Publish, Reject và lịch sử Audit.",
            "Quản lý 68 Chủ đề hội thoại AI, Thành tựu, Cửa hàng, Chiến dịch thông báo, Quảng cáo và Nhật ký: đồng bộ 68 kịch bản hội thoại trực tiếp từ AI Service; mọi thao tác nhạy cảm gửi sang AI Service đều đi qua Backend proxy bảo mật để không lộ khóa API lên trình duyệt.",
            "Giám sát Hệ thống thời gian thực (System Monitoring): vẽ biểu đồ 30 mẫu CPU và RAM gần nhất, đo Network I/O, Disk I/O, biểu đồ tổng quan số bản ghi DB, trạng thái sức khỏe PostgreSQL, Redis, AI Service, Backend và AI Service Metrics (cảnh báo tự động khi bộ nhớ RAM vượt ngưỡng 90%).",
        ],
        demo_steps=[
            "Chuyển sang tab trình duyệt http://127.0.0.1:5173, giới thiệu nhanh màn hình Đăng nhập Admin Console sạch đẹp không chứa thông số ảo.",
            "Sau khi đăng nhập tài khoản demo.admin@lexilingo.dev, mở lần lượt Dashboard Tổng quan, User Management, Courses, Vocabulary, Content Bank, Content QA Queue, Content Analytics, Topics và System Monitoring để cho Hội đồng thấy hệ thống quản trị hoàn chỉnh.",
        ],
        figures=[
            ("admin_login_new.png", "Hình 10.1: Màn hình đăng nhập Admin Console với thông số A1-C2, 6 Skills và TRACE-CAG"),
            ("admin_overview.png", "Hình 10.2: Dashboard Tổng quan hiển thị KPI, biểu đồ tăng trưởng 30 ngày và phễu khóa học"),
            ("admin_users_new.png", "Hình 10.3: Màn hình Quản lý Người dùng hiển thị vai trò, XP, Streak và bộ lọc tìm kiếm"),
            ("admin_courses.png", "Hình 10.4: Màn hình Quản lý 6 khóa học chuẩn CEFR từ A1 đến C2 trên Admin Console"),
            ("admin_vocabulary.png", "Hình 10.5: Màn hình Quản lý Kho từ vựng kèm bộ lọc QA, nguồn xuất bản và Import/Export CSV"),
            ("admin_content_bank.png", "Hình 10.6: Vòng đời Ngân hàng học liệu Content Bank phân tách Staged/Draft và Published"),
            ("admin_content_qa.png", "Hình 10.7: Hàng đợi kiểm duyệt chất lượng Content QA Queue trước khi xuất bản"),
            ("admin_dashboard.png", "Hình 10.8: Trang Content Analytics hiển thị Ma trận độ phủ học liệu theo từng kỹ năng A1-C2"),
            ("admin_topics.png", "Hình 10.9: Màn hình Quản lý 68 kịch bản hội thoại AI đồng bộ trực tiếp từ AI Service"),
            ("admin_monitoring_top.png", "Hình 10.10: Giám sát hệ thống thời gian thực đo CPU, Memory, Disk và Network I/O"),
            ("admin_monitoring.png", "Hình 10.11: Kiểm tra Service Health, Database Overview và AI Service Metrics"),
        ],
    )

    # ===== PHẦN 11 =====
    add_section_block(
        doc,
        title="11. PHÂN KHU QUẢN TRỊ CẤP CAO SUPER ADMIN: SỨC KHỎE DỊCH VỤ, MÔ HÌNH AI VÀ CSDL (KHOẢNG 1 PHÚT)",
        speech=(
            '"Riêng với tài khoản Super Admin cao nhất, hệ thống cung cấp thêm phân khu quản trị tầng hạ tầng tại đường dẫn /super. '
            'Ở đây em vừa nâng cấp API health check của AI Service để báo về đúng trạng thái kết nối của cả MongoDB và Redis giúp thẻ dịch vụ hiện đủ 5 kết nối xanh gồm Backend API, AI Service, PostgreSQL, MongoDB và Redis thay vì hiển thị chữ Unknown như trước. '
            'Bên cạnh đó, bảng Active Models hiển thị trung thực 4 thành phần đang phục vụ hệ thống gồm Google Gemini cho hội thoại và ngữ pháp, TRACE-CAG cùng KuzuDB cho đồ thị tri thức, dịch vụ TTS tổng hợp giọng nói và dịch vụ STT nhận diện phát âm, đi kèm các trang quản lý tài khoản Admin, cấu hình AI Chat Proxy, Cơ sở dữ liệu và Mô hình AI."'
        ),
        bullets=[
            "Super Admin Dashboard (/super): theo dõi tổng số người dùng, khóa học, CPU, bộ nhớ, ổ đĩa, sức khỏe đồng thời 5 thành phần lõi (Backend API, AI Service, PostgreSQL, MongoDB connected, Redis connected) và danh sách chính xác 4 thành phần AI đang kích hoạt.",
            "Quản lý Admin (/super/admins): tạo, chỉnh sửa hoặc thu hồi quyền tài khoản quản trị viên thông qua kiểm tra phân cấp vai trò Super Admin.",
            "Cấu hình AI Chat (/super/ai-chat), Cơ sở dữ liệu (/super/db) và Mô hình AI (/super/ai-models): cho phép chỉnh tham số trò chuyện AI, theo dõi thông tin bảng PostgreSQL và các mô hình qua tuyến Backend Proxy giữ kín khóa AI_ADMIN_API_KEY phía server.",
        ],
        demo_steps=[
            "Nhấp mục Super Dashboard trên thanh điều hướng bên trái của Admin Console (http://127.0.0.1:5173/super).",
            "Chỉ cho Hội đồng thấy cả 5 thẻ xanh trong khối Service Status (Backend API, AI Service, PostgreSQL, MongoDB connected, Redis connected) và khối AI Models bên phải.",
        ],
        figures=[
            ("super_admin_dashboard.png", "Hình 11.1: Bảng điều khiển Super Admin hiển thị 5 dịch vụ kết nối xanh và danh sách AI Models thực tế"),
        ],
    )

    # ===== PHẦN 12 =====
    add_heading_1(doc, "12. TỔNG HỢP CÁC BẢN SỬA LỖI WEB VÀ KẾT QUẢ KIỂM THỬ THỰC TẾ NGÀY 29/11/2026 (KHOẢNG 1 PHÚT)", page_break_before=True)
    add_heading_2(doc, "12.1. Lời nói trình bày")
    add_speech(
        doc,
        '"Trước buổi bảo vệ ngày mai, trong ngày hôm nay 29/11 em đã rà soát toàn diện cả hai cổng Web, Backend lẫn AI Service và kịp thời sửa dứt điểm mọi lỗi phát sinh: '
        'từ việc xử lý lỗi kẹt proxy sách 42 giây và ảnh bìa Gutenberg 503 nhờ ưu tiên IPv4 kết hợp giới hạn timeout 5,5 đến 6,5 giây và bộ 24 chương sách dự phòng; tối ưu Redis cache đưa API thống kê từ vựng từ 2,84 giây xuống còn 28,3 ms; cập nhật mô hình embedding từ text-embedding-004 sang models/gemini-embedding-001 xóa sạch lỗi 404 trong AI Service; loại bỏ cảnh báo gọi nhầm mô hình cục bộ khi chạy cloud; nâng độ tương phản giao diện Đăng nhập, Đăng ký trên nền mùa đông và bỏ nút Facebook; cho tới đồng bộ trạng thái MongoDB và thông số thực tế lên trang Admin. '
        'Sau bản chỉnh sửa cuối cùng, toàn bộ kiểm thử tự động, kiểm thử API trực tiếp và kiểm thử E2E trên trình duyệt Chrome đều đạt 100%, đồng thời cơ sở dữ liệu gốc của hệ thống vẫn được giữ nguyên vẹn không bị ảnh hưởng."'
    )
    add_heading_2(doc, "12.2. Các hạng mục đã khắc phục chi tiết trước khi bảo vệ")
    add_bullet(doc, "Sửa lỗi treo 42 giây và 503 ở Thư viện sách: cập nhật resolve_pinned_ip ưu tiên IPv4, bọc _safe_get_with_mirror trong asyncio.wait_for 5,5 giây cho ảnh và 6,5 giây cho văn bản, bổ sung hàm tạo bìa PNG thuần Python và 24 chương mở đầu sách kinh điển dự phòng kèm cache Redis UTF-8 an toàn.")
    add_bullet(doc, "Tối ưu tốc độ trang quản trị và duyệt sách: thêm bộ nhớ đệm Redis 60 giây cho vocabulary/admin/staging-summary (giảm từ 2.837,9 ms xuống còn 28,3 ms khi warm), cache đọc file đĩa theo kích thước và thời gian sửa đổi cho content-bank/coverage, và cache fallback 300 giây cho duyệt sách theo cấp độ CEFR (33,9 ms khi warm).")
    add_bullet(doc, "Khắc phục triệt để lỗi AI embedding và cảnh báo nhật ký: chuyển embedding sang models/gemini-embedding-001 (kích thước 384 chiều kèm fallback hash khi chạm hạn mức miễn phí) giúp nhật ký AI Service sau khởi động lại ghi nhận 0 lỗi 404 và 0 cảnh báo mô hình chưa đăng ký.")
    add_bullet(doc, "Cập nhật giao diện Web Người học và Admin Console: thêm thẻ nền trắng mờ độ tương phản cao và liên kết dễ đọc trên trang Đăng nhập/Đăng ký mùa đông không còn nút Facebook; xử lý 4 cảnh báo analyzer Flutter; thay số liệu tiếp thị cũ trên Admin bằng đúng thông số thực tế và nối API /health để hiển thị MongoDB connected màu xanh.")

    add_simple_table(
        doc,
        "Bảng 12.1: Tổng hợp kết quả kiểm thử tự động, API trực tiếp và trình duyệt Chrome sau bản vá cuối ngày 29/11/2026",
        ["Hạng mục kiểm định", "Phạm vi và công cụ thực hiện", "Kết quả đo lường xác nhận thực tế"],
        [
            ["Backend Service Pytest", "8 tệp test mục tiêu (Sách, HTTP an toàn, Từ vựng, Health, Content QA, 6 kỹ năng, Mini-game) sau sửa cuối", "230 passed, 0 failed (30,03 giây; 1 cảnh báo quyền thư mục cache)"],
            ["AI Service Pytest", "Toàn bộ bộ kiểm thử pytest của ai-service", "1.057 passed, 0 failed (77,41 giây)"],
            ["Admin Console Frontend", "pnpm run build:check và Vitest trên 14 tệp test", "Build đạt (3,60 giây), Vitest 73/73 test đạt (6,55 giây)"],
            ["Flutter Web và Phân tích tĩnh", "flutter analyze, flutter test trên 4 mục tiêu và flutter build web release", "0 lỗi phân tích tĩnh; 45/45 test đạt; build Web release thành công"],
            ["Live API cổng 8000 và 8001", "Đo trực tiếp proxy ảnh/text sách, browse A1, staging-summary, coverage, AI health, Lexi chat", "Proxy ảnh 20,4-25,7 ms warm; text sách 7,06 giây cold / 47,3 ms warm; browse 33,9 ms warm; staging 28,3 ms warm; AI health 3/3 dịch vụ connected; Lexi chat HTTP 200; 0 lỗi embedding 404"],
            ["Kiểm thử Chrome E2E hai cổng Web", "Learner Web :5174 và Admin Console :5173 qua trình duyệt Chrome", "0 lỗi console trên cả 2 Web; 0 phản hồi HTTP từ 400 trở lên hoặc 503; mở sách, chat Lexi và Super Admin hoạt động ổn định"],
            ["Đối chiếu CSDL Demo và CSDL gốc", "Truy vấn trực tiếp PostgreSQL lexilingo_demo và giữ nguyên lexilingo", "Demo có 79 bảng, 6 khóa, 18 đơn vị, 60 bài học, 8.722 từ vựng, 1.688 từ game, 7.180 học liệu Content Bank (1.800 xuất bản, 5.380 bản nháp), 48 thành tựu, 55 vật phẩm cửa hàng; CSDL gốc giữ nguyên vẹn 15 từ vựng và 34 tài khoản"],
        ],
        [2000, 3100, 3971],
    )

    # ===== PHẦN 13 =====
    add_heading_1(doc, "13. KẾT LUẬN, ĐỊNH HƯỚNG PHÁT TRIỂN VÀ CHỐT MỜI HỘI ĐỒNG HỎI ĐÁP (KHOẢNG 45 GIÂY)", page_break_before=True)
    add_heading_2(doc, "13.1. Lời nói trình bày")
    add_speech(
        doc,
        '"Tổng kết lại, hệ thống LexiLingo đã vận hành hoàn chỉnh trọn vẹn cả hai phía Người học và Quản trị viên: từ đánh giá trình độ 6 kỹ năng, lộ trình học A1 đến C2, kho từ vựng ôn tập FSRS kèm Sổ lỗi sai, 6 mini-game tương tác, phòng luyện nói và 6 kỹ năng, trung tâm đa phương tiện Sách, Tin tức, Podcast, YouTube đến Trợ lý AI Lexi 9 chế độ dựa trên đồ thị tri thức KuzuDB và hệ thống kiểm duyệt, giám sát cho Admin và Super Admin. '
        'Em cũng xin nhìn nhận trung thực ba phần việc tiếp theo để phát triển hoàn chỉnh thương mại: một là hoàn tất rà soát lô học liệu và từ vựng đang ở trạng thái Draft để hợp nhất lên cơ sở dữ liệu chính thức sau khi sao lưu; hai là bổ sung tệp âm thanh gốc có bản quyền cho đề thi thử IELTS mẫu đang tạm khóa xuất bản; và ba là bật các tính năng phụ thuộc hạ tầng mở rộng như đàm thoại giọng nói song công thời gian thực, lịch nhắc ôn tập tự động qua FCM và cổng thanh toán RevenueCat trên nền tảng di động. '
        'Phần trình bày của em xin phép kết thúc tại đây. Em rất mong nhận được góp ý từ thầy và sẵn sàng mở trực tiếp bất kỳ màn hình, API hay bảng dữ liệu nào để kiểm tra theo yêu cầu của thầy ạ."'
    )
    add_heading_2(doc, "13.2. Màn hình giữ sẵn khi trả lời câu hỏi")
    add_bullet(doc, "Mở sẵn song song 2 cửa sổ trình duyệt Chrome: Learner Web (http://127.0.0.1:5174) ở Trang chủ và Admin Console (http://127.0.0.1:5173) ở Super Dashboard hoặc Monitoring.")
    add_bullet(doc, "Giữ sẵn cửa sổ Swagger (http://127.0.0.1:8000/docs) và terminal PostgreSQL phòng trường hợp giảng viên yêu cầu xem chi tiết API hoặc truy vấn cơ sở dữ liệu.")

    # ===== PHỤ LỤC HỎI ĐÁP =====
    add_heading_1(doc, "PHỤ LỤC: 10 CÂU HỎI PHẢN BIỆN HAY GẶP VÀ CÁCH TRẢ LỜI NGẮN GỌN", page_break_before=True)
    add_prose(
        doc,
        "Dưới đây là 10 câu trả lời ngắn gọn, đúng kỹ thuật bằng văn nói tự nhiên để ứng phó nhanh khi Hội đồng đặt câu hỏi trực tiếp:",
    )

    qa_list = [
        "Câu 1 - Vì sao tách riêng Backend cổng 8000 và AI Service cổng 8001? Dạ thưa thầy, em tách riêng để các tác vụ nặng như gọi Google Gemini, truy vấn đồ thị KuzuDB hay tổng hợp giọng nói TTS không làm chậm các API lưu tiến độ, ôn thẻ FSRS, tính XP và xử lý mini-game hằng ngày ở Backend.",
        "Câu 2 - Vì sao cơ sở dữ liệu gốc vẫn giữ 15 từ vựng còn môi trường Demo có 8.722 từ? Dạ để bảo vệ tuyệt đối 34 tài khoản người dùng đang có trên cơ sở dữ liệu gốc, em dựng bản sao cô lập lexilingo_demo phục vụ kiểm thử và bảo vệ; khi triển khai chính thức chỉ cần chạy script nhập dữ liệu đã kiểm định sau bước sao lưu pg_dump.",
        "Câu 3 - Làm sao chắc chắn 5.380 học liệu bản nháp không bị lọt ra màn hình người học? Dạ em cài cổng kiểm duyệt Content QA Gate ở tầng truy vấn Backend: mọi API phục vụ người học ở Six-Skill Studio và Mini-game đều lọc bắt buộc trạng thái VERIFIED và PUBLISHED, nên chỉ có 1.800 học liệu sạch được hiển thị.",
        "Câu 4 - Kiến trúc TRACE-CAG trên KuzuDB khác gì với việc gọi thẳng API Gemini thông thường? Dạ thay vì chỉ gửi nguyên câu nhắn lên mô hình ngôn ngữ lớn, TRACE-CAG tra nhanh đồ thị tri thức 15.129 khái niệm trên KuzuDB để tìm liên kết ngữ pháp và lỗi hay gặp của người học rồi ghép vào ngữ cảnh giúp AI sửa lỗi sát trình độ hơn.",
        "Câu 5 - Khi máy chủ sách Project Gutenberg bị lỗi 503 hoặc truyền dữ liệu chậm thì Thư viện sách hoạt động ra sao? Dạ em đã bọc hàm tải proxy Backend trong giới hạn thời gian 5,5 giây cho ảnh bìa và 6,5 giây cho nội dung chữ, kết hợp ưu tiên IPv4; nếu nguồn ngoài quá hạn hoặc báo 503, hệ thống tự dựng bìa PNG và trả ngay chương truyện mở đầu của 24 sách tinh tuyển rồi lưu vào Redis nên trang sách không bao giờ treo trắng.",
        "Câu 6 - Thuật toán lặp lại ngắt quãng FSRS trong Flashcard hoạt động thế nào? Dạ mỗi khi người học chọn 1 trong 4 nút Lại, Khó, Tốt, Dễ, Backend tính lại độ ổn định trí nhớ và ngày hẹn ôn tiếp theo cho từng từ; từ mới nhớ hoặc hay sai sẽ được nhắc lại sớm còn từ đã thuộc sẽ giãn dần khoảng cách ngày, đồng thời mỗi ngày hệ thống đổi mới lượt thẻ hiển thị.",
        "Câu 7 - Các nút gợi ý trong trò chơi Đoán chữ hoạt động như thế nào để không lộ đáp án? Dạ gợi ý bậc đầu cung cấp loại từ, chủ đề và câu ngữ cảnh khuyết chỗ trống của từ khóa thay vì hiện chữ đáp án; các phím đoán sai đổi sang màu đỏ, bị khóa để tránh bấm trùng, trừ một mạng và vẽ thêm bộ phận hình treo cổ.",
        "Câu 8 - Sau khi chuyển sang dự án Firebase mới lexilingo-6ede8 thì tài khoản cũ và việc bảo mật khóa Admin được xử lý thế nào? Dạ thông tin tài khoản và tiến độ học nằm trong bảng users của PostgreSQL nên hoàn toàn không mất dữ liệu; khóa dịch vụ Firebase Admin được đặt ngoài mã nguồn qua biến môi trường, còn khóa quản trị AI_ADMIN_API_KEY chỉ giữ tại Backend và đi qua tuyến proxy kiểm tra JWT Super Admin.",
        "Câu 9 - Vì sao một số tính năng như thanh toán Web, đàm thoại song công Voice Duplex hoặc đề thi IELTS mẫu chưa mở cho người dùng cuối? Dạ các tính năng đó đã có mã nguồn và giao diện nền tảng nhưng em chủ động khóa bằng cờ cấu hình an toàn vì cần thêm hạ tầng âm thanh bản quyền cho đề IELTS, dịch vụ thu âm song công chuyên dụng và cổng thanh toán chính thức cho bản di động.",
        "Câu 10 - Nếu dịch vụ embedding hoặc Google Gemini chạm giới hạn quota miễn phí khi đang demo thì hệ thống có bị sập không? Dạ không bị sập ạ: AI Service có lớp kiểm soát hạn mức QuotaGuard, tự động chuyển đổi sang hash embedding dự phòng khi pre-warm gặp giới hạn 429 và trả phản hồi an toàn trên khung chat thay vì làm treo ứng dụng.",
    ]
    for item in qa_list:
        add_bullet(doc, item)

    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_DOCX))
    print(f"Generated: {OUTPUT_DOCX}")
    return doc


def validate_docx(path: Path) -> None:
    doc = Document(str(path))
    errors: list[str] = []

    sec = doc.sections[0]
    if abs(sec.page_width.cm - 21.0) > 0.05 or abs(sec.page_height.cm - 29.7) > 0.05:
        errors.append("Page size is not A4")
    if (
        abs(sec.top_margin.cm - 2.0) > 0.05
        or abs(sec.bottom_margin.cm - 2.5) > 0.05
        or abs(sec.left_margin.cm - 3.0) > 0.05
        or abs(sec.right_margin.cm - 2.0) > 0.05
    ):
        errors.append("Margins do not match 2.0/2.5/3.0/2.0 cm")

    def _scan_text(txt: str, loc: str) -> None:
        if "&" in txt:
            errors.append(f"Found '&' in {loc}: {txt[:80]}")
        if "`" in txt:
            errors.append(f"Found backtick in {loc}: {txt[:80]}")
        if "USD" in txt:
            errors.append(f"Found 'USD' in {loc}: {txt[:80]}")
        if re.search(r"\b(?:Tech|KTV)\b", txt):
            errors.append(f"Found banned role token in {loc}: {txt[:80]}")
        low = txt.lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in low:
                errors.append(f"Found forbidden phrase '{phrase}' in {loc}: {txt[:80]}")
        if re.search(r"\bUC\d{2}\b", txt):
            errors.append(f"Found UC code in {loc}: {txt[:80]}")

    for idx, p in enumerate(doc.paragraphs):
        txt = p.text
        _scan_text(txt, f"paragraph[{idx}]")
        if txt.startswith("- "):
            if "•" in txt or re.match(r"^- \d+[\.\)]", txt):
                errors.append(f"Invalid bullet pattern at paragraph[{idx}]: {txt[:80]}")
            for r in p.runs:
                if r.bold:
                    errors.append(f"Bold run inside bullet at paragraph[{idx}]: {r.text[:60]}")
            if (p.paragraph_format.left_indent or 0) != 0 or (p.paragraph_format.first_line_indent or 0) != 0:
                errors.append(f"Unexpected indent on bullet at paragraph[{idx}]")

    for t_idx, tbl in enumerate(doc.tables):
        tbl_w = tbl._tbl.tblPr.find(qn("w:tblW"))
        if tbl_w is None or int(tbl_w.get(qn("w:w"))) != TABLE_WIDTH_DXA:
            errors.append(f"Table[{t_idx}] width != {TABLE_WIDTH_DXA} dxa")
        for r_idx, row in enumerate(tbl.rows):
            for c_idx, cell in enumerate(row.cells):
                tc_pr = cell._tc.tcPr
                if tc_pr is not None and tc_pr.find(qn("w:shd")) is not None:
                    errors.append(f"Shaded cell at table[{t_idx}][{r_idx}][{c_idx}]")
                for cp in cell.paragraphs:
                    _scan_text(cp.text, f"table[{t_idx}][{r_idx}][{c_idx}]")
                    for r in cp.runs:
                        if r.bold:
                            errors.append(f"Bold text in table[{t_idx}][{r_idx}][{c_idx}]: {r.text}")

    footer_xml = doc.sections[0].footer.paragraphs[0]._p.xml
    if "PAGE" not in footer_xml:
        errors.append("Footer missing automatic PAGE field")

    if errors:
        raise AssertionError("Validation failed:\n" + "\n".join(errors))

    print(
        f"VALIDATION PASSED: paragraphs={len(doc.paragraphs)}, tables={len(doc.tables)}, "
        f"inline_shapes={len(doc.inline_shapes)}, size_bytes={path.stat().st_size}"
    )


if __name__ == "__main__":
    build_document()
    validate_docx(OUTPUT_DOCX)
