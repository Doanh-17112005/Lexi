# -*- coding: utf-8 -*-
"""Generate and validate the official end-to-end live defense script (.docx).

Combines chronological speaking flow (11 parts, ~12 minutes), exact UI screenshots
with live pointing cues, and 21 targeted defense Q&As placed directly inside the
corresponding presentation section (quick spoken answer + technical explanation
+ concrete example in LexiLingo).

Enforces:
- ZERO fill-in-the-blank personal info placeholders (no '<...>', no generic templates)
- ZERO Use Case / UML diagrams or jargon (only 40 verified real UI screenshots)
- 100% skillbaocao formatting rules (A4, margins 2.0/2.5/3.0/2.0 cm, Times New Roman,
  line spacing 1.5, justified 1.27 cm prose indent, plain '- ' bullets with 0 indent
  and bold=False, zero '&', zero backticks, zero 'USD', zero 'Tech'/'KTV', uniform
  9071 dxa white simple black-bordered tables with Bold-Italic caption above,
  centered figures with Bold-Italic caption below, centered automatic PAGE footer).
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
    r"D:\LexiLingo\LexiLingo\docs\academic-report\Kich_Ban_Bao_Ve_Chinh_Thuc_LexiLingo.docx"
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
    "3 lỗi 503",
    "3 ảnh bìa",
    "200+ lessons",
    "98% satisfaction",
    "họ và tên",
    "mã số sv",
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
    if "<" in text or ">" in text:
        raise ValueError(f"Forbidden angle-bracket placeholder found in text: {text}")
    if re.search(r"\b(?:Tech|KTV)\b", text):
        raise ValueError(f"Forbidden role token found in text: {text}")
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
    max_width_cm: float = 14.4,
    max_height_cm: float = 9.0,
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


def add_part(
    doc: Document,
    *,
    part_num: int,
    title: str,
    speech: str,
    screen_shots: list[tuple[str, str, str]],
    how_it_works: list[str],
    qas: list[dict],
    extra_table: tuple[str, list[str], list[list[str]], list[int]] | None = None,
    page_break: bool = True,
) -> None:
    add_heading_1(doc, f"PHẦN {part_num}: {title}", page_break_before=page_break)

    add_heading_2(doc, f"{part_num}.1. Lời nói trình bày")
    add_prose(doc, speech)

    add_heading_2(doc, f"{part_num}.2. Cách thức hoạt động và thao tác chỉ vào hình ảnh")
    for hw in how_it_works:
        add_bullet(doc, hw)
    for fname, caption, point_cue in screen_shots:
        add_bullet(doc, f"Chỉ vào {caption} và nói: {point_cue}")
        add_figure(doc, SHOTS_DIR / fname, caption)

    if extra_table is not None:
        t_cap, t_hdr, t_rows, t_cols = extra_table
        add_simple_table(doc, t_cap, t_hdr, t_rows, t_cols)

    add_heading_2(doc, f"{part_num}.3. Câu hỏi thầy hay hỏi ngay tại Phần {part_num}")
    for qa in qas:
        add_heading_3(doc, f"Câu {qa['num']}: {qa['q']}")
        add_bullet(doc, f"Trả lời nhanh khi thầy hỏi: {qa['short']}")
        add_bullet(doc, f"Giải thích kỹ thuật: {qa['tech']}")
        add_bullet(doc, f"Ví dụ trong dự án LexiLingo: {qa['example']}")


def build_document() -> Document:
    doc = Document()
    _configure_styles(doc)
    _configure_page_and_footer(doc)

    # ===== TIÊU ĐỀ CHÍNH THỨC (KHÔNG CÓ Ô ĐIỀN THÔNG TIN CÁ NHÂN) =====
    title_blocks = [
        ("KỊCH BẢN BẢO VỆ CHÍNH THỨC DỰ ÁN LEXILINGO", 16, True),
        ("HỆ THỐNG HỌC TIẾNG ANH TÍCH HỢP TRÍ TUỆ NHÂN TẠO", 14, True),
    ]
    for text, sz, bld in title_blocks:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(text)
        _set_run_font(r, size_pt=sz, bold=bld)

    add_prose(
        doc,
        "Tài liệu được sắp xếp theo đúng trình tự nói từ lúc bắt đầu đến khi kết thúc buổi bảo vệ (11 phần liên hoàn, tổng thời lượng khoảng 12 phút). Ngay trong từng phần đều gắn sẵn ảnh chụp màn hình thực tế, câu chỉ điểm trên ảnh để đọc theo và các câu hỏi phản biện thầy hay hỏi nhất ngay tại phần đó kèm câu trả lời ngắn, phần giải thích kỹ thuật và ví dụ thực tế trong mã nguồn LexiLingo.",
    )

    add_simple_table(
        doc,
        "Bảng 0.1: Danh sách đường dẫn mở sẵn trên trình duyệt và tài khoản Demo khi trình bày",
        ["Màn hình cần mở", "Đường dẫn Chrome", "Vai trò khi báo cáo", "Tài khoản đăng nhập Demo"],
        [
            ["Learner Web (Flutter)", "http://127.0.0.1:5174", "Trình chiếu toàn bộ luồng học viên (gắn lexilingo_demo)", "demo.learner@lexilingo.dev / DemoLearner2026!"],
            ["Admin Console (React)", "http://127.0.0.1:5173", "Trình chiếu trang Quản trị, QA Gate và Super Admin", "demo.admin@lexilingo.dev / DemoAdmin2026!"],
            ["Backend Swagger Docs", "http://127.0.0.1:8000/docs", "Chứng minh API, FSRS, Game, Book Proxy và RBAC khi thầy hỏi", "Đăng nhập JWT qua /api/v1/auth/login"],
            ["AI Service Health", "http://127.0.0.1:8001/health", "Chứng minh kết nối Knowledge Graph, MongoDB và Redis", "Trả JSON connected trực tiếp"],
        ],
        [1900, 2200, 2600, 2371],
    )

    # ===== PHẦN 1 =====
    add_part(
        doc,
        part_num=1,
        title="GIỚI THIỆU BÀI TOÁN, KIẾN TRÚC 5 THÀNH PHẦN VÀ TRANG CHỦ (KHOẢNG 1 PHÚT)",
        speech=(
            '"Dạ em chào thầy. Hôm nay em xin trình bày dự án LexiLingo, hệ thống học tiếng Anh tích hợp trí tuệ nhân tạo từ trình độ A1 đến C2. '
            'Khi xây dựng bài toán, em tập trung giải quyết ba khó khăn phổ biến của người tự học: lộ trình chưa cá nhân hóa đúng năng lực, phần giải thích ngữ pháp còn khô khan với người mới, và thiếu trợ lý luyện tập phản hồi nhanh. '
            'Về kiến trúc hệ thống, em tổ chức thành 5 thành phần chạy song song: giao diện người học Flutter Web ở cổng 5174, trang quản trị React Admin ở cổng 5173, máy chủ nghiệp vụ FastAPI ở cổng 8000, dịch vụ AI riêng biệt ở cổng 8001 kết hợp đồ thị tri thức KuzuDB, và bộ xử lý tác vụ nền Celery Worker cùng Celery Beat. '
            'Phần lưu trữ dữ liệu phía sau dùng phối hợp PostgreSQL 16 (79 bảng), MongoDB 7.0, Redis 7 và đồ thị KuzuDB để tối ưu đúng đặc thù từng loại dữ liệu."'
        ),
        how_it_works=[
            "Backend cổng 8000 xử lý toàn bộ nghiệp vụ CRUD, xác thực JWT, tính toán lặp lại ngắt quãng FSRS, mini-game, đọc sách và ghi nhận điểm XP hoặc đá quý Gems vào PostgreSQL.",
            "AI Service cổng 8001 chuyên trách xử lý ngôn ngữ tự nhiên bằng Google Gemini kết hợp đồ thị tri thức KuzuDB 15.129 khái niệm, đọc TTS và lưu lịch sử trò chuyện vào MongoDB.",
            "Trang chủ Khám phá tại http://127.0.0.1:5174 tự động tổng hợp điểm XP, Gems, chuỗi ngày học, lộ trình đang học, Kế hoạch hôm nay, Từ vựng hôm nay và lối vào nhanh tới toàn bộ các chức năng.",
        ],
        screen_shots=[
            (
                "home.png",
                "Hình 1.1: Màn hình Trang chủ Khám phá của người học trên Flutter Web",
                '"Thưa thầy, đây là màn hình Trang chủ Khám phá sau khi đăng nhập. Bên trái là 5 khu vực chính gồm Khám phá, Học tập, Trợ lý Lexi, Chủ đề hội thoại và Tài khoản; góc trên phải hiển thị đồng bộ XP, Gems và chuỗi ngày học; ở giữa là lộ trình hiện tại, Kế hoạch hôm nay và dãy nút Truy cập nhanh."',
            ),
        ],
        qas=[
            {
                "num": 1,
                "q": "Hệ thống LexiLingo của em đang lưu trữ dữ liệu bằng những gì?",
                "short": "Dạ hệ thống lưu trữ theo 5 lớp gồm PostgreSQL 16 (79 bảng quan hệ), MongoDB 7.0 (hội thoại AI), Redis 7 (cache, blacklist token và quota), KuzuDB (đồ thị tri thức cục bộ) và bộ lưu trữ an toàn ngay trên trình duyệt Flutter.",
                "tech": "PostgreSQL dùng postgresql+asyncpg lưu dữ liệu giao dịch cần toàn vẹn quan hệ (users, roles, courses, vocabulary_items, user_vocabulary, game_sessions, content_bank_items); MongoDB dùng Motor Async lưu tin nhắn Lexi Chat linh hoạt cấu trúc; Redis tách DB 0 cho Backend và DB 1 cho AI Service; KuzuDB nhúng trong bộ nhớ AI Service giữ 15.129 khái niệm; phía Flutter dùng flutter_secure_storage giữ token và sqflite_common_ffi_web cho dữ liệu ngoại tuyến.",
                "example": "Khi làm bài tập hoặc thắng game, điểm XP ghi vào PostgreSQL; khi nhắn tin với Lexi, hội thoại ghi xuống MongoDB và lượt dùng miễn phí trừ trên Redis DB 1.",
            },
            {
                "num": 2,
                "q": "Vì sao phải tách Backend (cổng 8000) và AI Service (cổng 8001) thành hai tiến trình riêng mà không viết chung một server?",
                "short": "Dạ để tác vụ AI nặng và phải chờ mạng ngoài như gọi Gemini hay đọc TTS không làm nghẽn các API phản hồi nhanh như lưu tiến độ, chơi game hay mở sách ở Backend, đồng thời dễ mở rộng độc lập khi lượng truy cập tăng.",
                "tech": "Backend cổng 8000 phục vụ độ trễ tính bằng chục mili-giây trên môi trường ảo Python gọn nhẹ, còn AI Service cổng 8001 nạp đồ thị KuzuDB, bộ kiểm soát quota LLM và các thư viện xử lý giọng nói; khi AI Service gặp sự cố tạm thời hoặc hết hạn mức miễn phí, luồng học khóa học, mini-game, Flashcard và đọc sách ở Backend vẫn chạy bình thường.",
                "example": "Trong docker-compose.yml, hai dịch vụ chạy ở hai container riêng để Nginx điều hướng tuyến /api/v1/lexi/* sang cổng 8001 và tuyến /api/v1/* còn lại sang cổng 8000 theo cân bằng tải least_conn.",
            },
        ],
        page_break=False,
    )

    # ===== PHẦN 2 =====
    add_part(
        doc,
        part_num=2,
        title="ĐĂNG NHẬP, ĐĂNG KÝ, XÁC THỰC GOOGLE FIREBASE VÀ BẢO MẬT PHIÊN (KHOẢNG 1 PHÚT)",
        speech=(
            '"Tiếp theo về phần xác thực người dùng, hệ thống hỗ trợ đầy đủ đăng nhập Email và Mật khẩu chuẩn JWT kèm Refresh Token, đăng nhập Google qua Firebase Authentication, đăng ký mới có xác thực email, quên mật khẩu và chế độ Học thử ngay không cần tạo tài khoản. '
            'Trong quá trình hoàn thiện bản Web, em đã chuyển cấu hình Firebase sang project mới lexilingo-6ede8, cấp phép tên miền localhost và 127.0.0.1, đưa file khóa Firebase Admin ra ngoài mã nguồn, xử lý dứt điểm lỗi 401 AUTH_INVALID trước đây và bỏ nút đăng nhập Facebook cho gọn luồng. '
            'Đồng thời giao diện Đăng nhập và Đăng ký mùa đông được bọc trong thẻ trắng có độ tương phản cao giúp chữ rõ nét trên ảnh nền Giáng sinh, còn toàn bộ dữ liệu người học trước đây trong PostgreSQL vẫn được bảo toàn nguyên vẹn."'
        ),
        how_it_works=[
            "Đăng nhập thường dùng mật khẩu băm bcrypt và cấp cặp Access Token (hạn 30 phút) cùng Refresh Token (hạn 7 ngày) ký thuật toán HS256; khi tải lại trang trình duyệt bằng F5, ứng dụng tự phục hồi phiên đăng nhập.",
            "Đăng nhập Google thông qua Firebase Authentication tại flutter-app/lib/firebase_options.dart (project lexilingo-6ede8) rồi gửi ID Token về Backend; hàm verify_firebase_token trong firebase_auth.py xác minh chữ ký và ánh xạ vào bảng users của PostgreSQL.",
            "Khách chưa có tài khoản có thể bấm Học thử ngay để khám phá bài học công khai trước khi quyết định đăng ký.",
        ],
        screen_shots=[
            (
                "learner_login.png",
                "Hình 2.1: Màn hình Đăng nhập với khung nền trắng rõ nét, nút Google và Học thử ngay",
                '"Thưa thầy, ở màn hình Đăng nhập này, toàn bộ khung nhập liệu được đặt trên thẻ trắng rõ chữ, bên dưới có nút Tiếp tục với Google nối Firebase lexilingo-6ede8, nút Học thử ngay và không còn nút Facebook."',
            ),
            (
                "learner_register.png",
                "Hình 2.2: Màn hình Đăng ký tài khoản mới trong giao diện Lexi Mùa Đông",
                '"Thưa thầy, sang màn hình Đăng ký cũng giữ độ tương phản cao, kiểm tra hợp lệ mật khẩu và gửi email xác thực trước khi kích hoạt đầy đủ."',
            ),
        ],
        qas=[
            {
                "num": 3,
                "q": "Firebase được dùng để làm gì trong dự án này? Khi em đổi project Firebase mới thì tài khoản người học cũ có bị mất không?",
                "short": "Dạ không hề bị mất ạ. Firebase trong đồ án chỉ đảm nhận 3 việc là đăng nhập Google (Firebase Auth), xác minh ID Token ở Backend (Firebase Admin SDK) và thông báo đẩy FCM kèm Crashlytics; toàn bộ người dùng, XP và tiến độ học nằm ở bảng users trong PostgreSQL.",
                "tech": "Do hệ thống không dùng Firestore làm cơ sở dữ liệu người dùng chính mà Backend gọi get_or_create_user_from_claims ánh xạ theo email vào PostgreSQL, nên khi chuyển từ project Firebase cũ sang project mới lexilingo-6ede8 và sửa lỗi 401 AUTH_INVALID, toàn bộ tài khoản và tiến độ học trước đó vẫn nguyên vẹn.",
                "example": "Trong cơ sở dữ liệu gốc lexilingo vẫn giữ nguyên toàn bộ 34 tài khoản cũ, còn tệp khóa JSON quản trị Firebase Admin được cấu hình qua biến FIREBASE_CREDENTIALS_FILE nằm ngoài thư mục repo để không bao giờ lộ lên Git.",
            },
            {
                "num": 4,
                "q": "Hệ thống xử lý việc giữ phiên khi tải lại trang Web và thu hồi phiên khi đăng xuất như thế nào?",
                "short": "Dạ Backend cấp Access Token sống 30 phút và Refresh Token sống 7 ngày; mỗi lần làm mới sẽ cấp cặp token mới (xoay vòng), còn khi người dùng bấm đăng xuất token bị ghi vào Redis blacklist để không thể dùng lại nữa.",
                "tech": "Token sử dụng JWT chuẩn HS256 với JWT_ISSUER là lexilingo-backend và JWT_AUDIENCE là lexilingo-services; tác vụ nền prune-refresh-tokens chạy lúc 02:15 UTC hằng ngày dọn các bản ghi token hết hạn để tránh phình bảng.",
                "example": "Khi bấm F5 tải lại trang trên Chrome ở cổng 5174, ứng dụng đọc token từ bộ nhớ an toàn và gọi /api/v1/users/me nên vẫn giữ nguyên trạng thái tài khoản Lexi Demo Learner với 1.980 XP.",
            },
        ],
    )

    # ===== PHẦN 3 =====
    add_part(
        doc,
        part_num=3,
        title="ĐÁNH GIÁ TRÌNH ĐỘ 6 KỸ NĂNG, KẾ HOẠCH HÔM NAY VÀ LỘ TRÌNH A1 ĐẾN C2 (KHOẢNG 1 PHÚT)",
        speech=(
            '"Sau khi vào hệ thống, người học mới có thể làm bài kiểm tra đầu vào phủ đủ 6 kỹ năng theo khung chuẩn CEFR từ A1 đến C2 để xác định trình độ hiện tại. '
            'Từ kết quả đó, hệ thống mở lộ trình khóa học trong không gian Lexi Galaxy gồm 6 hành tinh tương ứng 6 cấp độ A1 đến C2, tổng cộng 18 đơn vị học và 60 bài học chi tiết. '
            'Khi bấm vào từng khóa học, các bài học hiển thị tuần tự theo tiến độ hoàn thành, kết hợp mục Kế hoạch hôm nay để nhắc người học đúng bài học và từ vựng ưu tiên cần làm ngay."'
        ),
        how_it_works=[
            "Bài kiểm tra đánh giá trình độ (Placement Test) đo đồng thời Nghe, Nói, Đọc, Viết, Ngữ pháp và Từ vựng rồi lưu kết quả ước lượng CEFR vào bảng user_proficiency_profiles.",
            "Không gian Lexi Galaxy hiển thị 6 cấp độ từ A1 Launch Station đến C2 Infinity Horizon kèm tỷ lệ hoàn thành từng khóa và cho phép chuyển sang dạng danh sách nếu cần tìm nhanh.",
            "Mỗi khóa học chia thành nhiều Unit nối tiếp nhau qua lộ trình nút tròn, mở khóa từng bài theo thứ tự và cộng thưởng XP ngay sau mỗi phiên học.",
        ],
        screen_shots=[
            (
                "placement_test.png",
                "Hình 3.1: Màn hình Bài kiểm tra đánh giá trình độ 6 kỹ năng theo chuẩn CEFR",
                '"Thưa thầy, đây là màn hình Đánh giá trình độ 6 kỹ năng với bộ đếm giờ góc phải, nhãn kỹ năng và cấp độ từng câu để ước lượng đúng trình độ đầu vào từ A1 đến C2."',
            ),
            (
                "courses_loaded.png",
                "Hình 3.2: Không gian khóa học Lexi Galaxy hiển thị đủ 6 cấp độ A1 đến C2",
                '"Thưa thầy, sang tab Học tập là 6 hành tinh khóa học từ A1 đến C2, mỗi khóa có 10 bài học và góc trên có nút chuyển đổi giữa chế độ Thiên hà với Danh sách."',
            ),
            (
                "roadmap_loaded.png",
                "Hình 3.3: Lộ trình đơn vị học và các nút bài học trong khóa A1 - English Foundations",
                '"Thưa thầy, khi nhấn vào khóa A1 sẽ mở lộ trình chi tiết từng Unit (như Unit 1 Core Skills, Unit 2 Grammar Foundations) cùng chuỗi ngày, XP và tiến độ 20% của khóa."',
            ),
        ],
        qas=[
            {
                "num": 5,
                "q": "Kế hoạch hôm nay (Today Plan) trên Trang chủ được tạo ra bằng dữ liệu thật hay dữ liệu tĩnh?",
                "short": "Dạ được tổng hợp hoàn toàn bằng dữ liệu thật từ PostgreSQL của từng tài khoản ạ: kết hợp số thẻ từ vựng đến hạn ôn tập FSRS, bài học tiếp theo trong khóa đang học và tiến độ thử thách ngày.",
                "tech": "Backend đọc count_due_vocabulary trong fsrs_scheduler_service.py lấy đúng số từ tới hạn ôn, ghép với bài học chưa hoàn thành kế tiếp trong lộ trình A1 đến C2 và mục tiêu XP hằng ngày để xếp thứ tự việc cần làm.",
                "example": "Trên Hình 1.1 Trang chủ, Kế hoạch hôm nay hiện rõ tỷ lệ 1/5 nhiệm vụ gồm Ôn 7 từ đang chờ, Luyện nói và nhiệm vụ Current Affairs thưởng +55 XP.",
            },
        ],
    )

    # ===== PHẦN 4 =====
    add_part(
        doc,
        part_num=4,
        title="KHO TỪ VỰNG, THẺ GHI NHỚ FSRS, TỪ VỰNG CỦA NGÀY VÀ SỔ LỖI SAI (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Ở phân hệ Từ vựng, cơ sở dữ liệu demo đang quản lý 8.722 mục từ phân bổ từ A1 đến C2 để người học tra cứu theo từ khóa, lọc theo cấp độ hoặc 12 chủ đề thực tế, và xem Từ vựng hôm nay ngay trên Trang chủ. '
            'Với phần Thẻ từ vựng ôn tập sử dụng thuật toán lặp lại ngắt quãng FSRS, trước đây dễ bị lặp lại cùng một nhóm từ cũ; em đã sửa cơ chế xoay vòng để mỗi ngày hệ thống đổi mới bộ thẻ phù hợp và cho phép bấm đánh dấu Đã thuộc hoặc Chưa thuộc để lọc lại. '
            'Sau khi hoàn tất Ôn tập hằng ngày, người học vẫn mở xem lại được toàn bộ nội dung vừa ôn trong ngày hôm nay, còn mọi câu trả lời sai từ bài học, sách hay tin tức được gom tự động vào Sổ lỗi sai kèm giải thích tiếng Việt để luyện lại."'
        ),
        how_it_works=[
            "Thư viện từ vựng lọc trực tiếp theo từ khóa, 6 cấp độ A1 đến C2, 12 chủ đề đời sống (Kinh doanh, Khoa học, Cuộc sống hằng ngày) và tích hợp Từ vựng hôm nay.",
            "Flashcard hiển thị định nghĩa, nghĩa tiếng Việt, ví dụ, nút loa phát âm chỉnh được tốc độ 1.25x, nút Đã thuộc / Chưa thuộc và 4 mức tự đánh giá (Lại, Khó, Tốt, Dễ) tính lại stability cùng ngày hẹn ôn next_review_date trong bảng user_vocabulary.",
            "Sổ lỗi sai (Mistake Notebook) lưu câu làm sai kèm lựa chọn sai của người học, đáp án đúng và lời giải thích tiếng Việt, có bộ lọc Cần ôn / Đã ôn và nút Đánh dấu đã ôn.",
        ],
        screen_shots=[
            (
                "vocab_library.png",
                "Hình 4.1: Giao diện Thư viện từ vựng với bộ lọc 6 cấp độ CEFR và 12 chủ đề",
                '"Thưa thầy, đây là Thư viện từ vựng cho phép tìm kiếm, chọn lọc theo trình độ A1 đến C2, chủ đề thực tế và bấm thẳng vào nút Bắt đầu ôn."',
            ),
            (
                "flashcard.png",
                "Hình 4.2: Phiên ôn tập Flashcard FSRS kèm đánh dấu Đã thuộc và Chưa thuộc",
                '"Thưa thầy, khi lật thẻ sẽ hiện định nghĩa, bản dịch tiếng Việt, câu ví dụ kèm loa đọc mẫu; phía trên có hai nút Đã thuộc và Chưa thuộc, phía dưới là 4 mức Lại, Khó, Tốt, Dễ để FSRS lên lịch ôn lại."',
            ),
            (
                "mistake_notebook.png",
                "Hình 4.3: Sổ tay lỗi sai tự động lưu câu sai kèm giải thích tiếng Việt",
                '"Thưa thầy, đây là Sổ lỗi sai gom tự động các câu từng chọn nhầm, chỉ rõ đáp án bạn chọn sai ở đâu, đáp án đúng là gì kèm giải thích tiếng Việt và nút Đánh dấu đã ôn."',
            ),
        ],
        qas=[
            {
                "num": 6,
                "q": "Thuật toán FSRS / SM-2 trong Flashcard tính lịch ôn lại như thế nào và làm sao tránh lặp mãi một bộ từ cũ?",
                "short": "Dạ mỗi lần người dùng chọn Lại, Khó, Tốt hay Dễ, Backend tính lại chỉ số ổn định trí nhớ (stability) và ngày hẹn ôn tiếp theo (next_review_date) trong bảng user_vocabulary; đồng thời em bổ sung bộ xoay vòng thẻ mỗi ngày nên luôn ưu tiên hòa trộn thẻ mới với thẻ vừa đến hạn.",
                "tech": "Hàm count_due_vocabulary truy vấn các từ chưa lưu trữ (khác ARCHIVED) có next_review_date nhỏ hơn hoặc bằng thời điểm hiện tại; thẻ chọn Lại hoặc Khó sẽ rút ngắn chu kỳ về sớm (1 ngày hoặc ngay trong phiên), còn thẻ chọn Dễ sẽ dãn chu kỳ sang nhiều ngày sau, nhường chỗ cho bộ thẻ mới mỗi ngày.",
                "example": "Trong Hình 4.1 và 4.2, với từ vựng mẫu hay từ intransigent, nếu bấm Chưa thuộc và đánh giá Khó, thẻ sẽ giữ trạng thái ưu tiên lặp lại sớm thay vì bị trôi mất như học tuần tự cố định.",
            },
            {
                "num": 7,
                "q": "Vì sao cơ sở dữ liệu gốc chỉ có 15 từ mà môi trường Demo lại có 8.722 từ? Khi chạy trình chiếu có sợ làm hỏng dữ liệu thật không?",
                "short": "Dạ không sợ hỏng ạ, vì script khởi động demo của em ép Backend trỏ riêng sang cơ sở dữ liệu cô lập lexilingo_demo, còn cơ sở dữ liệu gốc lexilingo được sao lưu pg_dump và giữ nguyên vẹn 15 từ với 34 tài khoản cũ.",
                "tech": "Trong scripts/start-demo.ps1, chế độ -DbMode demo chỉ ghi đè biến DATABASE_URL của tiến trình uvicorn sang lexilingo_demo mà không sửa tệp .env gốc; khi triển khai lên môi trường chính thức mới chạy script nhập bộ từ sạch sau bước xác nhận sao lưu.",
                "example": "Hiện lexilingo_demo có 8.722 từ trong vocabulary_items và 1.688 từ sạch trong game_words, tách biệt hoàn toàn khỏi 15 từ vựng và 34 tài khoản trên lexilingo gốc.",
            },
        ],
    )

    # ===== PHẦN 5 =====
    add_part(
        doc,
        part_num=5,
        title="HỆ THỐNG 6 MINI-GAME, GIẢI THÍCH TIẾNG VIỆT VÀ LỊCH SỬ TỪ ĐÃ CHƠI (KHOẢNG 2 PHÚT)",
        speech=(
            '"Để tăng hứng thú luyện tập, em phát triển Trung tâm 6 mini-game tương tác dùng nguồn 1.688 từ sạch trong game_words, gồm Xếp chữ Word Scramble, Đoán chữ Hangman, Đánh vần Spelling Bee, Ghép đôi Matching, Điền khuyết Fill in the Blank và Trắc nghiệm ngữ pháp Grammar Quiz từ A1 đến C2. '
            'Ở đây em đã xử lý dứt điểm nhiều lỗi thực tế: sửa âm thanh và lỗi hiện key thô ở Spelling Bee; thêm đáp án và phần giải thích tiếng Việt dễ hiểu cho các câu ngữ pháp (đồng thời sửa những câu bị khuyết từ như câu điều kiện If it does not rain); cho kéo thả ghép cặp linh hoạt ở Ghép đôi thay vì khóa từng câu; và ở Đoán chữ phím đoán sai sẽ tô màu đỏ, khóa lại, trừ mạng và vẽ nét treo cổ, chữ đúng vị trí hiện màu xanh còn chữ có nhưng sai vị trí hiện màu vàng. '
            'Gợi ý trong game cũng được chỉnh lại để chỉ giải thích nghĩa hoặc ngữ cảnh từ khóa mà không lộ đáp án, còn toàn bộ từ từng gặp được lưu về màn hình Từ vựng đã từng chơi để lọc ôn lại."'
        ),
        how_it_works=[
            "6 Mini-game chia theo độ khó Dễ, Trung bình, Khó cho đủ 6 cấp độ CEFR và liên kết thẳng với hệ thống Thử thách hằng ngày thưởng nhân đôi XP.",
            "Hangman (Đoán chữ): khóa và tô đỏ chữ cái sai trên bàn phím ảo kèm trừ mạng và vẽ hình từng bước; gợi ý bậc 1 đưa loại từ, chủ đề và câu ngữ cảnh điền chỗ trống thay vì in đáp án.",
            "Matching (Ghép đôi): tạo vòng chơi thích ứng (như 4 từ mới và 2 từ ôn tập), hỗ trợ chọn hoặc kéo ghép cặp tự do giữa Từ và Định nghĩa trong giới hạn thời gian.",
            "Grammar Quiz và Điền khuyết: chấm ngay tại chỗ kèm hộp Giải thích tiếng Việt và các nút Giải thích kỹ hơn, Lưu vào sổ tay hoặc Ôn lại câu này.",
            "Played Vocabulary (Từ vựng đã từng chơi): thống kê số từ đã gặp (41 từ trên tài khoản demo) kèm đếm số lần đúng hoặc sai và bộ lọc Từ trả lời sai, Từ chưa thuộc, Từ cần ôn lại.",
        ],
        screen_shots=[
            (
                "games_hub.png",
                "Hình 5.1: Trung tâm 6 Mini-game, cấp độ XP và Thử thách hằng ngày",
                '"Thưa thầy, đây là Trung tâm Trò chơi gồm mục Ngữ pháp theo CEFR, Đấu trường 6 mini-game, thẻ Từ vựng đã từng chơi và thử thách hằng ngày."',
            ),
            (
                "game_hangman.png",
                "Hình 5.2: Trò chơi Đoán chữ với gợi ý ngữ cảnh, phím Z sai màu đỏ bị khóa và nét vẽ",
                '"Thưa thầy, ở trò Đoán chữ này khi bấm sai chữ Z thì phím Z đổi sang đỏ và khóa lại, mất 1 mạng (còn 5 mạng) và hình vẽ thêm phần đầu; còn Gợi ý 1 bên trên chỉ nêu loại từ, chủ đề và câu ngữ cảnh khuyết từ chứ không làm lộ đáp án."',
            ),
            (
                "game_matching.png",
                "Hình 5.3: Trò chơi Ghép đôi từ và định nghĩa thích ứng từ mới với từ ôn tập",
                '"Thưa thầy, đây là trò Ghép đôi chia vòng thích ứng 4 từ mới và 2 từ ôn tập, người chơi ghép nối tự do cột Từ bên trái với cột Định nghĩa bên phải."',
            ),
            (
                "grammar_quiz.png",
                "Hình 5.4: Câu hỏi điền khuyết ngữ pháp kèm giải thích chi tiết bằng tiếng Việt",
                '"Thưa thầy, sau khi chọn đáp án thì câu ngữ pháp hiển thị hộp giải thích tiếng Việt ngay bên dưới kèm nút Lưu vào sổ tay và Giải thích kỹ hơn."',
            ),
            (
                "played_vocab.png",
                "Hình 5.5: Kho từ vựng đã từng chơi thống kê 41 từ đã gặp kèm bộ lọc từ hay sai",
                '"Thưa thầy, toàn bộ từ đã gặp trong các trò chơi đều được lưu vào đây (hiện có 41 từ và 19 từ hay sai) để người học lọc riêng nhóm từ sai và bấm chơi lại ngay."',
            ),
        ],
        qas=[
            {
                "num": 8,
                "q": "Gợi ý trong Đoán chữ và giải thích câu ngữ pháp được xử lý thế nào để vừa giúp người học hiểu bài vừa không lộ ngay đáp án?",
                "short": "Dạ ở Đoán chữ em tách gợi ý thành nhiều bậc, bậc đầu tiên chỉ đưa loại từ, chủ đề và một câu tiếng Anh khuyết chỗ trống từ khóa thay vì đưa thẳng nghĩa hay chữ cái đầu; còn phần ngữ pháp chỉ mở giải thích tiếng Việt sau khi người chơi chọn phương án.",
                "tech": "Trong tuyến API game và màn hình hangman_screen.dart, hệ thống loại bỏ toàn bộ bản dịch trực tiếp ở gợi ý đầu mà dùng ngữ cảnh ẩn từ khóa bằng dấu gạch dưới; riêng câu ngữ pháp lưu sẵn trường giải thích tiếng Việt và đáp án chuẩn xác sau khi sửa các câu khuyết từ như câu điều kiện If it does not rain.",
                "example": "Như trên Hình 5.2 khi giải từ GOLD (4 chữ cái), Gợi ý 1 chỉ hiện Danh từ, chủ đề Đời sống hằng ngày và câu có 4 dấu gạch trống, hoàn toàn không lộ ký tự chữ nào.",
            },
            {
                "num": 9,
                "q": "Khi kho từ vựng tăng lên 8.722 dòng thì làm sao danh sách từ để chơi game không bị tải chậm?",
                "short": "Dạ thay vì tải cả đối tượng ORM nặng kèm cột JSON bản dịch của toàn bộ 8.722 từ, em tối ưu câu truy vấn bằng cách chiếu chỉ 5 cột nhẹ để lọc điều kiện trước, rồi mới lấy chi tiết đúng nhóm khoảng 250 từ phục vụ vòng chơi.",
                "tech": "Việc thu hẹp danh sách cột chiếu SQL và phân trang giúp giảm mạnh dung lượng JSON đọc qua asyncpg và bộ nhớ dựng đối tượng ở Backend, đưa thời gian tải từ mức gần 1,8 giây xuống khoảng nửa giây.",
                "example": "Nhờ lọc nhanh kết hợp bảng game_words (1.688 từ sạch), các màn hình Matching, Hangman và Ngữ pháp phản hồi tức thì khi đổi trình độ từ A1 lên C2.",
            },
        ],
    )

    # ===== PHẦN 6 =====
    add_part(
        doc,
        part_num=6,
        title="PHÒNG LUYỆN 6 KỸ NĂNG, LUYỆN NÓI PHÁT ÂM VÀ ĐỀ THI IELTS (KHOẢNG 1 PHÚT)",
        speech=(
            '"Tiếp theo là Phòng luyện 6 kỹ năng Six-Skill Studio và Speaking Studio 12 chế độ. '
            'Toàn bộ bài tập trong 6 kỹ năng Từ vựng, Ngữ pháp, Nghe, Đọc, Viết, Nói đều lấy trực tiếp từ 1.800 học liệu đã kiểm duyệt xuất bản trong Ngân hàng học liệu Content Bank. '
            'Riêng phần Luyện nói trước đây nút Nghe mẫu hay lỗi gọi TTS và nút Ghi âm hay kẹt quyền micro trên trình duyệt; em đã sửa lại để phát mẫu với 3 tốc độ chậm, chuẩn, nhanh kèm cơ chế dự phòng khi dịch vụ TTS ngoài gián đoạn, và xử lý luồng ghi âm trình duyệt gửi về Backend hoặc AI Service chấm phát âm. '
            'Ngoài ra hệ thống có sẵn khu vực làm bài IELTS 4 kỹ năng, hiện có 1 đề mẫu trong DB nhưng em chủ động giữ chưa xuất bản vì đang chờ tệp âm thanh gốc có bản quyền."'
        ),
        how_it_works=[
            "Six-Skill Studio lọc duy nhất các học liệu đạt trạng thái VERIFIED và PUBLISHED (1.800 bản ghi trong tổng 7.180 bản ghi Content Bank) phân đều 6 kỹ năng và 6 trình độ A1 đến C2.",
            "Speaking Studio 12 chế độ hỗ trợ chọn chủ đề đời sống, xem phiên âm IPA, bật tắt nghĩa tiếng Việt, bấm Nghe mẫu ở tốc độ 0.75x, 1x hoặc 1.25x, và bấm micro Nhấn để ghi âm qua thư viện record / record_web.",
            "Đề thi thử IELTS đã hoàn chỉnh giao diện sitting 4 kỹ năng và trang chấm kết quả band điểm, khóa xuất bản trên bảng ielts_tests (ielts-academic-practice-test-1 mang is_published=False) đúng nguyên tắc bản quyền.",
        ],
        screen_shots=[
            (
                "six_skills.png",
                "Hình 6.1: Phòng luyện 6 kỹ năng Six-Skill Studio theo trình độ A1 đến C2",
                '"Thưa thầy, đây là Phòng luyện 6 kỹ năng, bên trên có 6 thẻ Từ vựng, Ngữ pháp, Nghe, Đọc, Viết, Nói và bộ lọc cấp độ từ A1 đến C2 lấy từ 1.800 học liệu đã xuất bản sạch."',
            ),
            (
                "speaking_practice.png",
                "Hình 6.2: Giao diện Speaking Studio với Nghe mẫu đa tốc độ và nút Ghi âm phát âm",
                '"Thưa thầy, vào tab Nói sẽ thấy câu mẫu kèm phiên âm IPA, ba nút tốc độ 0.75x, 1x, 1.25x bên nút Nghe mẫu và nút Micro ghi âm ở phía dưới."',
            ),
        ],
        qas=[
            {
                "num": 10,
                "q": "Phần Nghe mẫu TTS, Nhận diện giọng nói STT và Chấm phát âm dùng những mô hình AI nào?",
                "short": "Dạ tổng hợp giọng nói (TTS) dùng Piper TTS giọng en_US-lessac-medium kèm kho file thu sẵn; nhận diện giọng nói (STT) hỗ trợ Moonshine, Sherpa-ONNX và Faster-Whisper (base.en, int8); còn chấm phát âm dùng mô hình HuBERT qua bộ quản lý bộ nhớ ModelGateway.",
                "tech": "Ở /tts/synthesize, AI Service ưu tiên tìm file thu sẵn trong /app/data/media rồi mới dùng Piper TTS (22.050 Hz), đồng thời Flutter Web có lớp fallback an toàn nếu dịch vụ ngoài lỗi; phía STT (STTConfig) thiết kế dùng Silero VAD + Moonshine/Sherpa + Faster-Whisper int8 nhưng hiện đang tắt cờ STT_ENABLED=false ở cấu hình demo nhẹ để tiết kiệm RAM, còn HuBERT (facebook/hubert-large-ls960-ft) đăng ký nạp theo nhu cầu và tự giải phóng sau 180 giây rảnh.",
                "example": "Trên Speaking Studio, bạn có thể bấm Nghe mẫu liên tiếp ở 0.75x và 1x để kiểm chứng luồng âm thanh và sử dụng micro trình duyệt ở nút Nhấn để ghi âm.",
            },
            {
                "num": 11,
                "q": "Tại sao phần Đề thi thử IELTS đã có mã nguồn nhưng chưa mở cho học viên vào làm?",
                "short": "Dạ vì đề thi IELTS phần Nghe cần tệp âm thanh gốc chuẩn bản quyền chứ không nên dùng âm thanh tổng hợp thay thế làm sai trải nghiệm thi thật, nên em chủ động giữ cờ is_published bằng False trên đề mẫu duy nhất trong CSDL.",
                "tech": "Giao diện ielts_tests_page, ielts_sitting_page và ielts_result_page cùng bảng ielts_tests và ielts_attempts đều đã xây dựng đầy đủ; khi bổ sung xong tệp âm thanh hợp lệ chỉ cần duyệt xuất bản từ trang Admin IeltsTestsPage.",
                "example": "Trong cơ sở dữ liệu lexilingo_demo, bảng ielts_tests chứa đúng 1 bản ghi ielts-academic-practice-test-1 với is_published=False.",
            },
        ],
    )

    # ===== PHẦN 7 =====
    add_part(
        doc,
        part_num=7,
        title="TRUNG TÂM ĐA PHƯƠNG TIỆN: THƯ VIỆN SÁCH, TIN TỨC, PODCAST, YOUTUBE VÀ ĐỒNG BỘ NGOẠI TUYẾN (KHOẢNG 1,5 PHÚT)",
        speech=(
            '"Ngoài bài học chính khóa, LexiLingo có khu vực Trung tâm Đa phương tiện giúp người học tiếp xúc tiếng Anh thực tế qua 4 kênh: Thư viện 24 đầu sách kinh điển theo trình độ A1 đến C2, Tin tức tiếng Anh phân cấp CEFR, Podcast BBC Learning English và Video YouTube có phụ đề, đi kèm Trung tâm Đồng bộ Ngoại tuyến. '
            'Ở Thư viện sách, trước đây trình duyệt hay bị chặn CORS, lỗi 503 IPv6 từ máy chủ Gutenberg bên ngoài hoặc treo hơn 40 giây; em đã khắc phục hoàn toàn bằng tuyến proxy phía Backend ưu tiên IPv4, đặt giới hạn thời gian 5,5 đến 6,5 giây, dựng ảnh bìa PNG dự phòng bằng Python và nhúng sẵn chương mở đầu của 24 đầu sách tuyển chọn, nên hiện tại sách mở đọc nhanh với 0 lỗi 503."'
        ),
        how_it_works=[
            "Thư viện sách 24 đầu sách (như Grimms' Fairy Tales, Aesop's Fables, Peter Pan, The Wonderful Wizard of Oz): gọi qua proxy Backend (/api/v1/books/proxy/image và /proxy/text) kèm cache Redis lưu lại giúp lần mở thứ hai chỉ tốn 20 đến 47 ms.",
            "Trình đọc sách (Book Reader): hỗ trợ đổi cỡ chữ, đánh dấu trang, đọc phân trang sạch đẹp và chuyển sang Quiz đọc hiểu cuối chương (câu sai tự động đẩy về Sổ lỗi sai).",
            "Tin tức CEFR (News): phân theo 7 chủ đề lớn (Technology, Science, Health, Business, World, Education) kèm câu hỏi kiểm tra đọc hiểu.",
            "Podcast và YouTube: nhóm Podcast từ Beginner (A1-A2) đến Intermediate (B1-B2) hỗ trợ phát nền; chuyên mục YouTube chia 4 tab Khám phá, Đề xuất, Đã lưu và Lịch sử có phụ đề song hành; Trung tâm Đồng bộ Ngoại tuyến cho tải dữ liệu về lưu cục bộ đọc khi mất mạng.",
        ],
        screen_shots=[
            (
                "books_library.png",
                "Hình 7.1: Thư viện 24 đầu sách phân cấp A1 đến C2 tải ảnh bìa đầy đủ qua proxy Backend",
                '"Thưa thầy, đây là Thư viện 24 đầu sách CEFR, cả 4 bìa sách A1 đầu tiên đều hiển thị đầy đủ không còn lỗi 503 hay ô trắng."',
            ),
            (
                "book_reader.png",
                "Hình 7.2: Trình đọc sách Grimms' Fairy Tales kèm phân trang và đánh dấu trang",
                '"Thưa thầy, bấm Bắt đầu đọc là mở ngay nội dung chương truyện rõ chữ như thế này, góc trên phải có nút đánh dấu trang, mục lục và chỉnh cỡ chữ."',
            ),
            (
                "news_list.png",
                "Hình 7.3: Chuyên mục Tin tức tiếng Anh theo chủ đề và cấp độ CEFR",
                '"Thưa thầy, đây là mục Tin tức tiếng Anh gắn nhãn độ khó B1 và phân lọc theo từng chuyên mục thực tế."',
            ),
            (
                "podcast_explore.png",
                "Hình 7.4: Thư viện Podcast luyện nghe BBC Learning English phân cấp A1 đến B2",
                '"Thưa thầy, phần Podcast phân nhóm sẵn Beginner A1-A2 và Intermediate B1-B2 để người học chọn kênh nghe phù hợp."',
            ),
            (
                "youtube_explore.png",
                "Hình 7.5: Học tiếng Anh qua Video YouTube kèm bộ lọc Đề xuất, Đã lưu và Lịch sử",
                '"Thưa thầy, đây là khu vực học qua video YouTube VOA Learning English có lưu lịch sử xem và phụ đề tương tác."',
            ),
        ],
        qas=[
            {
                "num": 12,
                "q": "Vì sao phải mở sách qua proxy của Backend và làm sao chống tấn công SSRF nếu ai đó truyền URL bậy vào proxy?",
                "short": "Dạ mở qua proxy Backend để vượt hạn chế CORS trên trình duyệt Web và bổ sung bộ nhớ đệm Redis cộng fallback nội dung sách; để chống SSRF, lớp safe_http.py kiểm tra danh sách tên miền cho phép (ALLOWED_PROXY_DOMAINS), từ chối mọi dải IP nội bộ/loopback và ghim thẳng IP công cộng khi gọi ra ngoài.",
                "tech": "Hàm validate_public_url chỉ cho phép tải từ các nguồn sách công khai hợp lệ như Gutenberg và Open Library; resolve_pinned_ip ưu tiên IPv4 (AF_INET) trước IPv6 tránh endpoint IPv6 bị 503; còn asyncio.wait_for cắt đứt mọi kết nối nhỏ giọt quá 5,5 giây (ảnh) hoặc 6,5 giây (chữ) để trả về bìa PNG thuần Python hoặc chương sách dự phòng.",
                "example": "Trong kiểm thử thực tế ngày 29/11/2026, sách số 11 tải lần đầu kích hoạt fallback an toàn sau 7,06 giây với đầy đủ nội dung Alice's Adventures in Wonderland và lần mở lại chỉ mất 47,3 ms.",
            },
        ],
    )

    # ===== PHẦN 8 =====
    add_part(
        doc,
        part_num=8,
        title="TRỢ LÝ AI LEXI 9 CHẾ ĐỘ, 68 KỊCH BẢN HỘI THOẠI VÀ LÕI TRACE-CAG KUZUDB (KHOẢNG 2 PHÚT)",
        speech=(
            '"Đây là phần trí tuệ nhân tạo cốt lõi của đồ án: Trợ lý AI Lexi kèm 68 Kịch bản Hội thoại theo tình huống thực tế. '
            'Trước đây khung chat AI Lexi trên bản Web hay bị kẹt trạng thái Đang đồng bộ; em đã nối lại luồng phản hồi streaming thời gian thực đồng bộ theo tài khoản, hỗ trợ 9 chế độ từ Tự động, Trò chuyện, Gia sư, Luyện nói, Ngữ pháp, Viết bài, Dịch thuật đến Nhập vai và Phỏng vấn. '
            'Bên dưới cổng 8001, thay vì chỉ đẩy câu hỏi thô lên LLM, em xây dựng kiến trúc TRACE-CAG trên đồ thị tri thức KuzuDB hơn 15.100 khái niệm: AI Service phân loại ý định, chẩn đoán lỗi sai, truy xuất đồ thị khái niệm ngữ pháp liên quan rồi mới gọi Google Gemini để trả lời song ngữ chính xác theo trình độ A1 đến C2."'
        ),
        how_it_works=[
            "9 chế độ linh hoạt tại màn hình Lexi Chat truyền luồng token SSE trực tiếp qua /api/v1/lexi/stream và lưu trữ lịch sử phiên vào MongoDB.",
            "Lõi TRACE-CAG phối hợp lexi_intent_router, diagnose_node (kiểm tra lỗi, đã bỏ qua gọi mô hình cục bộ qwen khi chạy cloud để sạch log), retrieve trên đồ thị KuzuDB 15.129 khái niệm và generate_node.",
            "Tìm kiếm ngữ nghĩa nâng cấp lên models/gemini-embedding-001 (384 chiều, xóa lỗi 404 text-embedding-004) kèm cơ chế hạ cấp an toàn về hash embedding nếu chạm hạn mức miễn phí.",
            "68 Kịch bản Hội thoại theo chủ đề đời sống (Check-in sân bay, Phỏng vấn xin việc, Gọi món nhà hàng, Khám bệnh) đồng bộ chung từ AI Service để người học nhập vai phản xạ.",
        ],
        screen_shots=[
            (
                "lexi_chat.png",
                "Hình 8.1: Trợ lý AI Lexi 9 chế độ phản hồi song ngữ kèm bảng ví dụ và nút Xem ghi chú",
                '"Thưa thầy, ở đây có thanh 9 chế độ phía trên; khi nhắn hỏi hoặc trò chuyện, Lexi trả lời streaming rất nhanh kèm bảng giải thích tiếng Việt, nút Xem ghi chú và nút Loa phát âm trên góc phải."',
            ),
            (
                "topics_learner.png",
                "Hình 8.2: Danh mục 68 kịch bản hội thoại nhập vai theo chủ đề và trình độ",
                '"Thưa thầy, sang tab Chủ đề là toàn bộ 68 kịch bản nhập vai thực tế như Airport Check-In hay Job Interview được chia theo Sơ cấp, Trung cấp và Nâng cao."',
            ),
        ],
        qas=[
            {
                "num": 13,
                "q": "AI của LexiLingo được đào tạo bằng AI model nào? Nhóm có tự train lại model hay dùng API bên ngoài?",
                "short": "Dạ nhóm em không tự huấn luyện mô hình ngôn ngữ lớn từ đầu mà sử dụng mô hình nền tảng tiền huấn luyện Google Gemini (mặc định mã nguồn gemini-2.0-flash, cấu hình demo gemini-flash-lite-latest) kết hợp đồ thị tri thức riêng TRACE-CAG trên KuzuDB do nhóm tổ chức dữ liệu ngữ cảnh.",
                "tech": "Ngoài Google Gemini làm mô hình sinh ngôn ngữ chính, tầng điều phối hỗ trợ thêm Groq (mặc định qwen/qwen3.6-27b trong groq_key_pool.py) làm nhà cung cấp dự phòng và tùy chọn chạy Ollama cục bộ (lexilingo-qwen3-1.7b) hiện tắt qua cờ OLLAMA_ENABLED=false; còn tri thức sư phạm được chuẩn hóa vào 15.129 nút khái niệm trong KuzuDB.",
                "example": "Khi thầy nhắn vào khung chat Lexi, yêu cầu đi tới AI Service cổng 8001, dùng gemini-flash-lite-latest kết hợp ngữ cảnh KuzuDB để giải thích ngữ pháp hoặc sửa câu cho học viên.",
            },
            {
                "num": 14,
                "q": "Kiến trúc TRACE-CAG trên KuzuDB khác gì với việc lấy câu hỏi gửi thẳng lên ChatGPT hoặc Gemini?",
                "short": "Dạ khác ở chỗ TRACE-CAG đưa thêm trí nhớ sư phạm cá nhân hóa và ngữ cảnh đồ thị vào trước khi gọi Gemini: nó biết trình độ CEFR của bạn là gì, bạn đang hỏi theo chế độ nào và khái niệm ngữ pháp nào liên kết gần nhất, nhờ vậy giải thích đúng trọng tâm hơn và ít lan man.",
                "tech": "Trong generate.py, hàm _personalization_hint gắn các thông tin thật của học viên (learner_facts gồm tên, trình độ, XP, khóa học đang học) lên đầu prompt, kết hợp kết quả truy vấn KuzuDB trong ngưỡng độ trễ kiểm soát rồi mới sinh câu trả lời.",
                "example": "Cùng một câu hỏi phân biệt a và an, với người học A2 có native_language vi, Lexi trả lời ngắn gọn kèm bảng ví dụ a cat / an apple và giải thích nguyên âm/phụ âm bằng tiếng Việt dễ hiểu.",
            },
            {
                "num": 15,
                "q": "Khi dùng Google Gemini bản miễn phí gặp giới hạn quota 429 hoặc người dùng cố tình tiêm nhiễm prompt thì hệ thống xử lý sao?",
                "short": "Dạ em có 3 lớp chắn: QuotaGuard trên Redis giới hạn 30 câu miễn phí một ngày cho mỗi người học, bộ xoay vòng key cùng lùi nhịp tự động khi gặp 429 (chuyển sang hash embedding nếu pre-warm chạm quota), và hàm sanitize_learner_input cộng scrub_sensitive_output lọc prompt đầu vào/đầu ra trong ai_safety.py.",
                "tech": "Hàm enforce_user_quota kiểm soát RPM/RPD ở cổng vào, embedding_service_v3 tự chuyển từ models/gemini-embedding-001 sang hash embedding khi Gemini trả HTTP 429 lúc nạp 15.129 concept, còn SAFE_TUTOR_FALLBACK trả thông báo lịch sự nếu nhà cung cấp ngoài quá tải.",
                "example": "Trong bản kiểm tra log ai_service.err.log ngày 29/11/2026 sau bản vá, hệ thống ghi nhận 0 lỗi 404 embedding và 0 cảnh báo thiếu model cục bộ khi chat trực tiếp với Lexi.",
            },
        ],
    )

    # ===== PHẦN 9 =====
    add_part(
        doc,
        part_num=9,
        title="TIẾN ĐỘ CÁ NHÂN, THÀNH TỰU, BẢNG XẾP HẠNG, CỬA HÀNG, PREMIUM VÀ CÀI ĐẶT (KHOẢNG 1 PHÚT)",
        speech=(
            '"Để duy trì động lực học hằng ngày, hệ thống cung cấp màn hình Tiến độ của tôi, 48 huy hiệu thành tựu, Bảng xếp hạng cộng đồng, mạng xã hội kết bạn, ví Gems cùng Cửa hàng 55 vật phẩm, gói nâng cấp Premium và trang Cài đặt 7 ngôn ngữ. '
            'Ở đợt hoàn thiện cuối, em đã sửa màn hình Tiến độ của tôi để hiển thị đúng XP, chuỗi ngày học và thành tích thật của tài khoản từ PostgreSQL thay vì trả về 0; thu gọn khoảng trống thừa ở Bảng xếp hạng; và hoàn chỉnh giao diện nâng cấp LexiLingo Premium với gói Năm 799.000 VNĐ và gói Tháng 99.000 VNĐ."'
        ),
        how_it_works=[
            "Tiến độ của tôi đồng bộ số tổng XP, số khóa đang học, chuỗi ngày hiện tại, chuỗi dài nhất và biểu đồ tuần trực tiếp từ PostgreSQL.",
            "Hệ thống 48 thành tựu chia thành 11 nhóm độ hiếm Common, Rare, Epic, Legendary tự động mở khóa khi đạt mốc; Cửa hàng có 55 vật phẩm hỗ trợ thanh toán bằng Gems.",
            "Cộng đồng Bạn bè cho gợi ý kết bạn cùng trình độ/ngôn ngữ mục tiêu, theo dõi hoạt động và đua thứ hạng tuần trong Bảng xếp hạng.",
            "LexiLingo Premium hiển thị hai gói 799.000 VNĐ một năm và 99.000 VNĐ một tháng (nút thanh toán Web Beta tạm khóa chủ động chờ cổng RevenueCat trên di động); Cài đặt hỗ trợ 7 ngôn ngữ giao diện và quản lý nhắc nhở.",
        ],
        screen_shots=[
            (
                "progress_ach.png",
                "Hình 9.1: Màn hình Tiến độ của tôi hiển thị XP, chuỗi ngày học và biểu đồ tuần",
                '"Thưa thầy, đây là màn hình Tiến độ của tôi đọc số liệu thật từ PostgreSQL gồm Tổng XP, chuỗi 7 ngày hiện tại, chuỗi dài nhất 12 ngày và biểu đồ tuần."',
            ),
            (
                "achievements.png",
                "Hình 9.2: Bộ sưu tập huy hiệu thành tựu phân nhóm và mức độ hiếm",
                '"Thưa thầy, đây là kho thành tựu phân nhóm theo Khóa học, Bài học, huy hiệu đạt được sáng màu và các mốc chưa đạt hiển thị độ hiếm."',
            ),
            (
                "social_leaderboard.png",
                "Hình 9.3: Khu vực Bạn bè và gợi ý kết bạn theo cùng trình độ",
                '"Thưa thầy, màn hình Cộng đồng giúp tìm bạn bè cùng trình độ, bấm Theo dõi và cập nhật thứ hạng tuần."',
            ),
            (
                "premium_screen.png",
                "Hình 9.4: Giao diện giới thiệu gói nâng cấp LexiLingo Premium trên Web Beta",
                '"Thưa thầy, đây là màn hình LexiLingo Premium hiển thị quyền lợi mở khóa Lexi AI không giới hạn và tải sách offline với gói Năm 799.000 VNĐ và gói Tháng 99.000 VNĐ."',
            ),
            (
                "profile_settings.png",
                "Hình 9.5: Màn hình Cài đặt hỗ trợ 7 ngôn ngữ giao diện và quản lý thông báo",
                '"Thưa thầy, cuối cùng bên phía người học là Cài đặt cho đổi nhanh 7 ngôn ngữ giao diện và bật tắt thông báo nhắc học."',
            ),
        ],
        qas=[
            {
                "num": 16,
                "q": "Nếu trên Web Beta hiện tại nút thanh toán gói Premium đang khóa thì người học nâng cấp hoặc dùng gói Premium như thế nào?",
                "short": "Dạ trên bản Web Beta em khóa nút thanh toán thẻ trực tiếp để nhường luồng mua hàng chính thức qua SDK purchases_flutter (RevenueCat) trên ứng dụng di động Android/iOS, hoặc quản trị viên có thể cấp trạng thái Premium trực tiếp từ phía Admin.",
                "tech": "Trong AI Service, module entitlement_client.py kiểm tra trạng thái Premium từ Backend để miễn giới hạn 30 câu chat AI mỗi ngày khi tài khoản đã được kích hoạt.",
                "example": "Trên Hình 9.4 góc trên trái hiển thị rõ nhãn Web Beta minh bạch thay vì giả lập nút thanh toán thành công.",
            },
            {
                "num": 17,
                "q": "Hệ thống nhắc chuỗi ngày học, gửi Từ vựng của ngày và reset bảng xếp hạng hằng tuần chạy bằng cơ chế nào?",
                "short": "Dạ chạy hoàn toàn tự động theo lịch bằng bộ xử lý nền Celery Worker và Celery Beat định nghĩa trong backend-service/app/core/celery_app.py.",
                "tech": "Celery Beat kích hoạt 11 lịch định kỳ trên Redis broker như send-word-of-day lúc 08:00 UTC, send-streak-alerts lúc 20:00 UTC, scan-fsrs-reminders, auto-league-reset vào 00:05 UTC thứ Hai hằng tuần, và nhóm tác vụ dọn refresh token / log lúc rạng sáng từ 02:15 đến 03:45 UTC.",
                "example": "Nhờ gắn hook _tag_task_with_request_id, mỗi tác vụ chạy ngầm đều mang mã truy vết log riêng giúp quản trị viên dễ kiểm tra khi cần.",
            },
        ],
    )

    # ===== PHẦN 10 =====
    add_part(
        doc,
        part_num=10,
        title="CỔNG QUẢN TRỊ ADMIN CONSOLE VÀ PHÂN KHU SUPER ADMIN (KHOẢNG 2 PHÚT)",
        speech=(
            '"Phía sau ứng dụng người học là cổng Quản trị Admin Console tách biệt ở cổng 5173, xây dựng bằng React và TypeScript cho hai vai trò Admin và Super Admin. '
            'Ở phân khu Admin, người quản trị quản lý toàn bộ người dùng, 6 khóa học và 60 bài học, kho 8.722 từ vựng, Ngân hàng học liệu 7.180 mục đi qua Hàng đợi kiểm duyệt QA Gate nghiêm ngặt, 68 chủ đề hội thoại AI và màn hình Giám sát tài nguyên thời gian thực. '
            'Còn ở phân khu Super Admin tại đường dẫn /super, em vừa bổ sung API sức khỏe MongoDB và Redis cho AI Service để hiển thị đồng thời 5 kết nối xanh cùng danh sách mô hình AI thực tế, đồng thời bảo vệ khóa quản trị AI thông qua proxy Backend."'
        ),
        how_it_works=[
            "Admin Dashboard và Content Analytics hiển thị KPI người dùng, biểu đồ tăng trưởng 30 ngày, Engagement DAU/WAU/MAU, phễu khóa học và Ma trận độ phủ CEFR A1 đến C2.",
            "Content Bank và Content QA Queue cô lập hoàn toàn 5.380 bản ghi nháp (DRAFT / NEEDS_REVIEW) khỏi 1.800 học liệu đã xác minh và xuất bản (VERIFIED / PUBLISHED) kèm lịch sử kiểm toán ContentBankAuditLog.",
            "Vocabulary Management hỗ trợ tìm kiếm, lọc QA, chuyển đổi DB với Staging Catalog và Import/Export CSV; Conversation Topics đồng bộ đủ 68 kịch bản với AI Service.",
            "System Monitoring đo CPU, Memory, Disk, Network I/O, biểu đồ DB và cảnh báo màu khi RAM vượt ngưỡng 90%; Super Admin Dashboard theo dõi sức khỏe đồng thời Backend API, AI Service, PostgreSQL, MongoDB connected và Redis connected.",
        ],
        screen_shots=[
            (
                "admin_login_new.png",
                "Hình 10.1: Màn hình đăng nhập Admin Console với thông số A1-C2, 6 Skills và TRACE-CAG",
                '"Thưa thầy, chuyển sang tab http://127.0.0.1:5173 là màn hình Đăng nhập Admin Console hiển thị đúng thông số nền tảng thực tế của hệ thống."',
            ),
            (
                "admin_overview.png",
                "Hình 10.2: Dashboard Tổng quan KPI và biểu đồ tăng trưởng người dùng 30 ngày",
                '"Thưa thầy, sau khi đăng nhập tài khoản Quản trị sẽ thấy ngay KPI người dùng, khóa học, DAU, 48 thành tựu cùng biểu đồ tăng trưởng và phễu khóa học."',
            ),
            (
                "admin_users_new.png",
                "Hình 10.3: Màn hình Quản lý Người dùng hiển thị vai trò, XP, Streak và bộ lọc",
                '"Thưa thầy, đây là bảng Quản lý Người dùng cho thấy rõ vai trò User hay Super Admin, điểm XP 1.980 và chuỗi 8 ngày của Lexi Demo Learner khớp hoàn toàn với bên Web Học viên."',
            ),
            (
                "admin_courses.png",
                "Hình 10.4: Màn hình Quản lý 6 khóa học CEFR từ A1 đến C2",
                '"Thưa thầy, ở mục Courses là đầy đủ 6 khóa A1 đến C2, mỗi khóa 10 bài học đều đang ở trạng thái Published và cho phép Import hoặc Export CSV."',
            ),
            (
                "admin_vocabulary.png",
                "Hình 10.5: Màn hình Quản lý Kho từ vựng kèm bộ lọc kiểm duyệt QA",
                '"Thưa thầy, mục Vocabulary cho lọc theo CEFR, chủ đề, trạng thái QA, xuất bản và đối chiếu Audit nguồn trước khi đưa ra cho người học."',
            ),
            (
                "admin_content_bank.png",
                "Hình 10.6: Vòng đời Ngân hàng học liệu Content Bank tách biệt Draft và Published",
                '"Thưa thầy, đây là Ngân hàng học liệu đa kỹ năng Content Bank: cột bên trái thể hiện rõ 5.380/5.500 mục Draft đang giữ lại, chỉ 1.800 mục Verified và Published mới được mở ra ngoài."',
            ),
            (
                "admin_content_qa.png",
                "Hình 10.7: Hàng đợi kiểm duyệt chất lượng Content QA Queue",
                '"Thưa thầy, biên tập viên vào Content QA Queue để duyệt sửa hoặc từ chối từng học liệu trước khi bấm xuất bản."',
            ),
            (
                "admin_dashboard.png",
                "Hình 10.8: Trang Content Analytics hiển thị Ma trận độ phủ CEFR A1-C2",
                '"Thưa thầy, trang Content Analytics vẽ ma trận độ phủ từng kỹ năng Vocabulary, Sentences, Grammar trên cả 6 cấp độ A1 đến C2."',
            ),
            (
                "admin_topics.png",
                "Hình 10.9: Màn hình Quản lý 68 kịch bản hội thoại AI đồng bộ từ AI Service",
                '"Thưa thầy, đây là màn hình Quản lý 68 Chủ đề hội thoại đồng bộ trực tiếp với AI Service cho phép tạo mới hoặc sửa ngay trên Admin."',
            ),
            (
                "admin_monitoring_top.png",
                "Hình 10.10: Giám sát hệ thống thời gian thực đo CPU, Memory, Disk và Network I/O",
                '"Thưa thầy, ở trang System Monitoring phần trên hiển thị biểu đồ 30 mẫu CPU, RAM, ổ đĩa và lưu lượng mạng."',
            ),
            (
                "admin_monitoring.png",
                "Hình 10.11: Kiểm tra Service Health, Database Overview và AI Service Metrics",
                '"Thưa thầy, kéo xuống dưới là sức khỏe PostgreSQL, Redis, AI Service và Backend; khi RAM máy trạm vượt 90% lúc mở đồng thời nhiều tiến trình, thẻ cảnh báo tự bật màu đỏ/vàng để vận hành viên nhận biết ngay."',
            ),
            (
                "super_admin_dashboard.png",
                "Hình 10.12: Bảng điều khiển Super Admin hiển thị 5 kết nối xanh và danh sách AI Models",
                '"Thưa thầy, sang khu vực Super Dashboard (/super) sẽ thấy cả 5 thành phần Backend API, AI Service, PostgreSQL, MongoDB và Redis đều báo kết nối xanh, cùng bảng AI Models bên phải."',
            ),
        ],
        qas=[
            {
                "num": 18,
                "q": "Làm sao em chắc chắn 5.380 học liệu bản nháp trong Content Bank không bị lọt nhầm sang màn hình người học?",
                "short": "Dạ em chặn cứng ngay trong câu truy vấn SQL của Backend: mọi API phục vụ người học như Six-Skill Studio và Mini-game đều lọc bắt buộc hai điều kiện đồng thời là đã kiểm định VERIFIED và đã xuất bản PUBLISHED, đồng thời ghi vết kiểm toán ở bảng ContentBankAuditLog.",
                "tech": "Trong content_bank_items có hai cột độc lập là qa_status và publication_status; chỉ sau khi Admin bấm Approve rồi Publish trên màn hình Content Bank hoặc QA Queue thì bản ghi mới qua cổng lọc để hiển thị ở bảng người học.",
                "example": "Trên Hình 10.6 và Hình 10.8, giao diện Admin phân tách minh bạch 1.800 Verified / Published phục vụ người học khỏi hàng nghìn bản nháp đang chờ rà soát.",
            },
            {
                "num": 19,
                "q": "Trình duyệt React Admin có giữ khóa quản trị AI_ADMIN_API_KEY để gọi sang AI Service không? Bảo mật bằng cách nào?",
                "short": "Dạ tuyệt đối không giữ trên trình duyệt ạ. Mọi yêu cầu từ React Admin gửi sang AI Service (như chỉnh chủ đề hội thoại hoặc lấy cấu hình AI Chat) đều đi qua proxy trung gian admin_ai_proxy ở Backend, Backend kiểm tra JWT vai trò Super Admin xong mới tự gắn khóa X-Admin-Api-Key từ phía máy chủ.",
                "tech": "Nhờ tuyến admin_ai_proxy, mã JavaScript tải xuống trình duyệt Admin chỉ cần gửi JWT đăng nhập như thông thường; kể cả người dùng mở DevTools kiểm tra Network trên trình duyệt cũng không thể thấy khóa AI_ADMIN_API_KEY hay GEMINI_API_KEY.",
                "example": "Ngoài ra hệ thống React Admin còn bọc lớp RequireAuth và RequireRole ở App.tsx nên tài khoản user thường vào đường dẫn /admin hoặc /super sẽ bị chặn ngay.",
            },
            {
                "num": 20,
                "q": "Khi thầy mở tab /super/ai-models trên Admin Console thấy liệt kê Gemini 2.0 Flash, Whisper Base, Piper TTS, TRACECAG thì có phải tất cả đều đang chạy hết trên máy demo này không?",
                "short": "Dạ em xin trả lời trung thực là không chạy hết toàn bộ cùng lúc trên máy demo nhẹ ạ: trên hệ thống đang bật trực tiếp Google Gemini Cloud API và TRACE-CAG KuzuDB, TTS có dự phòng cục bộ, còn các mô hình nặng chạy CPU cục bộ như STT Whisper/Moonshine và Ollama cục bộ đang được tắt chủ động bằng cờ STT_ENABLED=false và OLLAMA_ENABLED=false.",
                "tech": "Ở /super/ai-models, phần Service Connections phía trên lấy dữ liệu trực tiếp từ API /health của AI Service xác nhận kết nối sống tới KuzuDB, MongoDB và Redis; còn trên trang Super Dashboard (/super) em đã ghi rõ nhãn Flag-Gated cho STT Service để phân biệt minh bạch giữa phần đang hoạt động và phần khóa cờ.",
                "example": "Nhờ dùng cờ bật tắt trong ai-service/api/core/config.py, máy trạm thông thường không cần GPU vẫn khởi động đầy đủ toàn bộ đồ án chỉ bằng một câu lệnh demo.",
            },
        ],
    )

    # ===== PHẦN 11 =====
    add_part(
        doc,
        part_num=11,
        title="TỔNG KẾT SỬA LỖI, KẾT QUẢ KIỂM THỬ THỰC TẾ VÀ KẾT THÚC BẢO VỆ (KHOẢNG 1 PHÚT)",
        speech=(
            '"Để đảm bảo hệ thống vận hành ổn định nhất cho buổi bảo vệ hôm nay, trong ngày 29/11 em đã rà soát toàn diện cả Web Người học, Web Admin, Backend và AI Service rồi xử lý dứt điểm mọi lỗi phát sinh: từ sửa kẹt proxy sách 42 giây và lỗi 503 Gutenberg, thêm Redis cache đưa API thống kê kho từ từ 2,84 giây xuống 28,3 ms, đổi embedding sang models/gemini-embedding-001 xóa sạch lỗi 404, loại bỏ cảnh báo gọi nhầm mô hình cục bộ, nâng độ tương phản màn hình Đăng nhập mùa đông, đến đồng bộ trạng thái MongoDB và thông số thực tế trên Admin. '
            'Sau lần sửa cuối cùng, toàn bộ các tầng kiểm thử tự động, API trực tiếp và kiểm thử E2E trên trình duyệt Chrome đều vượt qua với 0 lỗi console và 0 lỗi HTTP. '
            'Về hạn chế còn tồn tại và hướng phát triển tiếp theo, em xin ghi nhận ba điểm: hoàn tất rà soát lô học liệu và từ vựng nháp để đưa lên cơ sở dữ liệu chính thức, bổ sung âm thanh bản quyền cho đề thi thử IELTS mẫu, và mở các tính năng cần hạ tầng bổ sung như đàm thoại song công Voice Duplex cùng cổng thanh toán RevenueCat trên di động. Em xin hết phần trình bày, thầy có cần em mở trực tiếp màn hình hay kiểm tra sâu phần nào thì em xin thao tác ngay ạ."'
        ),
        how_it_works=[
            "Kiểm thử tự động sau bản sửa cuối ngày 29/11/2026: Backend đạt 230/230 ở 8 bộ test trọng tâm, AI Service đạt 1.057/1.057, Admin Console build sạch và đạt 73/73 Vitest, Flutter đạt 0 lỗi phân tích tĩnh và 45/45 test mục tiêu.",
            "Đo đạc trực tiếp cổng 8000 và 8001: proxy ảnh sách 20,4 đến 25,7 ms warm; proxy văn bản sách 7,06 giây cold fallback và 47,3 ms warm; duyệt sách A1 33,9 ms warm; thống kê từ vựng Admin 28,3 ms warm; AI Service /health trả 3/3 kết nối connected; Lexi Chat HTTP 200 kèm 0 lỗi embedding 404 trong log.",
            "Kiểm thử Chrome thật trên cả hai cổng 5174 và 5173 ghi nhận 0 lỗi console và 0 phản hồi HTTP từ 400 trở lên.",
        ],
        screen_shots=[],
        extra_table=(
            "Bảng 11.1: Tổng hợp kết quả kiểm thử tự động, đo lường API và trình duyệt Chrome ngày 29/11/2026",
            ["Hạng mục kiểm định", "Phạm vi kiểm tra thực tế", "Kết quả xác nhận sau lần sửa cuối"],
            [
                ["Backend Service Pytest", "8 bộ test trọng tâm (Sách, Safe HTTP, Từ vựng, Health, QA Gate, Admin Content, 6 Kỹ năng, Mini-game)", "230 passed, 0 failed (30,03 giây; 1 cảnh báo quyền thư mục cache)"],
                ["AI Service Pytest", "Toàn bộ bộ kiểm thử pytest của ai-service", "1.057 passed, 0 failed (77,41 giây)"],
                ["Admin Console React", "pnpm run build:check và Vitest trên 14 tệp test", "Build đạt (3,60 giây), Vitest 73/73 passed (6,55 giây)"],
                ["Flutter Web và Phân tích tĩnh", "flutter analyze, flutter test trên 4 mục tiêu và build release web", "0 lỗi phân tích tĩnh; 45/45 test đạt; build Web release thành công"],
                ["Live API cổng 8000 và 8001", "Proxy sách, browse A1, staging-summary, content-bank/coverage, AI health, Lexi chat", "Proxy văn bản 7,06s cold / 47,3 ms warm; browse A1 33,9 ms warm; staging 28,3 ms warm; AI health 3/3 connected; Lexi HTTP 200; 0 lỗi 404"],
                ["Chrome E2E hai cổng Web", "Learner Web (:5174) và Admin Console (:5173) trên Chrome", "0 console error; 0 phản hồi HTTP từ 400 trở lên hoặc 503"],
                ["CSDL Demo so với CSDL Gốc", "Đối chiếu trực tiếp lexilingo_demo và lexilingo", "Demo có 79 bảng, 6 khóa, 60 bài, 8.722 từ, 1.688 từ game, 7.180 Content Bank; CSDL gốc giữ nguyên 15 từ và 34 tài khoản"],
            ],
            [2000, 3100, 3971],
        ),
        qas=[
            {
                "num": 21,
                "q": "Khi đưa sản phẩm lên server thực tế phục vụ hàng nghìn người dùng đồng thời thì kiến trúc Docker triển khai và mở rộng thế nào?",
                "short": "Dạ hệ thống đã đóng gói sẵn trong docker-compose.yml gồm Nginx 1.27 Alpine đứng đầu làm cổng API gateway với SSL Let's Encrypt, tự động điều hướng cân bằng tải least_conn sang nhiều bản sao Backend, nâng pool kết nối PostgreSQL từ 20 lên 100 kết nối chính cộng 50 dự phòng và dùng Redis AOF plus MongoDB Atlas.",
                "tech": "Trong backend-service/app/core/config.py, khi APP_ENV=production hệ thống kích hoạt effective_pool_size=100 và effective_max_overflow=50, siết chặt bảo mật CORS và SECRET_KEY, chạy lệnh tăng replica (--scale backend-service=2) sau Nginx và tách các tác vụ nền sang Celery Worker.",
                "example": "Ngay trong docker-compose.yml đã khai báo rõ ràng từng giới hạn tài nguyên và healthcheck cho gateway, postgres, mongodb, redis và backend-service để vận hành ổn định 24/7.",
            },
        ],
    )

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
        if "<" in txt or ">" in txt:
            errors.append(f"Found placeholder bracket in {loc}: {txt[:80]}")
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
