# -*- coding: utf-8 -*-
"""Generate and validate the thesis defense Q&A handbook (.docx) for LexiLingo.

Contains 28 structured technical Q&As across 6 chapters plus 3 lookup tables.
Each question provides:
1. Spoken short answer (15-20 seconds) for live committee delivery
2. Detailed technical explanation grounded strictly in the codebase
3. Real concrete example in LexiLingo (tables, models, endpoints, measured telemetry)

Enforces 100% skillbaocao Word formatting rules:
- A4 (21.0 x 29.7 cm), margins Top 2.0 cm, Bottom 2.5 cm, Left 3.0 cm, Right 2.0 cm
- Times New Roman everywhere (16pt Bold H1, 14pt Bold H2, 14pt Italic H3, 13pt body)
- Line spacing 1.5, justified body paragraphs with 1.27 cm first-line indent
- Bullet lists use '- ' only, bold=False on all runs, 0 indent, never combined with numbering
- Zero '&', zero backticks, zero 'USD' (always VNĐ), zero 'Tech'/'KTV', zero Roman numerals in headings
- All tables uniform 16.0 cm (9071 dxa), plain white background, bold=False, 10pt, black single borders
- Centered automatic PAGE field in footer
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

OUTPUT_DOCX = Path(
    r"D:\LexiLingo\LexiLingo\docs\academic-report\Cam_Nang_Hoi_Dap_Bao_Ve_Do_An_LexiLingo.docx"
)

BLACK = RGBColor(0x00, 0x00, 0x00)
TABLE_WIDTH_DXA = 9071  # 16.0 cm = 21.0 - 3.0 - 2.0 cm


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
        raise ValueError(f"Forbidden role token found in text: {text}")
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


def add_qa_item(
    doc: Document,
    *,
    num: int,
    question: str,
    short_answer: str,
    explanation: list[str],
    example: str,
) -> None:
    add_heading_2(doc, f"Câu {num}: {question}")
    add_prose(doc, f"Trả lời nhanh khi bảo vệ: {short_answer}")
    for line in explanation:
        add_bullet(doc, line)
    add_bullet(doc, f"Ví dụ thực tế trong đồ án LexiLingo: {example}")


def build_document() -> Document:
    doc = Document()
    _configure_styles(doc)
    _configure_page_and_footer(doc)

    # ===== TRANG MỞ ĐẦU =====
    header_blocks = [
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ TP.HCM (HUTECH)", 14, True, False),
        ("KHOA CÔNG NGHỆ THÔNG TIN", 14, True, False),
        ("", 13, False, False),
        ("CẨM NANG CÂU HỎI PHẢN BIỆN VÀ GIẢI THÍCH KỸ THUẬT BẢO VỆ ĐỒ ÁN", 16, True, False),
        ("ĐỀ TÀI: HỆ THỐNG HỌC TIẾNG ANH TÍCH HỢP TRÍ TUỆ NHÂN TẠO – LEXILINGO", 15, True, False),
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
    ]
    for line in meta_lines:
        add_prose(doc, line, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

    add_prose(
        doc,
        "Tài liệu này tổng hợp 28 câu hỏi kỹ thuật thường gặp nhất khi giảng viên phản biện hoặc Hội đồng đặt câu hỏi trực tiếp về đồ án LexiLingo. Mỗi câu hỏi gồm ba phần rõ ràng: câu trả lời nói nhanh gọn trong 15 đến 20 giây, phần giải thích chuyên sâu dựa đúng trên mã nguồn thực tế, và ví dụ cụ thể kèm tên tệp, bảng dữ liệu, mô hình AI hoặc số liệu đã kiểm chứng trong dự án.",
    )
    add_prose(
        doc,
        "Ba quy tắc trả lời trước Hội đồng: nói thẳng vào trọng tâm trước rồi mới đi vào chi tiết; luôn phân biệt trung thực thành phần nào đang bật chạy trực tiếp với thành phần nào đang khóa cờ chờ hạ tầng mở rộng; và sẵn sàng mở ngay màn hình hoặc tệp cấu hình tương ứng nếu giảng viên muốn kiểm tra sâu.",
    )

    # ===== CHƯƠNG 1 =====
    add_heading_1(doc, "CHƯƠNG 1: LƯU TRỮ DỮ LIỆU VÀ CƠ SỞ DỮ LIỆU (CÂU 1 ĐẾN CÂU 5)", page_break_before=True)
    add_simple_table(
        doc,
        "Bảng 1.1: Tổng hợp 5 tầng lưu trữ dữ liệu thực tế trong hệ thống LexiLingo",
        ["Công nghệ lưu trữ", "Dịch vụ kết nối", "Dữ liệu đảm nhiệm chính", "Quy mô / Cấu hình đã kiểm chứng"],
        [
            ["PostgreSQL 16 (postgres:16-alpine)", "Backend FastAPI (:8000) qua SQLAlchemy Async và asyncpg", "Người dùng, vai trò RBAC, khóa học, đơn vị, bài học, từ vựng, lịch sử FSRS, game, thành tựu, ví Gems, bài thi IELTS, Content Bank", "79 bảng công khai; lexilingo_demo có 8.722 từ vựng, 7.180 Content Bank; Production pool_size 100"],
            ["MongoDB 7.0 (mongo:7.0)", "AI Service (:8001) qua Motor Async", "Phiên chat Trợ lý AI Lexi, tin nhắn hội thoại 68 chủ đề và nhật ký suy luận AI", "Docker container lexilingo-mongodb giới hạn RAM 512 MB, cache WiredTiger 0.25 GB"],
            ["Redis 7 (redis:7-alpine)", "Backend dùng DB 0; AI Service dùng DB 1", "Cache API, thu hồi JWT blacklist, đếm Quota RPM/TPM/RPD, xoay vòng khóa API và hàng đợi Celery", "Cấu hình AOF bật bền vững, maxmemory 512 MB, chính sách allkeys-lru"],
            ["KuzuDB (Đồ thị nhúng cục bộ)", "AI Service (:8001) qua KUZU_DB_PATH", "Đồ thị tri thức ngữ pháp, từ vựng, quan hệ liên kết khái niệm phục vụ TRACE-CAG", "Đã nạp sẵn 15.129 khái niệm và pre-warm vector embedding khi khởi động"],
            ["Lưu trữ phía Client (Flutter Web và Mobile)", "Ứng dụng Flutter (:5174)", "Access/Refresh JWT, cấu hình theme/ngôn ngữ, dữ liệu học ngoại tuyến SQLite/Cache", "flutter_secure_storage, shared_preferences, sqflite_common_ffi_web, flutter_cache_manager"],
        ],
        [1800, 1900, 2900, 2471],
    )

    add_qa_item(
        doc,
        num=1,
        question="Hệ thống LexiLingo đang lưu trữ dữ liệu bằng những gì?",
        short_answer="Dạ thưa thầy, hệ thống của em lưu trữ dữ liệu theo kiến trúc đa mô hình gồm 4 lớp phía máy chủ là PostgreSQL 16, MongoDB 7.0, Redis 7 và đồ thị tri thức nhúng KuzuDB, kết hợp bộ lưu trữ bảo mật và cache ngoại tuyến ngay trên ứng dụng Flutter ở phía người học.",
        explanation=[
            "PostgreSQL 16 đóng vai trò cơ sở dữ liệu quan hệ trung tâm cho Backend FastAPI (:8000), sử dụng trình điều khiển bất đồng bộ postgresql+asyncpg cùng SQLAlchemy Async để lưu 79 bảng có ràng buộc khóa ngoại chặt chẽ như người dùng, phân quyền RBAC, lộ trình học, từ vựng, lịch sử ôn tập FSRS, kết quả mini-game, thành tựu và ngân hàng học liệu.",
            "MongoDB 7.0 đóng vai trò kho tài liệu phi cấu trúc cho AI Service (:8001), lưu toàn bộ các phiên trò chuyện với Trợ lý AI Lexi, tin nhắn hội thoại 68 chủ đề và nhật ký tương tác AI vì kích thước hội thoại linh hoạt và có cấu trúc lồng nhau.",
            "Redis 7 tách thành hai phân vùng logic độc lập: Redis DB 0 phục vụ Backend làm bộ nhớ đệm các API đọc nhiều (như danh sách sách, thống kê kho từ), lưu danh sách JWT bị thu hồi khi đăng xuất và làm message broker cho Celery; Redis DB 1 phục vụ AI Service đếm giới hạn tốc độ RPM/TPM/RPD của từng người dùng và xoay vòng API key.",
            "KuzuDB là cơ sở dữ liệu đồ thị nhúng chạy trực tiếp trong AI Service theo đường dẫn KUZU_DB_PATH, chứa mạng lưới khái niệm ngữ pháp và từ vựng giúp truy xuất ngữ cảnh đa bước mà không phải truy vấn SQL phức tạp.",
            "Trên thiết bị hoặc trình duyệt người học (Flutter), Access/Refresh JWT được giữ bằng flutter_secure_storage, tùy chọn giao diện bằng shared_preferences, còn sách và từ vựng học ngoại tuyến lưu qua sqflite / sqflite_common_ffi_web và flutter_cache_manager.",
        ],
        example="Khi bạn hoàn thành một ván Đoán chữ (Hangman), Backend ghi điểm XP và lịch sử từ đã chơi vào bảng game_sessions và users trong PostgreSQL; còn khi bạn nhắn tin hỏi Lexi về thì quá khứ đơn, tin nhắn và phản hồi stream được ghi xuống MongoDB qua lexi_chat_service.py và đồng thời cập nhật bộ đếm quota lượt dùng hằng ngày trên Redis DB 1.",
    )

    add_qa_item(
        doc,
        num=2,
        question="Vì sao em không dùng một cơ sở dữ liệu duy nhất như PostgreSQL cho tất cả mà phải chia ra cả PostgreSQL, MongoDB, Redis và KuzuDB?",
        short_answer="Dạ thưa thầy, em chia theo đặc thù từng loại dữ liệu để tối ưu hiệu năng và tránh nghẽn cổ chai: dữ liệu giao dịch cần toàn vẹn quan hệ vào PostgreSQL, hội thoại văn bản dài linh hoạt vào MongoDB, dữ liệu đếm tốc độ cao và cache hết hạn tự động vào Redis, còn truy vấn liên kết khái niệm AI vào đồ thị KuzuDB.",
        explanation=[
            "Dữ liệu học tập như ví Gems, mở khóa bài học hay kiểm duyệt QA Gate đòi hỏi tính toàn vẹn ACID và ràng buộc khóa ngoại chặt chẽ nên PostgreSQL là lựa chọn chuẩn xác nhất.",
            "Lịch sử chat AI Lexi mang nhiều trường mở rộng thay đổi theo từng chế độ như corrections, linked_concepts, suggested_practice, scores hay story_context; lưu dạng JSON document trong MongoDB giúp đọc ghi theo trang cursor nhanh hơn và không làm phình bảng quan hệ của Backend.",
            "Những tác vụ như kiểm tra token đăng xuất (blacklist), đếm số lượt chat miễn phí 30 câu một ngày (lexi.chat.free_tier) hay cache bìa sách PNG có thời gian sống TTL (ví dụ 60 giây hoặc 86.400 giây) đòi hỏi tốc độ RAM tính bằng mili-giây và tự xóa khi hết hạn, điều mà Redis đáp ứng tự nhiên hơn đĩa cứng SQL.",
            "KuzuDB giúp AI Service thực hiện tìm kiếm lan tỏa trên 15.129 nút khái niệm ngữ pháp ngay trong bộ nhớ tiến trình mà không tốn thêm vòng lặp mạng sang máy chủ cơ sở dữ liệu rời.",
        ],
        example="API GET /api/v1/vocabulary/admin/staging-summary trước khi có cache Redis mất 2.837,9 ms vì phải tổng hợp dữ liệu PostgreSQL và quét tập tin đĩa; sau khi lưu cache vào Redis với thời gian sống 60 giây (khóa vocab:admin:staging_summary:v1), các lần gọi sau chỉ mất 28,3 ms.",
    )

    add_qa_item(
        doc,
        num=3,
        question="Vì sao lại có hai cơ sở dữ liệu PostgreSQL là lexilingo và lexilingo_demo? Dữ liệu học viên cũ có bị mất khi chạy demo không?",
        short_answer="Dạ không hề bị mất ạ. Cơ sở dữ liệu gốc lexilingo vẫn giữ nguyên toàn vẹn 34 tài khoản người dùng hiện hữu sau khi sao lưu pg_dump, còn em dựng riêng cơ sở dữ liệu cô lập lexilingo_demo để chạy thử nghiệm và bảo vệ đồ án mà không chạm vào dữ liệu gốc.",
        explanation=[
            "Trong tệp scripts/start-demo.ps1, tham số -DbMode demo tự động ánh xạ chuỗi kết nối DATABASE_URL sang cơ sở dữ liệu lexilingo_demo ở bộ nhớ tiến trình mà tuyệt đối không sửa tệp .env gốc.",
            "Toàn bộ việc nạp 8.722 từ vựng, 1.688 từ game, 7.180 học liệu Content Bank, 6 khóa học A1 đến C2 và tài khoản mẫu demo.learner / demo.admin đều chạy trên lexilingo_demo để trình chiếu mượt mà.",
            "Cơ sở dữ liệu gốc lexilingo vẫn nguyên vẹn 15 từ vựng, 44 game_words và 34 tài khoản người dùng trước đây, sẵn sàng cho bước nhập dữ liệu chính thức sau khi người quản trị phê duyệt bản sao lưu pg_dump.",
        ],
        example="Khi khởi động demo bằng lệnh start-demo.ps1 -DbMode demo -SkipSeed, công cụ kiểm tra sức khỏe và trang Super Admin Console làm việc hoàn toàn trên lexilingo_demo; nếu dùng lại môi trường thật chỉ cần chuyển tham số -DbMode live là Backend trỏ lại đúng DATABASE_URL trong .env.",
    )

    add_qa_item(
        doc,
        num=4,
        question="Cấu trúc 79 bảng PostgreSQL được quản lý thay đổi bằng gì và hai dịch vụ Backend với AI Service có dùng chung bảng PostgreSQL không?",
        short_answer="Dạ toàn bộ cấu trúc bảng được quản lý bằng hệ thống migration Alembic đi kèm SQLAlchemy ORM. Hai dịch vụ Backend và AI Service không tự ý truy vấn chéo trực tiếp vào bảng PostgreSQL của nhau, mà giao tiếp qua API nội bộ có xác thực token và cơ chế ngắt mạch.",
        explanation=[
            "Khi bổ sung bảng mới hoặc thêm cột (như cột QA Gate trên content_bank_items hay bảng lưu kết quả đánh giá), Backend dùng các tập tin phiên bản Alembic để nâng cấp hoặc hạ cấp lược đồ có thể kiểm soát được.",
            "Theo nguyên tắc tách ranh giới dịch vụ, chỉ Backend (:8000) sở hữu kết nối trực tiếp tới 79 bảng PostgreSQL.",
            "Khi AI Service (:8001) cần lấy thông tin hồ sơ người học (Learner State) hoặc kiểm tra quyền gói Premium (entitlement_client.py), AI Service gọi HTTP nội bộ sang /api/v1/internal của Backend với cơ chế giới hạn thời gian kết nối chặt chẽ (LEARNER_STATE_DEADLINE_MS mặc định 40 ms) và circuit breaker tự ngắt sau 5 lỗi liên tiếp để tránh kéo sập luồng chat.",
        ],
        example="Mỗi khi người dùng hỏi Lexi trong chế độ Gia sư, AI Service gọi API kiểm tra quyền Premium (is_premium) sang Backend để quyết định có áp dụng giới hạn 30 lượt miễn phí mỗi ngày hay không, thay vì mở thêm kết nối PostgreSQL từ AI Service.",
    )

    add_qa_item(
        doc,
        num=5,
        question="Dữ liệu trên phía trình duyệt Web và di động Flutter (như token đăng nhập, từ vựng ngoại tuyến, cài đặt) được lưu thế nào?",
        short_answer="Dạ trên ứng dụng Flutter, em phân loại lưu theo mức độ nhạy cảm: token đăng nhập lưu bằng flutter_secure_storage, cài đặt giao diện và ngôn ngữ lưu bằng shared_preferences, còn sách và gói học ngoại tuyến dùng SQLite và bộ nhớ đệm tập tin.",
        explanation=[
            "Access Token và Refresh Token không lưu dạng văn bản thô dễ rò rỉ mà qua lớp trừu tượng flutter_secure_storage trên các nền tảng hỗ trợ.",
            "Các thiết lập nhẹ như ngôn ngữ giao diện (7 ngôn ngữ), chủ đề Giáng sinh Mùa Đông (isChristmasWinter) hay trạng thái đã hoàn thành Onboarding lưu trong shared_preferences để khôi phục tức thì ngay lúc mở app.",
            "Dữ liệu đọc ngoại tuyến như nội dung sách đã tải hay ảnh bìa được quản lý qua sqflite (cùng sqflite_common_ffi_web cho Flutter Web) và flutter_cache_manager, đồng bộ lại qua màn hình Trung tâm đồng bộ ngoại tuyến.",
        ],
        example="Khi bạn đăng nhập tài khoản demo.learner@lexilingo.dev trên trình duyệt Chrome rồi bấm phím F5 tải lại trang, phiên làm việc không bị văng ra màn hình đăng nhập nhờ token và trạng thái phiên được đọc lại an toàn trước khi gọi API /api/v1/users/me.",
    )

    # ===== CHƯƠNG 2 =====
    add_heading_1(doc, "CHƯƠNG 2: TRÍ TUỆ NHÂN TẠO, MÔ HÌNH AI VÀ LÕI TRACE-CAG (CÂU 6 ĐẾN CÂU 11)", page_break_before=True)
    add_simple_table(
        doc,
        "Bảng 2.1: Tổng hợp các mô hình AI và công cụ xử lý trong AI Service (cổng 8001)",
        ["Chức năng AI", "Mô hình / Công nghệ trong mã nguồn", "Chế độ chạy hiện tại trên Demo", "Cơ chế dự phòng (Fallback)"],
        [
            ["Sinh hội thoại, Gia sư và Giải thích ngữ pháp", "Google Gemini (mặc định mã nguồn gemini-2.0-flash; .env demo gemini-flash-lite-latest) và Groq (qwen/qwen3.6-27b)", "Chạy qua Cloud API (Google Gemini); Ollama cục bộ (lexilingo-qwen3-1.7b) tắt qua OLLAMA_ENABLED=false", "Xoay vòng API key trên Redis; hạ sang extractive / SAFE_TUTOR_FALLBACK nếu chạm hạn mức"],
            ["Embedding tìm kiếm ngữ nghĩa (384 chiều)", "models/gemini-embedding-001 (thay cho text-embedding-004 đã ngừng) và sentence-transformers/all-MiniLM-L6-v2", "Gọi Google Gemini Embedding API lúc khởi động và truy vấn", "Tự động chuyển sang hash embedding tất định khi chạm quota 429 trên batch 15.129 khái niệm"],
            ["Đồ thị tri thức ngữ cảnh (Knowledge Graph)", "TRACE-CAG kết hợp đồ thị KuzuDB cục bộ (15.129 khái niệm)", "Chạy trực tiếp trong tiến trình AI Service qua KUZU_DB_PATH", "Bỏ qua chặng vector nếu vượt ngân sách thời gian (retrieve budget) để giữ độ trễ ổn định"],
            ["Tổng hợp giọng nói (TTS)", "Piper TTS (en_US-lessac-medium, 22050 Hz) và kho âm thanh thu sẵn", "Ưu tiên đọc tập tin cục bộ trong /app/data/media trước khi tổng hợp Piper", "Tự chuyển sang fallback âm thanh phía Client / Web Speech nếu dịch vụ TTS vắng mặt"],
            ["Nhận diện giọng nói (STT) và Chấm phát âm", "Moonshine (tiny_streaming), Sherpa-ONNX Zipformer, Silero VAD, Faster-Whisper (base.en, int8) và HuBERT (facebook/hubert-large-ls960-ft)", "Đăng ký trên ModelGateway; STT_ENABLED=false ở cấu hình demo để nhẹ RAM", "ModelGateway tự động giải phóng RAM mô hình không dùng sau idle_timeout_seconds"],
        ],
        [1850, 2600, 2200, 2421],
    )

    add_qa_item(
        doc,
        num=6,
        question="AI của LexiLingo được đào tạo bằng mô hình AI nào? Nhóm có tự huấn luyện lại mô hình từ đầu không?",
        short_answer="Dạ thưa thầy, nhóm em không tự huấn luyện mô hình ngôn ngữ lớn (LLM) từ đầu vì không đủ hạ tầng GPU triệu tham số, mà sử dụng mô hình nền tảng tiền huấn luyện Google Gemini làm bộ não chính, kết hợp kiến trúc đồ thị tri thức riêng của đồ án là TRACE-CAG trên KuzuDB để biến mô hình đa năng thành gia sư tiếng Anh bám sát trình độ từng người học.",
        explanation=[
            "Ở tầng sinh ngôn ngữ tự nhiên (Chat, Gia sư, Ngữ pháp, Viết bài, Dịch thuật, 68 chủ đề), AI Service dùng Google Gemini API: mã nguồn generate.py đặt mặc định fallback là gemini-2.0-flash và tệp cấu hình demo .env hiện trỏ tới gemini-flash-lite-latest để phản hồi nhanh trên gói miễn phí.",
            "Bên cạnh Gemini, tầng LLM của TRACE-CAG hỗ trợ sẵn cơ chế dự phòng đa nhà cung cấp qua Groq API (mặc định DEFAULT_GROQ_MODEL là qwen/qwen3.6-27b trong groq_key_pool.py, kèm bỏ qua khối suy nghĩ reasoning_effort bằng none để trả chữ sạch) và tùy chọn mô hình cục bộ Ollama (lexilingo-qwen3-1.7b) đang tắt chủ động bằng cờ OLLAMA_ENABLED=false để chạy gọn nhẹ trên Cloud.",
            "Giá trị kỹ thuật cốt lõi tự xây dựng của đồ án nằm ở lớp điều phối TRACE-CAG và KuzuDB: thay vì hỏi trống không lên LLM, hệ thống đưa vào hồ sơ người học (trình độ CEFR, điểm yếu, khái niệm ngữ pháp liên quan từ đồ thị) giúp câu trả lời chuẩn xác theo giáo trình.",
        ],
        example="Khi bạn gửi câu hỏi trong Lexi Chat với tài khoản A1 ở ngôn ngữ mẹ đẻ tiếng Việt, AI Service gắn hồ sơ trình độ A1 và ngữ cảnh đồ thị vào prompt hệ thống rồi gọi Google Gemini trả lời song ngữ kèm bảng ví dụ và nút Xem ghi chú.",
    )

    add_qa_item(
        doc,
        num=7,
        question="Tìm kiếm ngữ nghĩa và tính vector Embedding trong AI Service dùng mô hình gì? Sao khi khởi động lại có log fallback?",
        short_answer="Dạ thưa thầy, em dùng mô hình models/gemini-embedding-001 với vector 384 chiều qua Gemini API (thay cho text-embedding-004 đã bị Google ngừng hỗ trợ), có dự phòng mô hình cục bộ MiniLM hoặc hash vector tất định nếu chạm giới hạn quota miễn phí khi nạp hàng loạt 15.129 khái niệm.",
        explanation=[
            "Trước ngày 29/11/2026, tệp embedding_service_v3.py gọi models/text-embedding-004 khiến hệ thống phát sinh lỗi 404 từ Google API. Em đã nâng cấp lên biến môi trường GEMINI_EMBEDDING_MODEL mặc định models/gemini-embedding-001 kèm tham số output_dimensionality=384.",
            "Trong ModelGateway (gateway_setup.py), hệ thống còn đăng ký dự phòng sentence-transformers/all-MiniLM-L6-v2 (khoảng 25 MB RAM) cho tác vụ embedding và semantic_search khi chạy ở môi trường có cài đủ thư viện ML cục bộ.",
            "Lúc AI Service khởi động nóng (pre-warm) cho toàn bộ 15.129 khái niệm trên đồ thị KuzuDB, nếu gặp giới hạn 429 của gói Gemini miễn phí (quota_value 100 lượt/phút), embedding_service_v3 tự động chuyển êm sang deterministic hash embedding để quá trình khởi động vẫn hoàn tất 100% mà không lỗi 404 hay sập máy chủ.",
        ],
        example="Sau lần vá lỗi ngày 29/11/2026, nhật ký ai_service.err.log ghi nhận 0 lỗi 404 text-embedding-004 và dòng thông báo hoàn tất nạp đủ 15.129 concept cho bộ nhớ đệm truy xuất.",
    )

    add_qa_item(
        doc,
        num=8,
        question="Chức năng Nghe mẫu (TTS), Nhận diện giọng nói (STT) và Chấm phát âm sử dụng những mô hình AI nào?",
        short_answer="Dạ thưa thầy, tổng hợp giọng nói (TTS) dùng Piper TTS với mô hình giọng en_US-lessac-medium kèm kho file thu sẵn; nhận diện giọng nói (STT) hỗ trợ Moonshine, Sherpa-ONNX Zipformer và Faster-Whisper (base.en, int8); còn chấm phát âm dùng mô hình HuBERT qua bộ điều phối bộ nhớ ModelGateway.",
        explanation=[
            "Với TTS (tts.py và tts_service.py): khi người dùng bấm nghe một từ hoặc câu, AI Service tìm trước trong thư mục âm thanh cục bộ (/app/data/media) theo tên tệp chuẩn hóa; nếu chưa có mới gọi Piper TTS ONNX (tần số 22.050 Hz) sinh tệp WAV; phía Flutter Web còn có lớp dự phòng an toàn nếu trình duyệt chưa nhận được luồng âm thanh.",
            "Với STT (api/services/stt/config.py): kiến trúc được thiết kế đa tầng gồm bộ phát hiện khoảng lặng Silero VAD (silero_vad.onnx), bộ nhận diện streaming nhẹ Moonshine (tiny_streaming) hoặc Sherpa-ONNX Zipformer 20M, và bộ kiểm chứng lại bằng Faster-Whisper (base.en, compute_type int8). Trên cấu hình demo nhẹ, cờ STT_ENABLED được đặt là false để tiết kiệm RAM khi chạy chung máy với Docker và trình duyệt.",
            "Với chấm phát âm (pronunciation): gateway_setup.py đăng ký bộ xử lý HuBERTHandler với mô hình facebook/hubert-large-ls960-ft (ước lượng 2.000 MB RAM) ở mức ưu tiên LOW và preload=False, chỉ nạp vào RAM khi có yêu cầu thật và tự giải phóng sau 180 giây rảnh (idle_timeout_seconds) để không tràn bộ nhớ.",
        ],
        example="Trong Speaking Studio (12 Chế độ), người học bấm Nghe mẫu ở tốc độ 0.75x, 1x hoặc 1.25x để nghe câu mẫu đọc kèm IPA, sau đó bấm nút Micro Nhấn để ghi âm gửi bản thu âm thanh lên tuyến API chấm phát âm.",
    )

    add_qa_item(
        doc,
        num=9,
        question="Lõi TRACE-CAG trên KuzuDB hoạt động cụ thể ra sao? Có khác gì so với gọi thẳng API ChatGPT hay Gemini bình thường?",
        short_answer="Dạ khác rất rõ ở tính cá nhân hóa và bám sát ngữ cảnh học tập ạ. Thay vì đẩy câu hỏi thô thẳng sang Gemini, TRACE-CAG phân loại ý định người học, chẩn đoán lỗi, truy xuất mạng lưới khái niệm liên quan trong đồ thị KuzuDB theo ngân sách thời gian nghiêm ngặt rồi mới tổng hợp câu trả lời đúng trình độ CEFR.",
        explanation=[
            "Bước 1 (Định tuyến ý định): lexi_intent_router phân tích tin nhắn đầu vào theo 9 chế độ của Lexi như Tự động, Trò chuyện, Gia sư, Luyện nói, Ngữ pháp, Viết bài, Dịch thuật, Nhập vai hoặc Phỏng vấn.",
            "Bước 2 (Chẩn đoán và Truy xuất đồ thị): nút diagnose_node kiểm tra lỗi ngữ pháp thường gặp (chỉ dùng mô hình cục bộ qwen nếu đã đăng ký, không thì dùng bộ quy tắc và Gemini để tránh lỗi cảnh báo log); đồng thời retrieve truy xuất đồ thị KuzuDB với giới hạn ngân sách thời gian để không làm chậm trải nghiệm chat.",
            "Bước 3 (Ghép ngữ cảnh và Sinh phản hồi có kiểm soát): generate_node chèn dữ kiện xác thực của người học (tên, cấp độ A1 đến C2, điểm XP, khóa học đang học qua learner_facts) lên đầu prompt cùng dẫn chứng đồ thị để Gemini phản hồi chuẩn xác, ít bịa đặt.",
        ],
        example="Khi người dùng hỏi cách dùng mạo từ a và an từ tài khoản trình độ A2, tiếng mẹ đẻ vi, kết quả trả về từ /api/v1/lexi/chat tự động trả bảng quy tắc ngắn gọn kèm phiên âm giải thích phụ âm/nguyên âm bằng tiếng Việt dễ hiểu.",
    )

    add_qa_item(
        doc,
        num=10,
        question="Làm sao hệ thống kiểm soát giới hạn gọi API AI để tránh hết tiền hoặc lỗi 429 quá tải?",
        short_answer="Dạ em cài ba lớp bảo vệ trên Redis và AI Service gồm bộ chặn hạn mức từng người dùng QuotaGuard, bộ xoay vòng khóa API key pool trên Redis và cơ chế tự giãn nhịp có đọc header Retry-After.",
        explanation=[
            "Lớp 1 - QuotaGuard theo người dùng: mọi endpoint đắt như /api/v1/lexi/chat hoặc /tts/synthesize đều phải đi qua hàm enforce_user_quota, tính chi phí token ước lượng theo độ dài câu và trừ vào hạn mức RPM/RPD trên Redis. Tài khoản miễn phí bị giới hạn LEXI_CHAT_FREE_DAILY_LIMIT là 30 câu một ngày, còn tài khoản Premium được miễn giới hạn này.",
            "Lớp 2 - Xoay vòng API key (groq_key_pool.py): hệ thống phân phối lượt gọi qua danh sách khóa cấu hình bằng Redis Rate Limiter, tôn trọng trần 30 RPM, 6.000 TPM và 14.400 RPD của gói miễn phí mà không bao giờ ghi giá trị API key ra nhật ký.",
            "Lớp 3 - Điều tiết kết nối và backoff (llm_client.py): tái sử dụng nhóm kết nối HTTP/2 qua _HTTPX_CLIENTS, giữ hàng đợi lock theo từng nhà cung cấp và tự động đọc header Retry-After khi nhận mã 429 để tạm vô hiệu hóa ngắn hạn nhà cung cấp đang nghẽn (provider_state).",
        ],
        example="Trong quá trình test trực tiếp hôm 29/11/2026, nếu một yêu cầu pre-warm 15.129 vector chạm trần 100 lượt/phút của Google Gemini (429), hệ thống tự nhận diện retry_delay 28 giây và chuyển ngay sang phương án dự phòng không làm gián đoạn dịch vụ.",
    )

    add_qa_item(
        doc,
        num=11,
        question="Làm thế nào để ngăn người học lợi dụng khung chat AI Lexi hỏi nội dung độc hại hoặc ép AI lộ prompt hệ thống?",
        short_answer="Dạ em đặt bộ lọc hai đầu trong ai_safety.py: đầu vào chạy sanitize_learner_input để làm sạch chuỗi nghi ngờ tiêm nhiễm prompt trước khi gửi cho LLM, và đầu ra chạy scrub_sensitive_output để rà quét lọc bỏ dữ liệu nhạy cảm trước khi trả về trình duyệt.",
        explanation=[
            "Module ai_safety.py xử lý chuẩn hóa đầu vào người học trước khi nối vào mẫu câu hỏi gửi Gemini hoặc Groq.",
            "Sau khi nhận câu trả lời từ mô hình ngôn ngữ, hàm scrub_sensitive_output quét lại toàn bộ chuỗi phản hồi để loại bỏ thông tin nội bộ ngoài phạm vi sư phạm.",
            "Ngoài ra nếu mô hình ngoài trả về rỗng hoặc lỗi kết nối, biến SAFE_TUTOR_FALLBACK đảm bảo giao diện luôn nhận thông báo lịch sự bằng ngôn ngữ phù hợp thay vì in stack trace kỹ thuật cho người học.",
        ],
        example="Trên màn hình Lexi Chat, dù người học nhập câu ngắn cảm thán tiếng Việt hay câu tiếng Anh sai ngữ pháp, lớp router và safety đều chuẩn hóa thành phản hồi gia sư thân thiện kèm nút Xem ghi chú.",
    )

    # ===== CHƯƠNG 3 =====
    add_heading_1(doc, "CHƯƠNG 3: FIREBASE, XÁC THỰC, PHÂN QUYỀN VÀ BẢO MẬT (CÂU 12 ĐẾN CÂU 16)", page_break_before=True)
    add_simple_table(
        doc,
        "Bảng 3.1: Tổng hợp vai trò của Firebase và các lớp bảo mật trong hệ thống",
        ["Thành phần / Công nghệ", "Vị trí cấu hình trong mã nguồn", "Nhiệm vụ đảm nhận", "Cơ chế bảo vệ dữ liệu và bí mật"],
        [
            ["Firebase Authentication (Web và Mobile)", "flutter-app/lib/firebase_options.dart (project lexilingo-6ede8)", "Cung cấp luồng đăng nhập OAuth Google một chạm cho người học", "Khai báo domain cho phép localhost và 127.0.0.1; không còn đăng nhập Facebook"],
            ["Firebase Admin SDK (Xác minh Token)", "backend-service/app/core/firebase_auth.py và dependencies.py", "Kiểm tra tính hợp lệ chữ ký ID Token gửi từ Flutter rồi tạo hoặc tìm user trong PostgreSQL", "Tệp JSON khóa quản trị đặt ngoài thư mục mã nguồn qua biến FIREBASE_CREDENTIALS_FILE"],
            ["Firebase Cloud Messaging (FCM) và Crashlytics", "flutter-app/lib/core/services/firebase_messaging_service.dart", "Nhận thông báo đẩy nhắc ôn từ FSRS, cảnh báo chuỗi ngày học, từ vựng ngày và báo lỗi ứng dụng", "Chỉ gửi thông báo khi người dùng cho phép và khóa FCM được bật theo môi trường"],
            ["JWT Backend và Redis Blacklist", "backend-service/app/core/config.py (HS256)", "Cấp Access Token (30 phút) và Refresh Token (7 ngày) để giữ phiên đăng nhập", "Xoay vòng Refresh Token mới khi làm mới và đưa token cũ vào blacklist Redis khi logout"],
            ["Proxy Bảo mật AI và SSRF Safe HTTP", "admin_ai_proxy (Backend) và core/safe_http.py", "Che giấu khóa AI_ADMIN_API_KEY khỏi trình duyệt Admin và bảo vệ tuyến proxy tải sách", "Kiểm tra JWT Super Admin trước khi gắn khóa; DNS pinning ưu tiên IPv4 công cộng chặn IP nội bộ"],
        ],
        [1900, 2200, 2400, 2571],
    )

    add_qa_item(
        doc,
        num=12,
        question="Firebase được dùng để làm gì trong dự án LexiLingo? Nếu đổi sang project Firebase mới có mất dữ liệu người dùng không?",
        short_answer="Dạ thưa thầy, trong LexiLingo Firebase chủ yếu đảm nhiệm 3 việc là đăng nhập Google (Firebase Auth), xác minh ID Token ở Backend (Firebase Admin SDK) và gửi thông báo đẩy FCM (kèm Crashlytics theo dõi lỗi). Em không dùng Firestore làm cơ sở dữ liệu chính mà toàn bộ người dùng, XP, Gems nằm ở PostgreSQL nên chuyển sang project mới lexilingo-6ede8 hoàn toàn không mất dữ liệu cũ.",
        explanation=[
            "Trên ứng dụng Flutter, thư viện firebase_core và firebase_auth cấu hình ở firebase_options.dart trỏ về project mới lexilingo-6ede8 phục vụ nút Tiếp tục với Google.",
            "Khi người dùng đăng nhập Google xong, Flutter nhận Firebase ID Token và gửi kèm sang Backend; tệp dependencies.py của Backend gọi hàm verify_firebase_token trong firebase_auth.py để kiểm tra chữ ký từ chứng chỉ công khai của Google, rồi gọi get_or_create_user_from_claims ánh xạ theo email sang bảng users của PostgreSQL.",
            "Ngoài xác thực, Firebase Cloud Messaging (firebase_messaging_service.dart) dùng để đăng ký FCM device token gửi thông báo nhắc ôn tập, còn firebase_crashlytics ghi nhận sự cố trên bản build di động.",
            "Chính nhờ tách biệt lớp xác thực Firebase với lớp lưu trữ PostgreSQL, việc đổi cấu hình sang lexilingo-6ede8 không hề reset bất kỳ khóa học, chuỗi ngày học hay điểm XP nào.",
        ],
        example="Trong đợt chỉnh sửa vừa qua, khi chuyển Firebase sang lexilingo-6ede8 và cấu hình đúng khóa quản trị trên Backend để hết lỗi 401 AUTH_INVALID, toàn bộ tiến độ của 34 người dùng cũ trong bảng users gốc vẫn nguyên vẹn.",
    )

    add_qa_item(
        doc,
        num=13,
        question="Cơ chế đăng nhập Email/Mật khẩu, giữ phiên JWT khi tải lại trang và thu hồi token hoạt động như thế nào?",
        short_answer="Dạ Backend xác thực mật khẩu bằng hàm băm an toàn rồi phát hành Access Token chuẩn HS256 sống 30 phút cùng Refresh Token sống 7 ngày; mỗi lần làm mới sẽ xoay vòng cấp Refresh Token mới, còn khi người dùng đăng xuất token hiện tại bị đưa vào Redis blacklist để chặn dùng lại.",
        explanation=[
            "Backend cấu hình chuẩn JWT với thuật toán HS256, mã phát hành JWT_ISSUER là lexilingo-backend và đối tượng JWT_AUDIENCE là lexilingo-services trong backend-service/app/core/config.py.",
            "Access Token có thời hạn ngắn (30 phút) giúp giảm rủi ro nếu bị lộ; Refresh Token sống 7 ngày được ghi dấu phiên để khi người học nhấn F5 hoặc mở lại tab, ứng dụng âm thầm xin Access Token mới không phải gõ lại mật khẩu.",
            "Tác vụ nền prune-refresh-tokens chạy lúc 02:15 UTC hằng ngày dọn các dòng refresh token đã hết hạn để bảng không bị phình to theo thời gian.",
        ],
        example="Khi kiểm tra qua trình duyệt Chrome ở http://127.0.0.1:5174, sau khi đăng nhập bằng demo.learner@lexilingo.dev và nhấn F5 tải lại trang, tài khoản vẫn giữ nguyên trạng thái đã đăng nhập kèm 1.980 XP và chuỗi 8 ngày.",
    )

    add_qa_item(
        doc,
        num=14,
        question="Làm sao ngăn tài khoản học viên thông thường gọi trộm các API của Admin hoặc xem dữ liệu chat của người khác?",
        short_answer="Dạ em kiểm soát quyền đồng thời ở ba nơi: kiểm tra vai trò RBAC từ PostgreSQL trên mọi route Admin và Super Admin tại Backend, ép kiểm tra khớp user_id tại AI Service bằng hàm enforce_user_scope, và chặn tuyến giao diện trên React Admin bằng RequireRole.",
        explanation=[
            "Mỗi tài khoản trong bảng users liên kết tới bảng roles (với vai trò user, admin và super_admin cùng cấp độ role_level). Backend kiểm tra cấp quyền trước khi cho phép truy cập /admin/* hay /super/*.",
            "Trên AI Service (:8001), route lexi_chat.py sử dụng hàm enforce_user_scope để đối chiếu trường user_id trong body JSON gửi lên bắt buộc phải trùng khớp với định danh người dùng nằm trong JWT Bearer token.",
            "Trên Admin Console (:5173), thành phần RequireAuth và RequireRole ở App.tsx tự động điều hướng tài khoản không đủ thẩm quyền sang trang /no-access.",
        ],
        example="Khi kiểm thử API POST http://127.0.0.1:8001/api/v1/lexi/chat với token hợp lệ của demo.learner nhưng thử truyền user_id giả là demo_verifier, AI Service lập tức từ chối bằng mã HTTP 403 Forbidden.",
    )

    add_qa_item(
        doc,
        num=15,
        question="Các khóa API bí mật như GEMINI_API_KEY, AI_ADMIN_API_KEY hay khóa JSON của Firebase Admin được bảo vệ ra sao?",
        short_answer="Dạ toàn bộ khóa bí mật đều lưu qua biến môi trường .env trên máy chủ không đẩy lên Git; Backend chủ động báo lỗi nếu phát hiện file khóa Firebase nằm trong mã nguồn repo, còn trình duyệt React Admin không bao giờ giữ AI_ADMIN_API_KEY mà phải gọi qua proxy trung gian ở Backend.",
        explanation=[
            "Hàm kiểm tra bảo mật trong backend-service/app/core/config.py xác minh đường dẫn FIREBASE_CREDENTIALS_FILE: nếu trỏ vào bên trong thư mục dự án, hệ thống từ chối chạy và yêu cầu đặt ra ngoài (ví dụ thư mục secrets ngoài repo).",
            "Khi Admin React cần sửa cấu hình chủ đề hội thoại hoặc lấy thông số giám sát AI Service, trình duyệt gửi kèm JWT của Super Admin tới Backend proxy (admin_ai_proxy); Backend xác nhận quyền xong mới chèn header X-Admin-Api-Key từ server để gọi sang cổng 8001.",
            "Ngoài ra trên môi trường production (APP_ENV=production hoặc ENVIRONMENT=production), cả Backend lẫn AI Service đều chặn khởi động nếu phát hiện SECRET_KEY ngắn dưới 32 ký tự, để lại giá trị mẫu hoặc bật CORS wildcard dấu sao.",
        ],
        example="Trong bản build Admin Console (:5173), toàn bộ các trang /admin/topics, /admin/ai-quality và /super/ai-chat chỉ gọi về API của Backend (:8000) bằng JWT phiên làm việc nên không thể tìm thấy AI_ADMIN_API_KEY trong mã nguồn JavaScript trình duyệt.",
    )

    add_qa_item(
        doc,
        num=16,
        question="Proxy tải sách trên Web có thể bị kẻ xấu lợi dụng truyền URL nội bộ để tấn công SSRF không? Hệ thống phòng chống ra sao?",
        short_answer="Dạ không thể lợi dụng được ạ, vì tuyến proxy sách đi qua lớp bảo vệ safe_http.py gồm kiểm tra whitelist tên miền ALLOWED_PROXY_DOMAINS, phân giải IP trước rồi từ chối mọi dải IP nội bộ hoặc loopback, đồng thời ghim cứng IP kết nối trực tiếp để chống lỗi DNS rebinding.",
        explanation=[
            "Mọi URL gửi tới /api/v1/books/proxy/image và /proxy/text đều qua hàm validate_public_url chỉ cho phép các tên miền sách công cộng hợp lệ như Gutenberg và Open Library.",
            "Hàm resolve_pinned_ip phân giải địa chỉ IP thực, kiểm tra không thuộc dải private, loopback (127.0.0.1), link-local hay multicast, và ưu tiên chọn IPv4 công cộng (AF_INET) trước IPv6 (AF_INET6) nhằm tránh sự cố endpoint IPv6 của Gutenberg bị 503.",
            "Toàn bộ quá trình tải được bọc trong giới hạn thời gian asyncio.wait_for (5,5 giây cho ảnh và 6,5 giây cho văn bản) để kẻ xấu không thể làm treo luồng máy chủ bằng cách mở kết nối nhỏ giọt.",
        ],
        example="Nếu ai đó truyền đường dẫn http://127.0.0.1:8000 hoặc http://169.254.169.254 vào tham số url của proxy sách, hàm validate_public_url lập tức chặn và trả lỗi từ chối trước khi bất kỳ socket nào được mở ra.",
    )

    # ===== CHƯƠNG 4 =====
    add_heading_1(doc, "CHƯƠNG 4: THUẬT TOÁN HỌC TẬP, MINI-GAME VÀ KIỂM DUYỆT HỌC LIỆU (CÂU 17 ĐẾN CÂU 21)", page_break_before=True)

    add_qa_item(
        doc,
        num=17,
        question="Thuật toán lặp lại ngắt quãng FSRS / SM-2 trong phần Ôn tập thẻ từ vựng hoạt động cụ thể ra sao?",
        short_answer="Dạ hệ thống lưu trạng thái ghi nhớ cá nhân của từng người dùng cho mỗi từ trong bảng user_vocabulary gồm độ ổn định trí nhớ (stability) và ngày hẹn ôn tiếp theo (next_review_date). Dựa vào nút đánh giá Lại, Khó, Tốt hay Dễ, Backend tính lại khoảng cách ngày giúp từ khó hiện lại sớm và từ đã nhớ tự giãn dần ra.",
        explanation=[
            "Mỗi khi học viên lật thẻ Flashcard và bấm một trong 4 mức đánh giá (Again/Lại, Hard/Khó, Good/Tốt, Easy/Dễ), Backend cập nhật thông số trí nhớ vào bảng user_vocabulary kèm điểm XP thưởng.",
            "Hàm count_due_vocabulary trong fsrs_scheduler_service.py thống kê số từ chưa lưu trữ (ARCHIVED) đã tới hạn ôn tập (next_review_date nhỏ hơn hoặc bằng thời điểm hiện tại) để hiển thị ngay lên thẻ Kế hoạch hôm nay và làm nguồn cho tác vụ nhắc lịch.",
            "Em còn bổ sung cơ chế xoay vòng thẻ theo ngày để bộ thẻ không lặp lại đúng một nhóm từ cũ liên tục, cho phép đánh dấu Đã thuộc hoặc Chưa thuộc để lọc lại nhanh chóng, và giữ nguyên chế độ xem lại các từ đã học sau khi hoàn tất phiên Ôn tập hằng ngày.",
        ],
        example="Khi người dùng chọn Khó cho từ intransigent, ngày hẹn ôn tiếp theo chỉ cách hiện tại khoảng 1 ngày; nhưng nếu chọn Dễ nhiều lần liên tiếp, chỉ số stability tăng lên giúp từ đó dãn lịch sang 1 tuần hoặc dài hơn, nhường chỗ cho từ mới.",
    )

    add_qa_item(
        doc,
        num=18,
        question="6 Mini-game học tập xử lý gợi ý, đáp án sai và lưu lịch sử từ đã chơi như thế nào?",
        short_answer="Dạ cả 6 trò chơi dùng chung 1.688 từ vựng đã làm sạch trong game_words; mọi từ người chơi đã gặp đều lưu lại theo tài khoản sang kho Từ vựng đã từng chơi để lọc ôn tập các từ hay sai, còn các câu trắc nghiệm hay gợi ý đều có giải thích ngữ nghĩa tiếng Việt và tuyệt đối không làm lộ đáp án ở gợi ý đầu tiên.",
        explanation=[
            "6 mini-game gồm Word Scramble (Xếp chữ), Hangman (Đoán chữ), Spelling Bee (Đánh vần), Matching (Ghép đôi), Fill in the Blank (Điền khuyết) và Grammar Quiz (Trắc nghiệm ngữ pháp) chia 3 độ khó cho 6 cấp độ CEFR A1 đến C2.",
            "Ở Đoán chữ (Hangman): gợi ý bậc 1 chỉ nêu loại từ, chủ đề và một câu tiếng Anh khuyết chỗ trống từ khóa; khi người chơi bấm chữ cái sai, phím chuyển màu đỏ và khóa không cho bấm lại, trừ 1 mạng và vẽ thêm bộ phận hình treo cổ; ô đúng vị trí hiện màu xanh còn chữ có trong từ nhưng sai vị trí hiện màu vàng.",
            "Ở Ghép đôi (Matching): chia vòng thích ứng (ví dụ 4 từ mới và 2 từ ôn tập), cho phép kéo thả hoặc chọn cặp linh hoạt giữa cột Từ và cột Định nghĩa.",
            "Ở Điền khuyết và Trắc nghiệm ngữ pháp: khi chọn đáp án sẽ hiện ngay hộp Giải thích chi tiết bằng tiếng Việt và nút Giải thích kỹ hơn, Lưu vào sổ tay hoặc Ôn lại câu này.",
        ],
        example="Trên tài khoản demo.learner@lexilingo.dev, khi mở trò Đoán chữ từ GOLD (4 chữ cái) và bấm sai chữ Z, phím Z lập tức tô đỏ khóa lại, báo trừ 1 mạng và vẽ đầu người; sau khi chơi hết lượt, từ GOLD tự động xuất hiện trong mục Từ vựng đã từng chơi (hiện có 41 từ, 19 từ từng trả lời sai).",
    )

    add_qa_item(
        doc,
        num=19,
        question="Cổng kiểm duyệt chất lượng Content QA Gate hoạt động ra sao để chắc chắn dữ liệu nháp hay dữ liệu AI sinh ra không lọt ra màn hình người học?",
        short_answer="Dạ mọi học liệu mới nhập từ tệp hoặc do công cụ biên tập tạo ra đều bắt buộc nằm ở trạng thái DRAFT và NEEDS_REVIEW. Các API phía người học lọc cứng ở câu truy vấn SQL chỉ cho phép lấy bản ghi đạt đồng thời hai nhãn VERIFIED và PUBLISHED.",
        explanation=[
            "Bảng content_bank_items tách riêng hai cột là trạng thái kiểm định chất lượng (qa_status) và trạng thái xuất bản (publication_status), đi kèm nhật ký kiểm toán ContentBankAuditLog lưu vết ai đã duyệt, chỉnh sửa hoặc từ chối.",
            "Trên cơ sở dữ liệu lexilingo_demo, tổng 7.180 bản ghi Content Bank chia tách minh bạch: 5.380 bản ghi đang ở trạng thái DRAFT và NEEDS_REVIEW bị chặn khỏi toàn bộ luồng học viên, chỉ hiển thị trên Admin Console để biên tập viên xem trước, kiểm tra trùng lặp rồi mới bấm Approve và Publish.",
            "Tương tự ở kho từ vựng, API danh sách từ và bộ lấy từ mini-game áp dụng lọc kiểm chứng nguồn và trạng thái xuất bản, bảo đảm từ thiếu nghĩa, thiếu ví dụ hoặc chưa rà soát sẽ không xuất hiện.",
        ],
        example="Trên màn hình Admin Content Bank và Content Analytics, người quản trị nhìn thấy rõ con số 5.380 Staged/Draft tách biệt hoàn toàn với 1.800 Verified QA và 1.800 Published phục vụ người học trong Six-Skill Studio.",
    )

    add_qa_item(
        doc,
        num=20,
        question="Phòng luyện 6 kỹ năng, Speaking Studio và Đề thi IELTS mẫu đang vận hành ở mức nào?",
        short_answer="Dạ Six-Skill Studio và Speaking Studio 12 chế độ đã chạy hoàn chỉnh với 1.800 học liệu xuất bản cho 6 kỹ năng và luồng nghe mẫu đa tốc độ kèm ghi âm micro trình duyệt; riêng Đề thi thử IELTS đã có đầy đủ giao diện làm bài và chấm điểm nhưng 1 đề mẫu đang chủ động tắt xuất bản để chờ tệp âm thanh chuẩn bản quyền.",
        explanation=[
            "Six-Skill Studio cho phép chọn lọc 6 kỹ năng (Vocabulary, Grammar, Listening, Reading, Writing, Speaking) và trình độ A1 đến C2 trên đúng 1.800 học liệu đã qua kiểm duyệt.",
            "Speaking Studio 12 chế độ hiển thị phiên âm IPA, nghĩa tiếng Việt đóng/mở được, nút Nghe mẫu với tốc độ 0.75x, 1x và 1.25x (có cơ chế dự phòng nếu TTS ngoài gián đoạn) cùng nút Nhấn để ghi âm trên trình duyệt.",
            "Trong bảng ielts_tests, bản ghi ielts-academic-practice-test-1 giữ cột is_published bằng False theo đúng nguyên tắc học thuật không xuất bản đề nghe giả lập khi chưa có âm thanh bản quyền.",
        ],
        example="Khi người dùng vào Phòng luyện 6 kỹ năng tại #/practice-lab/six-skills và chọn từ A1 như around kèm phiên âm IPA, hoặc sang Speaking Studio nghe câu mẫu Fresh Apple Price, dữ liệu đều lấy trực tiếp từ 1.800 bản ghi PUBLISHED của Content Bank.",
    )

    add_qa_item(
        doc,
        num=21,
        question="Hệ thống tính điểm XP, Chuỗi ngày (Streak), 48 Thành tựu, Cửa hàng 55 vật phẩm và Gói Premium hoạt động thế nào?",
        short_answer="Dạ mọi hoạt động như hoàn thành bài học, ôn Flashcard hay thắng Mini-game đều cộng XP và cập nhật Streak vào PostgreSQL, tự động kiểm tra điều kiện mở khóa 48 huy hiệu thành tựu; người học dùng đá quý Gems mua vật phẩm hỗ trợ trong cửa hàng 55 món, còn gói Premium định giá VNĐ rõ ràng và hiện khóa nút thanh toán Web để chờ cổng Mobile RevenueCat.",
        explanation=[
            "Ví người dùng (user_wallets) quản lý số dư Gems kiếm được khi vượt mốc bài học hoặc mở khóa thành tựu; bảng shop_items gồm 55 vật phẩm (như khiên bảo vệ giữ chuỗi ngày học khi bận rộn).",
            "Bảng achievements gồm 48 thành tựu thuộc 11 nhóm độ hiếm Common, Rare, Epic và Legendary, tự động đánh giá tiến trình và cấp huy hiệu vào user_achievements.",
            "Màn hình LexiLingo Premium trình bày gói Năm 799.000 VNĐ một năm (tiết kiệm 33%) và gói Tháng 99.000 VNĐ một tháng; trên bản Web Beta, nút mua hàng chủ động tắt thông báo Web Beta để nhường giao dịch chuẩn qua SDK purchases_flutter (RevenueCat) trên Android và iOS.",
        ],
        example="Tài khoản demo.learner@lexilingo.dev sau khi học 2 bài và ôn từ đã tích lũy 1.980 XP, chuỗi 8 ngày liên tiếp, 431 Gems và mở khóa 4 huy hiệu thành tựu (hiển thị khớp nhau giữa màn hình Tài khoản và bảng Quản lý Người dùng bên Admin).",
    )

    # ===== CHƯƠNG 5 =====
    add_heading_1(doc, "CHƯƠNG 5: KIẾN TRÚC DỊCH VỤ, TÁC VỤ NỀN, TỐI ƯU HIỆU NĂNG VÀ TRIỂN KHAI (CÂU 22 ĐẾN CÂU 25)", page_break_before=True)

    add_qa_item(
        doc,
        num=22,
        question="Tại sao em tách riêng Backend (:8000) và AI Service (:8001) thành hai dịch vụ độc lập thay vì viết chung một server FastAPI?",
        short_answer="Dạ vì đặc tính tải và phụ thuộc thư viện rất khác nhau ạ: Backend cần phản hồi cực nhanh vài chục mili-giây cho xác thực, FSRS, game và đọc sách, trong khi AI Service gọi mô hình bên ngoài mất vài giây, nạp đồ thị KuzuDB 15.129 nút và thư viện âm thanh nặng nên tách riêng giúp không làm treo ứng dụng và dễ scale từng phần.",
        explanation=[
            "Khi lưu lượng chat AI tăng vọt hoặc phải đợi Google Gemini stream phản hồi trong 2 đến 5 giây, các luồng cập nhật tiến độ học, đăng nhập hoặc chơi game ở Backend cổng 8000 vẫn hoạt động nhẹ nhàng không bị ảnh hưởng.",
            "Tách môi trường ảo Python riêng biệt cho Backend và AI Service giúp cài đặt nhóm thư viện xử lý AI (google-genai, kuzu, onnx, faster-whisper khi bật) mà không làm nặng container Backend.",
            "Khi chạy Docker ở production, hệ thống có thể tăng bản sao (--scale backend-service=2) độc lập với ai-service tùy theo nghẽn cổ chai thực tế.",
        ],
        example="Trong kịch bản xấu AI Service chạm hạn mức API miễn phí hoặc bị khởi động lại, người học vẫn mở đọc toàn bộ 24 đầu sách, chơi 6 mini-game và ôn thẻ Flashcard FSRS bình thường qua Backend cổng 8000.",
    )

    add_qa_item(
        doc,
        num=23,
        question="Bộ xử lý nền Celery Worker và Celery Beat đang chạy những công việc định kỳ nào trong dự án?",
        short_answer="Dạ trong backend-service/app/core/celery_app.py em cấu hình 11 lịch tác vụ tự động qua Celery Beat như quét nhắc ôn từ FSRS, gửi thông báo giữ chuỗi lúc 20:00 UTC, gửi Từ vựng của ngày lúc 08:00 UTC, reset bảng xếp hạng đầu tuần và tự động dọn dữ liệu thừa lúc rạng sáng.",
        explanation=[
            "Nhóm tác vụ nhắc học và tương tác người dùng gồm: scan-fsrs-reminders quét lịch nhắc ôn từ đến hạn, send-streak-alerts gửi cảnh báo giữ chuỗi lúc 20:00 UTC, và send-word-of-day gửi từ vựng mới mỗi sáng lúc 08:00 UTC.",
            "Nhóm tác vụ phân tích và cộng đồng gồm: drain-content-interaction-stream rút luồng sự kiện tương tác học liệu, snapshot-skill-scores chụp xu hướng kỹ năng lúc 03:00 UTC thứ Hai hằng tuần, và auto-league-reset tổng kết giải đấu bảng xếp hạng lúc 00:05 UTC thứ Hai.",
            "Nhóm tác vụ bảo trì cơ sở dữ liệu chạy từ 02:15 đến 03:45 UTC hằng ngày gồm: prune-refresh-tokens xóa token hết hạn, cleanup-learner-observations, prune-exercise-attempts, cleanup-expired-content-agent-uploads và prune-product-events giúp giữ dung lượng PostgreSQL gọn nhẹ lâu dài.",
        ],
        example="Mỗi tác vụ Celery được gắn correlation ID riêng theo dạng task:<task_id> thông qua hook _tag_task_with_request_id giúp kỹ sư truy vết nhật ký rõ ràng giống như request HTTP thông thường.",
    )

    add_qa_item(
        doc,
        num=24,
        question="Trong quá trình rà soát Web ngày 29/11/2026, dự án đã xử lý những điểm nghẽn hiệu năng nào?",
        short_answer="Dạ em đã khắc phục triệt để 4 nút thắt lớn: rút ngắn lỗi treo tải nội dung sách 42 giây xuống còn tối đa 6,5 giây (và 47,3 ms khi đọc từ Redis cache), tăng tốc API thống kê từ vựng Admin từ 2,84 giây xuống còn 28,3 ms, tối ưu cache tập tin kiểm kê học liệu đĩa, và chiếu cột nhẹ giúp API game giảm xuống còn khoảng nửa giây.",
        explanation=[
            "Khắc phục treo proxy sách 42 giây: nguyên nhân là máy chủ Gutenberg kết nối qua IPv6 trả 503 rồi máy chủ mirror trả header 200 nhưng nhỏ giọt nội dung; em đổi DNS pinning sang ưu tiên IPv4, bọc hàm tải trong asyncio.wait_for (5,5 giây cho ảnh, 6,5 giây cho chữ) và nạp sẵn bìa PNG thuần Python cùng 24 chương truyện mở đầu dự phòng.",
            "Tối ưu trang quản trị từ vựng (/api/v1/vocabulary/admin/staging-summary): thêm cache Redis 60 giây (tự động xóa khi có thao tác thêm/sửa/xóa từ vựng), đưa thời gian phản hồi warm từ 2.837,9 ms xuống chỉ còn 28,3 ms.",
            "Tối ưu trang duyệt sách A1 (/api/v1/books/browse?level=A1) bằng cache fallback 300 giây xuống còn 33,9 ms khi warm, và dùng _DISK_STAGING_CACHE theo cặp khóa (đường dẫn, thời gian sửa, kích thước) để tránh đọc lặp tệp JSON dung lượng lớn trên đĩa khi gọi content-bank/coverage.",
        ],
        example="Đo trực tiếp trên demo stack đang chạy: ảnh bìa sách 2591 trả về sau 20,4 ms khi có cache, văn bản sách 11 mất 7,06 giây ở lần đầu fallback an toàn và chỉ còn 47,3 ms ở lần mở thứ hai.",
    )

    add_qa_item(
        doc,
        num=25,
        question="Khi đưa hệ thống lên môi trường thật (Production) bằng Docker Compose và Nginx Gateway thì mọi thứ vận hành thế nào?",
        short_answer="Dạ toàn bộ kiến trúc đóng gói trong docker-compose.yml gồm 5 container dịch vụ chính cùng Nginx 1.27 Alpine đứng đầu làm cổng API gateway hỗ trợ chứng chỉ SSL Let's Encrypt, điều hướng thông minh tuyến AI sang cổng 8001 và tuyến nghiệp vụ sang cổng 8000, đồng thời đặt trần bộ nhớ RAM cho từng container.",
        explanation=[
            "Container gateway dùng image nginx:1.27-alpine mở cổng 80 và 443, chuyển hướng các đường dẫn /api/v1/lexi/*, /tts/*, /stt/* sang ai-service:8001 và phần /api/v1/* còn lại sang backend-service:8000 theo thuật toán cân bằng tải least_conn.",
            "Tài nguyên phần cứng được kiểm soát chặt để không sập máy chủ: postgres giới hạn 512 MB RAM, mongodb giới hạn 512 MB RAM, redis giới hạn 512 MB RAM với chính sách allkeys-lru, còn backend-service giới hạn 1 CPU và 1 GB RAM.",
            "Mỗi container đều khai báo healthcheck định kỳ (như pg_isready cho Postgres, mongosh ping cho MongoDB, redis-cli ping cho Redis) giúp Docker tự khởi động lại dịch vụ nếu gặp trục trặc.",
        ],
        example="Trên máy phát triển hiện tại, script start-demo.ps1 kiểm tra cả 3 container Docker lexilingo-postgres, lexilingo-redis và lexilingo-mongodb đạt trạng thái healthy trước khi bật 4 tiến trình ứng dụng phục vụ bảo vệ.",
    )

    # ===== CHƯƠNG 6 =====
    add_heading_1(doc, "CHƯƠNG 6: KIỂM THỬ CHẤT LƯỢNG, GIẢI THÍCH TRANG AI MODELS VÀ HƯỚNG MỞ RỘNG (CÂU 26 ĐẾN CÂU 28)", page_break_before=True)

    add_qa_item(
        doc,
        num=26,
        question="Hệ thống đã được kiểm thử những gì để khẳng định hoạt động ổn định trước buổi bảo vệ?",
        short_answer="Dạ em kiểm thử đầy đủ cả 4 lớp sau đợt sửa cuối ngày 29/11/2026: kiểm thử đơn vị và tích hợp Backend đạt 230/230 trên 8 tệp trọng tâm, AI Service đạt 1.057/1.057, Admin Console đạt build sạch và 73/73 Vitest, Flutter đạt 0 lỗi phân tích tĩnh và 45/45 test mục tiêu, kèm kiểm thử trực tiếp trên trình duyệt Chrome ghi nhận 0 lỗi console và 0 lỗi HTTP.",
        explanation=[
            "Kiểm thử Backend FastAPI (8 bộ test sau lần sửa cuối books.py gồm test_books_routes, test_safe_http, test_vocabulary_routes, test_health_routes, test_content_publication_gate, test_admin_content_lifecycle, test_six_skill_learning_system và test_games_routes): 230 passed, 0 failed trong 30,03 giây.",
            "Kiểm thử AI Service toàn bộ pytest: 1.057 passed, 0 failed trong 77,41 giây; đồng thời kiểm tra nhật ký ai_service.err.log sau khởi động lại đạt 0 lỗi 404 embedding và 0 cảnh báo thiếu model.",
            "Kiểm thử Admin Console (pnpm run build:check 3,60 giây, Vitest 14 tệp 73 passed 6,55 giây) và Flutter Web (flutter analyze báo No issues found, flutter test trên 4 mục tiêu 45 passed, build bản release web thành công).",
            "Kiểm thử E2E trên Chrome thật ở cả cổng 5174 (Đăng nhập, Đăng ký, mở sách Grimms' Fairy Tales đọc chương truyện, chat Lexi) và cổng 5173 (Đăng nhập Admin, Super Admin): 0 lỗi console và 0 mã lỗi HTTP từ 400 trở lên.",
        ],
        example="Khi kiểm tra endpoint http://127.0.0.1:8001/health trực tiếp bằng script sau lần khởi động lại cuối, kết quả trả HTTP 200 trong 14,6 ms với cả knowledge_graph, mongodb và redis đều mang trạng thái connected.",
    )

    add_qa_item(
        doc,
        num=27,
        question="Nếu giảng viên đang mở trang /super/ai-models trên Admin Console và hỏi các mục Gemini 2.0 Flash, Whisper Base, Piper TTS, TRACECAG hiển thị trên đó có đang chạy hết không thì giải thích thế nào cho đúng sự thật?",
        short_answer="Dạ em xin giải thích rõ và trung thực ạ: phần Service Connections phía trên lấy dữ liệu sống từ API /health chứng minh kết nối thật tới Knowledge Graph KuzuDB, MongoDB và Redis; còn danh sách AI Models ở /super/ai-models liệt kê 4 thành phần mô hình của kiến trúc tổng thể mà AI Service hỗ trợ. Thực tế ở bản demo nhẹ, chat/embedding dùng Google Gemini Cloud API và TRACE-CAG KuzuDB đang bật chạy trực tiếp, TTS có dự phòng cục bộ, còn STT (Whisper/Moonshine) và Ollama cục bộ đang chủ động tắt bằng cờ STT_ENABLED=false và OLLAMA_ENABLED=false để máy chạy mượt.",
        explanation=[
            "Trên trang Tổng quan Super Admin (/super), nhóm Service Status và AI Models đã được em cập nhật lại đồng bộ với runtime thực tế gồm: Google Gemini (Cloud API), TRACE-CAG cùng KuzuDB (Knowledge Graph), TTS Service (gTTS/Piper Fallback) và STT Service (Faster-Whisper có nhãn Flag-Gated).",
            "Riêng ở trang con /super/ai-models (AiModelsPage.tsx), phần phía trên hiển thị CPU, Memory, Disk và bảng Service Connections trực tiếp từ AI Service /health; phần bảng AI Models phía dưới là bảng giới thiệu các pipeline mà kiến trúc AI Service sở hữu.",
            "Nói rõ sự khác biệt giữa trạng thái đang bật Cloud API với các thành phần tắt bằng cờ Flag-Gated giúp Hội đồng đánh giá cao tính minh bạch kỹ thuật, tránh hiểu nhầm là hệ thống đang chạy model nặng trên máy trạm không GPU.",
        ],
        example="Nếu thầy hỏi ngay tại tab http://127.0.0.1:5173/super/ai-models bạn đang mở, bạn chỉ lên khối Service Connections (hiển thị connected) để chứng minh dữ liệu sống và chuyển nhanh sang tab Super Dashboard (/super) chỉ dòng STT Service ghi chú Flag-Gated.",
    )

    add_qa_item(
        doc,
        num=28,
        question="Nếu hệ thống mở rộng phục vụ hàng chục nghìn người học cùng lúc thì kiến trúc hiện tại chịu tải ra sao và bước phát triển tiếp theo là gì?",
        short_answer="Dạ cấu hình production đã chuẩn bị sẵn pool kết nối PostgreSQL lên tới 100 kết nối chính cộng 50 tràn (tổng 150), tăng worker Redis và Nginx cân bằng tải nhiều bản sao Backend; trước mắt sau khi bảo vệ em sẽ hoàn tất duyệt 5.380 học liệu nháp cùng các mục từ chưa xuất bản để đưa vào CSDL gốc, bổ sung âm thanh IELTS bản quyền và bật đàm thoại Voice Duplex thời gian thực.",
        explanation=[
            "Trong backend-service/app/core/config.py, thuộc tính effective_pool_size tự nâng pool PostgreSQL từ 20 lên 100 (effective_max_overflow từ 10 lên 50) khi chạy với APP_ENV=production, kết hợp Nginx least_conn và Celery Worker tách tác vụ nặng.",
            "Cơ sở dữ liệu MongoDB Atlas và nhiều khóa API xoay vòng trên Redis giúp giảm phụ thuộc vào một điểm nghẽn duy nhất ở AI Service.",
            "4 đầu việc tiếp theo gồm: duyệt lô 5.380 học liệu nháp và các từ vựng chưa xuất bản nhập vào DB chính thức sau sao lưu pg_dump, bổ sung file âm thanh chuẩn cho đề thi IELTS mẫu, bật lịch nhắc FSRS qua FCM và kích hoạt đàm thoại hai chiều Voice Duplex cùng cổng thanh toán di động RevenueCat.",
        ],
        example="Toàn bộ các tính năng nâng cao như Voice Duplex (VOICE_DUPLEX_ENABLED=false), Content Agent tự động (CONTENT_AGENT_ENABLED=false) hay đề IELTS mẫu đều đã có sẵn mã nguồn và công tắc cấu hình để bật lên ngay khi hạ tầng sản phẩm hoàn tất.",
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
        if re.search(r"\b(?:Tech|KTV)\b", txt):
            errors.append(f"Found banned role token in {loc}: {txt[:80]}")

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
