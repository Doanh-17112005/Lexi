# -*- coding: utf-8 -*-
"""Generate and validate Monday 30/11/2026 defense briefing .docx for LexiLingo.

Strictly enforces skillbaocao Word formatting rules:
- Paper A4 (21.0 x 29.7 cm), margins Top 2.0, Bottom 2.5, Left 3.0, Right 2.0 cm
- Times New Roman everywhere (16pt Bold H1, 14pt Bold H2, 14pt Italic H3, 13pt body)
- 1.5 line spacing, justified body with 1.27 cm first-line indent
- Bullet lists use '- ' only, bold=False on all runs, zero hanging indent, never combined with numbering
- Zero '&' characters, zero backticks, zero 'USD', zero 'Tech'/'KTV'
- All tables uniform 16.0 cm (9071 dxa), plain white background, bold=False, 10pt, black single borders
- Centered automatic PAGE number field in footer
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

OUTPUT_DOCX = Path(
    r"D:\LexiLingo\LexiLingo\docs\academic-report\Tai_Lieu_Bao_Ve_Do_An_LexiLingo_30_11_2026.docx"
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


def add_prose(doc: Document, text: str, *, indent: bool = True, align=WD_ALIGN_PARAGRAPH.JUSTIFY) -> None:
    _assert_clean_text(text)
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(1.27) if indent else Cm(0)
    r = p.add_run(text)
    _set_run_font(r, size_pt=13, bold=False)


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


def add_numbered_item(doc: Document, number_label: str, text: str) -> None:
    _assert_clean_text(text)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(f"{number_label} {text}")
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

    # Rebuild tblGrid explicitly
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
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        if r_idx == 0:
            tbl_hdr = OxmlElement("w:tblHeader")
            tr_pr.append(tbl_hdr)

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


def build_document() -> Document:
    doc = Document()
    _configure_styles(doc)
    _configure_page_and_footer(doc)

    # ===== TRANG BÌA / THÔNG TIN BẢO VỆ =====
    title_lines = [
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ TP.HCM (HUTECH)", 14, True, False),
        ("KHOA CÔNG NGHỆ THÔNG TIN", 14, True, False),
        ("", 13, False, False),
        ("TÀI LIỆU TRÌNH BÀY VÀ BẢO VỆ ĐỒ ÁN CHUYÊN NGÀNH", 16, True, False),
        ("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG HỌC TIẾNG ANH TÍCH HỢP TRÍ TUỆ NHÂN TẠO – LEXILINGO", 15, True, False),
        ("", 13, False, False),
    ]
    for txt, sz, bld, itl in title_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0)
        p.paragraph_format.first_line_indent = Cm(0)
        if txt:
            r = p.add_run(txt)
            _set_run_font(r, size_pt=sz, bold=bld, italic=itl)

    meta_lines = [
        "Ngành: Công nghệ thông tin (<CHUYÊN NGÀNH>)",
        "Giảng viên hướng dẫn: <HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN>",
        "Sinh viên thực hiện: <HỌ VÀ TÊN SINH VIÊN> - MSSV: <MÃ SỐ SV> - Lớp: <MÃ LỚP>",
        "Thời gian báo cáo bảo vệ: Thứ Hai, ngày 30/11/2026",
        "Trạng thái kiểm định cuối cùng: Hoàn tất kiểm thử và sửa lỗi ngày 29/11/2026",
    ]
    for line in meta_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(line)
        _set_run_font(r, size_pt=13, bold=False)

    add_prose(
        doc,
        "Tài liệu này được biên soạn phục vụ trực tiếp cho buổi báo cáo đồ án ngày Thứ Hai 30/11/2026. "
        "Toàn bộ số liệu kiểm thử, độ trễ API, thống kê cơ sở dữ liệu và kịch bản trình diễn bên dưới đều phản ánh đúng trạng thái thực thi thực tế của hệ thống LexiLingo tại thời điểm hoàn tất rà soát ngày 29/11/2026.",
    )

    # ===== PHẦN 1 =====
    add_heading_1(doc, "1. TỔNG QUAN ĐỀ TÀI VÀ BÀI THUYẾT TRÌNH TRỌNG TÂM 5 PHÚT", page_break_before=True)

    add_heading_2(doc, "1.1. Bối cảnh, lý do chọn đề tài và mục tiêu cốt lõi")
    add_prose(
        doc,
        "Người học tiếng Anh tại Việt Nam thường gặp ba rào cản lớn khi sử dụng các nền tảng truyền thống: "
        "nội dung tĩnh khó bám sát năng lực cá nhân theo khung CEFR, thiếu môi trường hội thoại phản hồi ngữ pháp tức thời có giải thích rõ ngữ cảnh, "
        "và sự rời rạc giữa việc học từ vựng rời rạc với luyện tập 6 kỹ năng thực hành.",
    )
    add_prose(
        doc,
        "Mục tiêu của đồ án LexiLingo là xây dựng một nền tảng học tiếng Anh đa nền tảng theo kiến trúc tách biệt dịch vụ, "
        "kết hợp giữa mô hình lặp lại ngắt quãng FSRS, thuật toán truy vết tri thức BKT, hệ thống AI Tutor TRACE-CAG dựa trên đồ thị tri thức KuzuDB, "
        "cùng cổng kiểm duyệt học liệu nghiêm ngặt trên trang quản trị trước khi đưa nội dung đến người học.",
    )

    add_heading_2(doc, "1.2. Kiến trúc hệ thống năm thành phần thực tế")
    add_prose(
        doc,
        "Hệ thống được thiết kế theo mô hình hướng dịch vụ phân tách rạch ròi giữa ứng dụng người học, bảng điều khiển quản trị, máy chủ nghiệp vụ, máy chủ AI và tầng lưu trữ đa mô hình:",
    )
    add_bullet(doc, "Ứng dụng người học Flutter đa nền tảng (mã nguồn tại flutter-app/) phục vụ Web, Android và iOS theo kiến trúc Feature-first Clean Architecture kết hợp Provider.")
    add_bullet(doc, "Bảng điều khiển quản trị Admin Console (mã nguồn tại admin-service/) xây dựng bằng React, TypeScript và Vite, tách biệt hoàn toàn khỏi ứng dụng người học.")
    add_bullet(doc, "Backend Core Service (mã nguồn tại backend-service/) sử dụng FastAPI bất đồng bộ, quản lý xác thực JWT kết hợp Firebase, lộ trình học, SRS FSRS, mini-game, Content Bank và RBAC.")
    add_bullet(doc, "AI Service chuyên biệt (mã nguồn tại ai-service/) sử dụng FastAPI kết hợp Google Gemini, Groq fallback, KuzuDB cho kiến trúc TRACE-CAG, Faster-Whisper STT và Piper/Edge TTS.")
    add_bullet(doc, "Tầng dữ liệu và điều phối gồm PostgreSQL 16 lưu dữ liệu quan hệ, MongoDB 7 lưu hội thoại và chủ đề AI, Redis 7 xử lý cache đa tầng cùng giới hạn tần suất, và Nginx làm Reverse Proxy.")

    add_heading_2(doc, "1.3. Năm điểm nổi bật kỹ thuật cần nhấn mạnh trước Hội đồng")
    add_bullet(doc, "Kiến trúc AI TRACE-CAG có kiểm soát ngân sách truy xuất (retrieval budget) và đồ thị tri thức KuzuDB, kết hợp bộ nhớ hội thoại đa tầng Redis và MongoDB giúp phản hồi chính xác và giảm ảo giác.")
    add_bullet(doc, "Hệ thống thích ứng người học kết hợp FSRS SM-2 cho ôn tập từ vựng, BKT cho làm chủ khái niệm và khung kiểm tra đánh giá đầu vào 6 kỹ năng theo chuẩn CEFR từ A1 đến C2.")
    add_bullet(doc, "Cơ chế cổng kiểm duyệt Content QA Gate (Staged, Needs Review, Verified, Published, Quarantined) chặn tuyệt đối dữ liệu nháp, trùng lặp hoặc sai mã hóa xuất hiện trước người học.")
    add_bullet(doc, "Hệ sinh thái luyện tập đầy đủ gồm 6 mini-game tương tác chống lộ đáp án, sổ tay lỗi sai Mistake Notebook, thư viện sách, tin tức, podcast, video YouTube và lộ trình học Gamification.")
    add_bullet(doc, "Hệ thống bảo vệ an toàn dữ liệu tuyệt đối trong giai đoạn vận hành thử nghiệm thông qua tách bạch CSDL Demo (lexilingo_demo) và sao lưu dự phòng CSDL Live (lexilingo) bằng pg_dump.")

    # ===== PHẦN 2 =====
    add_heading_1(doc, "2. KỊCH BẢN TRÌNH CHIẾU GỢI Ý 12 SLIDE", page_break_before=True)

    add_heading_2(doc, "2.1. Bảng phân bổ 12 Slide và thời lượng thuyết trình")
    add_prose(
        doc,
        "Tổng thời gian trình bày khuyến nghị là từ 10 đến 12 phút (khoảng 5 phút thuyết minh slide, 4 đến 5 phút demo thực tế và thời gian còn lại để trả lời phản biện). "
        "Nội dung từng slide được tóm tắt trong Bảng 2.1 dưới đây.",
    )

    add_simple_table(
        doc,
        "Bảng 2.1: Kịch bản trình chiếu 12 Slide bảo vệ đồ án LexiLingo",
        ["STT", "Tiêu đề Slide", "Thời lượng", "Nội dung hiển thị chính", "Điểm nhấn khi nói"],
        [
            ["1", "Trang bìa đề tài", "20 giây", "Tên đề tài, Trường HUTECH, Khoa CNTT, GVHD, SVTH", "Chào Hội đồng, nêu rõ mục tiêu hệ thống học tiếng Anh tích hợp AI"],
            ["2", "Bài toán thực tế và mục tiêu", "40 giây", "Ba vấn đề người học gặp phải và 4 mục tiêu kỹ thuật của LexiLingo", "Nhấn mạnh tính cá nhân hóa CEFR và AI phản hồi tức thời"],
            ["3", "Tổng quan 13 Actor và 51 Use Case", "45 giây", "Biểu đồ phân bố 51 Use Case trên 10 nhóm chức năng", "Trung thực phân loại 41 hoàn thành, 4 chưa xong, 6 khóa chủ động"],
            ["4", "Kiến trúc hệ thống 5 thành phần", "50 giây", "Sơ đồ Nginx, Flutter, React Admin, FastAPI Backend, AI Service, PG/Mongo/Redis", "Giải thích lý do tách Backend nghiệp vụ và AI Service riêng biệt"],
            ["5", "Thiết kế cơ sở dữ liệu đa mô hình", "40 giây", "ERD PostgreSQL cốt lõi kết hợp MongoDB chat logs và Redis cache", "Dữ liệu quan hệ chặt chẽ ở PG, phi cấu trúc hội thoại ở MongoDB"],
            ["6", "Lõi AI Lexi và kiến trúc TRACE-CAG", "50 giây", "Luồng xử lý KuzuDB Graph, Hybrid Retrieval, Gemini LLM và TTS", "Nhấn mạnh phân tích lỗi ngữ pháp theo khái niệm yếu của người học"],
            ["7", "Thuật toán học thích ứng và Content QA Gate", "45 giây", "Chu kỳ FSRS SM-2 và 4 lớp lọc xuất bản học liệu sạch", "Giải thích cách chặn bản ghi nháp và cách ly bản ghi lỗi"],
            ["8", "Hệ sinh thái học tập 6 kỹ năng và 6 Mini-game", "40 giây", "Khóa học A1-C2, 6 mini-game chống gian lận, Placement Test, Media Hub", "Nhấn mạnh cơ chế gợi ý mô tả nghĩa thay vì lộ đáp án"],
            ["9", "Demo trực tiếp tầng nhẹ đến nặng", "4 phút", "Chạy trực tiếp cổng Learner (:5174) và Admin (:5173)", "Trình diễn mượt theo đúng lộ trình 4 tầng trong Mục 3"],
            ["10", "Kết quả kiểm toán, vá lỗi 29/11/2026", "40 giây", "5 lỗi và điểm nghẽn được phát hiện và khắc phục trước bảo vệ", "Chứng minh thái độ kiểm định thực chất trước ngày báo cáo"],
            ["11", "Tổng hợp kết quả kiểm thử hệ thống", "40 giây", "1.057 test AI, 572 test Backend, 73 test Admin, 55 test Flutter, Chrome E2E", "Số liệu thực tế chạy lại sau bản vá cuối cùng"],
            ["12", "Kết luận và hướng phát triển", "30 giây", "Kết quả đạt được, hạn chế hiện tại và kế hoạch hoàn thiện tiếp theo", "Mở Voice Duplex, bật Reminder Scheduler, duyệt lô từ C1/C2 lên Live"],
        ],
        [600, 1950, 1050, 2900, 2571],
    )

    add_heading_2(doc, "2.2. Kịch bản lời dẫn nói trọng tâm theo từng cụm Slide")
    add_bullet(doc, "Cụm Slide 1 đến 3 (Mở đầu và phạm vi): Kính thưa Quý Thầy Cô trong Hội đồng, em xin trình bày đồ án Xây dựng hệ thống học tiếng Anh tích hợp trí tuệ nhân tạo LexiLingo. Qua quá trình khảo sát bài toán học tập cá nhân hóa từ A1 đến C2, hệ thống đã được chuẩn hóa gồm 13 Actor và 51 Use Case trên 10 nhóm chức năng, trong đó 41 Use Case hoàn thiện sẵn sàng sử dụng, 4 Use Case đang hoàn thiện một phần theo nền tảng và 6 Use Case được khóa chủ động bằng cờ cấu hình để đảm bảo an toàn vận hành.")
    add_bullet(doc, "Cụm Slide 4 đến 8 (Kiến trúc và thuật toán): Điểm khác biệt kỹ thuật cốt lõi của LexiLingo là kiến trúc tách rời giữa Backend Core xử lý nghiệp vụ trên FastAPI kết hợp PostgreSQL, Redis và AI Service xử lý ngôn ngữ tự nhiên bằng Gemini, đồ thị tri thức KuzuDB TRACE-CAG và MongoDB. Nhờ thiết kế này, các bài học từ vựng theo thuật toán lặp lại ngắt quãng FSRS, 6 mini-game luân phiên không lặp từ và trợ lý AI giải thích ngữ pháp có thể mở rộng độc lập. Toàn bộ học liệu đi qua cổng kiểm duyệt Content QA Gate để đảm bảo không lọt từ vựng thử nghiệm hoặc thiếu kiểm chứng tới người học.")
    add_bullet(doc, "Cụm Slide 9 đến 12 (Demo, kiểm thử và kết luận): Sau đây em xin trình diễn trực tiếp hệ thống đang chạy trên môi trường Demo tách biệt hoàn toàn với dữ liệu gốc, đi từ các chức năng cơ bản nhất như kiểm tra sức khỏe dịch vụ, khóa học, flashcard đến các chức năng nặng nhất như AI Lexi Chat, TRACE-CAG và hệ thống quản trị Admin Console.")

    # ===== PHẦN 3 =====
    add_heading_1(doc, "3. KỊCH BẢN DEMO TRỰC TIẾP TỪ CHỨC NĂNG NHỎ NHẤT ĐẾN NẶNG NHẤT", page_break_before=True)

    add_heading_2(doc, "3.1. Cổng dịch vụ, khởi động một lệnh và tài khoản Demo")
    add_prose(
        doc,
        "Trước giờ bảo vệ 15 phút, sinh viên kiểm tra Docker Desktop đã mở và các container PostgreSQL, Redis, MongoDB ở trạng thái healthy, "
        "sau đó khởi chạy toàn bộ 4 dịch vụ chỉ bằng một lệnh duy nhất từ thư mục gốc dự án D:\\LexiLingo\\LexiLingo:",
    )
    add_prose(
        doc,
        "powershell -ExecutionPolicy Bypass -File .\\scripts\\start-demo.ps1 -DbMode demo -SkipSeed",
        indent=False,
    )

    add_simple_table(
        doc,
        "Bảng 3.1: Danh sách địa chỉ truy cập và tài khoản phục vụ Demo ngày 30/11/2026",
        ["Thành phần", "Địa chỉ cục bộ", "Vai trò / Cơ sở dữ liệu", "Thông tin đăng nhập Demo"],
        [
            ["Learner Web (Flutter)", "http://127.0.0.1:5174", "Giao diện người học (CSDL lexilingo_demo)", "demo.learner@lexilingo.dev / DemoLearner2026!"],
            ["Admin Console (React)", "http://127.0.0.1:5173", "Quản trị viên cấp cao (Super Admin)", "demo.admin@lexilingo.dev / DemoAdmin2026!"],
            ["Backend Core API", "http://127.0.0.1:8000/docs", "FastAPI Swagger UI (lexilingo_demo)", "Xác thực JWT Bearer qua /api/v1/auth/login"],
            ["AI Service", "http://127.0.0.1:8001/health", "FastAPI AI, Gemini, KuzuDB, TTS", "Kiểm tra nhanh trạng thái OK và cấu hình"],
        ],
        [2000, 2100, 2400, 2571],
    )

    add_heading_2(doc, "3.2. Lộ trình Demo 4 tầng trên trình duyệt")

    add_heading_3(doc, "Tầng 1: Khởi động, sức khỏe hệ thống, khách vãng lai và hồ sơ cá nhân")
    add_bullet(doc, "Mở nhanh tab http://127.0.0.1:8000/health và http://127.0.0.1:8001/health để cho Hội đồng thấy cả hai dịch vụ lõi đang phản hồi HTTP 200.")
    add_bullet(doc, "Mở Learner Web http://127.0.0.1:5174, đăng nhập tài khoản demo.learner@lexilingo.dev, chỉ rõ thanh trạng thái Lexi Demo Learner hiển thị 1.980 XP, 431 Gems, chuỗi 7 ngày liên tiếp và cấp độ hiện tại.")
    add_bullet(doc, "Mở tab Hồ sơ (Profile) để trình diễn biểu đồ radar đa kỹ năng, thông tin xếp hạng Bronze và thanh tiến trình cấp độ.")

    add_heading_3(doc, "Tầng 2: Khóa học lộ trình, kho từ vựng mở rộng, Flashcard SRS và Gamification")
    add_bullet(doc, "Mở mục Học tập (Lexi Galaxy) hiển thị đủ 6 khóa học CEFR từ A1 đến C2 với lộ trình bài học tuần tự theo từng đơn vị bài.")
    add_bullet(doc, "Mở Kho từ vựng và Phiên ôn tập Flashcard (FSRS), lật thẻ từ vựng như mother hoặc baggage để cho thấy nghĩa tiếng Việt, phiên âm IPA, câu ví dụ song ngữ và 4 nút đánh giá mức nhớ (Lại, Khó, Tốt, Dễ).")
    add_bullet(doc, "Giới thiệu Sổ tay lỗi sai (Mistake Notebook) và Cửa hàng vật phẩm hoặc Bảng thành tựu (48 huy hiệu, 55 vật phẩm cửa hàng).")

    add_heading_3(doc, "Tầng 3: Mini-game thông minh, Ngân hàng 6 kỹ năng và Thư viện đa phương tiện")
    add_bullet(doc, "Mở Trò chơi học tập và khởi tạo nhanh một vòng Word Scramble hoặc Hangman cấp A1: nhấn mạnh tốc độ tải nhanh dưới 1 giây, không lặp lại từ cũ liên tiếp và gợi ý chỉ giải thích nghĩa hoặc mô tả từ mà không làm lộ đáp án.")
    add_bullet(doc, "Mở Thư viện sách (#/books) để thấy danh sách 24 sách phân cấp A1 đến C2 cùng bộ lọc thông minh, và giới thiệu khu vực luyện 6 kỹ năng từ Content Bank.")

    add_heading_3(doc, "Tầng 4: Trợ lý AI Lexi Chat, TRACE-CAG và Bảng điều khiển Admin Console")
    add_bullet(doc, "Mở Lexi AI Chat trên Learner Web, nhập một câu tiếng Anh có lỗi ngữ pháp nhẹ như Yesterday I goed to school hoặc hỏi mẹo dùng mạo từ a và an: trình diễn phản hồi streaming tức thời kèm nút Nghe phát âm.")
    add_bullet(doc, "Chuyển sang tab Admin Console http://127.0.0.1:5173, đăng nhập tài khoản demo.admin@lexilingo.dev để xem bảng tổng quan KPI.")
    add_bullet(doc, "Mở trang Giám sát hệ thống (/admin/monitoring) chứng minh cả PostgreSQL, Redis và AI Service đều hiển thị trạng thái healthy màu xanh.")
    add_bullet(doc, "Mở trang Quản lý từ vựng (/admin/vocabulary) hiển thị 8.722 mục từ vựng với bộ lọc QA (1.674 Published sạch và 7.048 Draft đang chờ duyệt), sau đó mở Content Bank (/admin/content-bank) với 7.180 học liệu và Conversation Topics (/admin/topics) với 68 kịch bản hội thoại AI.")

    add_heading_2(doc, "3.3. Phương án xử lý tình huống dự phòng khi trình diễn")
    add_bullet(doc, "Nếu mạng hội trường chập chờn khiến máy chủ ngoài Gutendex hoặc ảnh bìa Gutenberg không phản hồi, Backend tự động chuyển về danh sách sách dự phòng theo từng cấp độ CEFR trong vài giây mà không treo ứng dụng.")
    add_bullet(doc, "Nếu API Google Gemini bị chậm hoặc chạm hạn mức tạm thời, AI Service tự động ghi nhận metric và có thể kiểm tra ngay trên màn hình Giám sát Admin mà không làm sập máy chủ Backend.")
    add_bullet(doc, "Nếu Hội đồng yêu cầu đối chiếu dữ liệu gốc trong PostgreSQL, mở DBeaver đã kết nối sẵn tới localhost:5432 và đối chiếu trực tiếp hai cơ sở dữ liệu lexilingo_demo và lexilingo.")

    # ===== PHẦN 4 =====
    add_heading_1(doc, "4. KẾT QUẢ KIỂM TOÁN, SỬA LỖI VÀ KIỂM THỬ TOÀN DIỆN NGÀY 29/11/2026", page_break_before=True)

    add_heading_2(doc, "4.1. Các lỗi và điểm nghẽn đã phát hiện và khắc phục trong đợt rà soát cuối")
    add_prose(
        doc,
        "Trong ngày 29/11/2026, đội ngũ đã thực hiện kiểm tra lại toàn bộ các luồng API từ tầng nhẹ nhất đến nặng nhất. "
        "Năm lỗi thực tế và nút thắt hiệu năng đã được phát hiện, sửa chữa triệt để trong mã nguồn và xác minh lại trên dịch vụ đang chạy, tổng hợp tại Bảng 4.1.",
    )

    add_simple_table(
        doc,
        "Bảng 4.1: Kết quả phát hiện và khắc phục lỗi hệ thống ngày 29/11/2026",
        ["Hạng mục", "Hiện tượng trước sửa", "Nguyên nhân gốc rễ", "Kết quả sau sửa (đo thực tế)"],
        [
            ["Giám sát sức khỏe AI Service (/admin/monitoring/services)", "Trả về ai_service: unhealthy dù cổng 8001 chạy bình thường", "Backend ghép /health vào sau AI_SERVICE_URL đã chứa /api/v1 gây lỗi 404", "Hàm _build_ai_health_url chuẩn hóa URL; API và Admin UI hiển thị healthy (201,6 ms)"],
            ["Truy vấn người dùng sai định dạng UUID (/users/{user_id})", "Trả về lỗi HTTP 500 DBAPIError khi truyền chuỗi không phải UUID", "Route nhận user_id kiểu str truyền thẳng xuống câu truy vấn UUID PostgreSQL", "Ép kiểu UUID ở route và kiểm tra an toàn ở UserCRUD.get_by_id; trả HTTP 422 (113,9 ms)"],
            ["Duyệt sách theo cấp độ (/books/browse?level=A1)", "Treo 13.505 ms và trả về danh sách rỗng books: []", "Timeout 12 giây kết hợp APICacheService lưu kết quả rỗng vào cache 7 ngày", "Giảm timeout, chạy song song, đổi khóa cache v2 và fallback sách curated; trả 4 sách trong 4.469 ms"],
            ["Độ trễ 4 mini-game từ vựng và trang quản trị từ vựng", "Game tải 1.661 đến 1.809 ms; danh sách Admin 2.276 ms; Staging Summary 4.087 ms", "Tải toàn bộ 8.722 bản ghi ORM kèm JSON và phân tích lại JSON Staging mỗi lượt", "Truy vấn chiếu cột nhẹ ở game, phân trang SQL ở Admin và cache stat tệp JSON; game còn 471 đến 658 ms, Admin còn 124,4 ms"],
            ["Danh sách chủ đề AI trên Admin (/admin/ai-proxy/topics)", "Trả về danh sách rỗng total: 0 dù cổng học viên có nhiều chủ đề", "Collection stories trong MongoDB trống nên route Admin không lấy bộ chủ đề mẫu", "Bổ sung fallback qua StoryService khi MongoDB trống; Admin hiển thị đủ 68 chủ đề (228,1 ms)"],
        ],
        [1850, 2100, 2400, 2721],
    )

    add_heading_2(doc, "4.2. Tổng hợp kết quả kiểm thử tự động và kiểm thử trực tiếp")
    add_prose(
        doc,
        "Sau khi hoàn tất các bản vá trong Bảng 4.1, toàn bộ các bộ kiểm thử đơn vị, kiểm thử tích hợp, kiểm thử API trực tiếp 4 tầng và kiểm thử E2E bằng trình duyệt Chrome đều được chạy lại trên mã nguồn mới nhất.",
    )

    add_simple_table(
        doc,
        "Bảng 4.2: Số liệu kiểm thử hệ thống sau bản vá cuối cùng ngày 29/11/2026",
        ["Phạm vi kiểm thử", "Công cụ / Lệnh thực thi", "Số lượng kiểm tra", "Kết quả và ghi nhận thực tế"],
        [
            ["AI Service Backend", "pytest -q trên ai-service/.venv", "1.057 test cases", "1.057 đạt, 0 thất bại (56,44 giây)"],
            ["Backend Core Service", "pytest -q trên 28 tệp test cốt lõi và module vừa vá", "572 test cases", "572 đạt, 0 thất bại (78,17 giây)"],
            ["Admin Console Frontend", "pnpm run build:check và vitest run --run", "14 tệp (73 test) và build", "Build thành công (1,21 giây), 73/73 test đạt"],
            ["Flutter Web và Mobile", "flutter analyze và flutter test test/features/vocabulary", "Toàn bộ dự án và 55 test từ vựng", "0 lỗi ở lib/ (4 cảnh báo nhẹ trong 2 test cũ), 55/55 test từ vựng đạt"],
            ["API trực tiếp Tầng 1 đến Tầng 4", "Script Python gọi trực tiếp cổng 8000 và 8001", "Hơn 55 endpoint qua 4 tầng", "Toàn bộ endpoint lõi HTTP 200 (trừ user non-UUID chủ đích HTTP 422); AI Lexi và TRACE-CAG và TTS hoạt động thực"],
            ["Chrome E2E hai cổng Web", "Trình duyệt Chrome trên 127.0.0.1:5174 và 127.0.0.1:5173", "7 luồng Learner và 5 luồng Admin", "0 console errors; Admin 0 lỗi HTTP; Learner 0 lỗi API lõi (3 ảnh bìa Gutenberg ngoài trả 503)"],
        ],
        [1850, 2350, 1750, 3121],
    )

    add_heading_2(doc, "4.3. Đối chiếu trung thực cơ sở dữ liệu và trạng thái 51 Use Case")
    add_prose(
        doc,
        "Một nguyên tắc bắt buộc của dự án là không tự ý ghi đè dữ liệu lên cơ sở dữ liệu sản xuất cục bộ (lexilingo) khi chưa có phê duyệt chính thức và không tự gán nhãn VERIFIED cho các từ vựng chưa qua biên tập viên rà soát. "
        "Kết quả truy vấn trực tiếp từ PostgreSQL ngày 29/11/2026 được đối chiếu rõ ràng trong Bảng 4.3.",
    )

    add_simple_table(
        doc,
        "Bảng 4.3: Đối chiếu số liệu trực tiếp PostgreSQL (Demo lexilingo_demo và Live lexilingo)",
        ["Bảng dữ liệu / Chỉ tiêu", "CSDL Demo (lexilingo_demo)", "CSDL Live (lexilingo)", "Ghi chú kiểm định"],
        [
            ["Tổng số vocabulary_items", "8.722 bản ghi", "15 bản ghi (đã backup pg_dump)", "Live giữ nguyên an toàn; Demo phục vụ báo cáo"],
            ["Từ vựng đã xuất bản sạch (Published)", "1.674 từ (A1:549, A2:448, B1:269, B2:153, C1:123, C2:132)", "15 từ", "Lọc bỏ 0 bản ghi lỗi khỏi luồng học"],
            ["Từ vựng Draft chờ kiểm duyệt (NEEDS_REVIEW)", "7.048 từ (A1:388, A2:755, B1:1.680, B2:1.477, C1:1.377, C2:1.371)", "0 từ", "Không tự động gắn nhãn VERIFIED"],
            ["Kho từ Mini-game (game_words)", "1.688 từ (A1:545, A2:448, B1:275, B2:158, C1:126, C2:136)", "44 từ", "Loại bỏ hoàn toàn gợi ý làm lộ đáp án"],
            ["Ngân hàng học liệu (content_bank_items)", "7.180 học liệu (1.800 Published, 5.380 Draft)", "0 học liệu", "Bao phủ speaking, listening, reading, writing, grammar, dialogue, vocabulary, sentence"],
            ["Khóa học, đơn vị bài và bài học", "6 khóa học, 18 unit, 60 lesson", "6 khóa học, 6 unit, 6 lesson", "Đủ 6 cấp độ A1 đến C2 trên Demo"],
            ["Thành tựu, cửa hàng và người dùng", "48 thành tựu, 55 vật phẩm, 3 tài khoản Demo", "48 thành tựu, 55 vật phẩm, 34 tài khoản", "Chứa đầy đủ tài khoản Learner và Super Admin"],
        ],
        [2600, 2350, 1950, 2171],
    )

    add_prose(
        doc,
        "Về mặt chức năng nghiệp vụ theo kết quả kiểm toán mã nguồn tại docs/use-cases/README.md, hệ thống gồm 13 Actor (5 Actor chính và 8 Actor bên ngoài) với 51 Use Case (UC01 đến UC51) thuộc 10 nhóm: "
        "41 Use Case đã hoàn thành đầy đủ, 4 Use Case hoàn thiện một phần theo nền tảng (UC04 Facebook OAuth trên Web, UC13 đồng bộ ngoại tuyến tắt trên trình duyệt qua kIsWeb, UC34 tìm người học lân cận, UC45 Content Agent ETL) và 6 Use Case đang bị khóa chủ động qua cờ cấu hình an toàn (UC06 Admin Email OTP, UC24 đàm thoại song công Voice Duplex, UC25 Ollama cục bộ và TRACE-CAG đồ thị ngoài, UC35 thanh toán IAP trên Web Beta, UC38 và UC51 lập lịch nhắc ôn FSRS).",
    )

    # ===== PHẦN 5 =====
    add_heading_1(doc, "5. BỘ 18 CÂU HỎI PHẢN BIỆN THƯỜNG GẶP VÀ CÂU TRẢ LỜI MẪU", page_break_before=True)

    add_heading_2(doc, "5.1. Nhóm câu hỏi về Kiến trúc hệ thống và Cơ sở dữ liệu")

    add_bullet(doc, "Câu 1: Tại sao nhóm tách Backend Service và AI Service thành hai máy chủ FastAPI riêng biệt thay vì gộp chung một dịch vụ? Trả lời: Việc tách riêng giúp Backend giữ thời gian phản hồi nhanh và ổn định cho các thao tác CRUD, giao dịch XP/Gems và SRS trên PostgreSQL, trong khi AI Service xử lý tác vụ nặng như gọi mô hình Gemini, suy luận đồ thị tri thức KuzuDB và tổng hợp âm thanh TTS. Nếu dịch vụ AI gặp chậm trễ hoặc chạm giới hạn API bên ngoài, ứng dụng học tập cốt lõi vẫn không bị nghẽn tài nguyên hay sập theo.")
    add_bullet(doc, "Câu 2: Tại sao hệ thống dùng đồng thời cả PostgreSQL, MongoDB và Redis? Trả lời: Mỗi công nghệ giải quyết đúng loại dữ liệu phù hợp nhất: PostgreSQL quản lý dữ liệu có cấu trúc chặt chẽ và toàn vẹn giao dịch (người dùng, ví Gems, bài học, từ vựng SRS); MongoDB lưu lịch sử tin nhắn hội thoại đa lượt và kịch bản chủ đề linh hoạt; Redis đảm nhiệm cache tốc độ cao, lưu token khóa, giới hạn tần suất và bộ nhớ ngữ cảnh tức thời cho AI.")
    add_bullet(doc, "Câu 3: Tại sao trên bảng đối chiếu vẫn thấy CSDL live lexilingo chỉ có 15 từ vựng trong khi demo có 8.722 từ? Trả lời: Đây là quy tắc an toàn kỹ thuật nhằm tránh ghi đè dữ liệu gốc đang có 34 tài khoản người dùng khi chưa qua phê duyệt phát hành chính thức. Toàn bộ dữ liệu mở rộng đã được sao lưu dự phòng bản gốc bằng pg_dump và kiểm thử đầy đủ trên môi trường cách ly lexilingo_demo cùng phương án import idempotent sẵn sàng chạy khi chủ dự án phê duyệt.")
    add_bullet(doc, "Câu 4: Khi bảng vocabulary_items tăng lên gần 9.000 dòng, hệ thống xử lý hiệu năng truy vấn như thế nào? Trả lời: Nhóm đã tối ưu theo hướng truy vấn chiếu cột nhẹ (chỉ lấy ID, từ, nghĩa, cấp độ và thẻ trạng thái) để lọc trước khi hydrate đầy đủ JSON bản dịch, kết hợp đếm và phân trang trực tiếp trên SQL cho Admin API và cache tĩnh theo mtime của tệp staging JSON, giúp giảm độ trễ từ 2 đến 4 giây xuống mức 124 ms ở Admin và khoảng 470 đến 650 ms ở mini-game.")
    add_bullet(doc, "Câu 5: Khi chuyển giữa bản Flutter Mobile và Flutter Web, cơ chế lưu trữ cục bộ khác nhau thế nào? Trả lời: Trên Mobile, Flutter sử dụng SQLite cục bộ và hàng đợi BackgroundSyncQueueService để hỗ trợ học ngoại tuyến; trên nền tảng Web do hạn chế truy cập tệp nhị phân SQLite và yêu cầu đồng bộ trực tiếp, cờ skipDatabase được bật theo kIsWeb và giao diện thông báo trung thực trạng thái này.")
    add_bullet(doc, "Câu 6: Vai trò của Nginx trong kiến trúc triển khai Docker là gì? Trả lời: Nginx đóng vai trò cổng điều phối ngược thống nhất (Reverse Proxy), định tuyến lưu lượng API /api/v1 tới Backend và AI Service, thiết lập chính sách CORS an toàn và hỗ trợ giới hạn tốc độ truy cập ngay ở tầng biên trước khi vào ứng dụng.")

    add_heading_2(doc, "5.2. Nhóm câu hỏi về Trí tuệ nhân tạo, thuật toán học tập và kiểm duyệt dữ liệu")

    add_bullet(doc, "Câu 7: Kiến trúc TRACE-CAG khác gì so với việc gọi Gemini LLM thông thường? Trả lời: Thay vì gửi trực tiếp câu hỏi lên LLM gây tốn token và dễ sai ngữ cảnh, TRACE-CAG thực hiện truy vấn lai giữa đồ thị tri thức KuzuDB chứa quan hệ khái niệm ngữ pháp và bộ lọc từ vựng liên quan trong ngân sách độ trễ khống chế (240 ms cho bước retrieval), phát hiện chính xác khái niệm mà người học hay mắc lỗi để chẩn đoán và cá nhân hóa phản hồi.")
    add_bullet(doc, "Câu 8: Nếu Google Gemini API gặp lỗi hoặc hết hạn mức miễn phí trong lúc vận hành thì sao? Trả lời: Hệ thống có bộ đếm hạn mức QuotaGuard và lớp dự phòng đa tầng bao gồm bộ nhớ cache câu trả lời theo ngữ cảnh trên Redis, khả năng chuyển sang Groq Cloud nếu cấu hình khóa dự phòng, và phản hồi an toàn thân thiện thay vì để giao diện báo lỗi thô.")
    add_bullet(doc, "Câu 9: Nhóm làm sao đảm bảo 7.048 từ vựng sinh mở rộng không làm giảm chất lượng học liệu? Trả lời: Hệ thống áp dụng Content QA Gate bắt buộc mọi bản ghi nhập mới từ staging hoặc AI sinh ra phải mang trạng thái DRAFT và NEEDS_REVIEW. Cả API từ vựng người học lẫn bộ chọn từ mini-game đều kiểm tra thẻ xuất bản nghiêm ngặt, chỉ đưa 1.674 từ đã xác minh nguồn sạch (PUBLISHED và CONFIRMED_SOURCE) ra hiển thị cho học viên.")
    add_bullet(doc, "Câu 10: Thuật toán FSRS SM-2 hoạt động trong phần ôn tập từ vựng như thế nào? Trả lời: Sau mỗi lần người học lật Flashcard và chọn mức độ nhớ từ Lại, Khó, Tốt đến Dễ, hệ thống cập nhật độ ổn định trí nhớ (stability), độ khó và tính ngày ôn tập tiếp theo (next_review_at), đồng thời đồng bộ trạng thái khái niệm liên quan cho mô-đun đánh giá năng lực.")
    add_bullet(doc, "Câu 11: Nhóm giải quyết tình trạng người học chơi mini-game bị lặp từ cũ và gợi ý làm lộ đáp án ra sao? Trả lời: Dịch vụ game_rotation_service ưu tiên chia nhóm từ theo thứ tự chưa từng gặp, lâu chưa ôn và cần ôn tập lại dựa trên bảng user_vocabulary_encounters, đảm bảo không trùng từ trong cùng một lượt. Các từ gợi ý ở Hangman hay Word Scramble được kiểm tra lọc bỏ chính từ đáp án và chỉ hiển thị định nghĩa hoặc mô tả tiếng Anh, tiếng Việt.")
    add_bullet(doc, "Câu 12: Các bài tập 6 kỹ năng (Nghe, Nói, Đọc, Viết, Ngữ pháp, Hội thoại) được tổ chức lưu trữ như thế nào? Trả lời: Toàn bộ được chuẩn hóa trong bảng đa năng content_bank_items sử dụng lược đồ thống nhất cho payload, độ khó CEFR, chủ đề và trạng thái QA, giúp API adaptive-session phục vụ cả 6 kỹ năng qua một cấu trúc nhất quán.")

    add_heading_2(doc, "5.3. Nhóm câu hỏi về Kiểm thử, bảo mật, vận hành và hướng phát triển")

    add_bullet(doc, "Câu 13: Hệ thống bảo vệ an toàn các khóa bí mật AI và quyền quản trị như thế nào? Trả lời: Khóa AI_ADMIN_API_KEY của AI Service không bao giờ được cấp xuống trình duyệt. Mọi thao tác quản trị từ Admin Console đều gửi JWT qua Backend, Backend kiểm tra vai trò Admin hoặc Super Admin dựa trên RBAC rồi mới đính kèm khóa nội bộ ở phía máy chủ để chuyển tiếp qua tuyến admin_ai_proxy.")
    add_bullet(doc, "Câu 14: Vì sao một số tính năng như Voice Duplex, Ollama hoặc thanh toán IAP Web đang bị tắt? Trả lời: Đó là chiến lược quản trị phát hành bằng cờ cấu hình nhằm đảm bảo phạm vi đồ án tập trung ổn định những tính năng lõi đã kiểm thử kỹ. Việc thanh toán trên Web Beta được khóa chủ động để nhường cổng IAP thực cho ứng dụng di động Mobile RevenueCat, còn Voice Duplex và Reminder Scheduler đã có khung mã nguồn sẵn sàng mở khi có hạ tầng GPU và SMTP chính thức.")
    add_bullet(doc, "Câu 15: Cơ chế chống gian lận điểm XP và Gems trong mini-game được thực hiện ở đâu? Trả lời: Backend kiểm soát thời gian tối thiểu hoàn thành lượt chơi, khóa tính điểm trùng lặp theo khóa phiên duy nhất và chuẩn hóa định mức XP theo cấp độ CEFR phía máy chủ thay vì tin tưởng số điểm gửi từ trình duyệt.")
    add_bullet(doc, "Câu 16: Độ tin cậy của số liệu kiểm thử đạt mức nào trước buổi bảo vệ? Trả lời: Toàn bộ 1.057 test AI Service, 572 test Backend cốt lõi, 73 test Admin React và 55 test từ vựng Flutter đều được chạy lại trực tiếp sau bản vá cuối ngày 29/11/2026 và đạt 100 phần trăm. Ngoài ra hệ thống còn vượt qua kiểm thử trực tiếp hơn 55 API và kiểm thử trình duyệt Chrome trên cả hai cổng giao diện.")
    add_bullet(doc, "Câu 17: Hạn chế lớn nhất của phiên bản hiện tại là gì? Trả lời: Thứ nhất là phần sách bên ngoài phụ thuộc một phần vào độ ổn định kết nối tới máy chủ Gutenberg (nên trong đợt thử nghiệm có 3 yêu cầu tải ảnh bìa trả 503 dù danh sách sách dự phòng vẫn hiện đầy đủ). Thứ hai là đề thi IELTS mẫu hiện đang giữ trạng thái chưa xuất bản do chưa hoàn thiện tệp âm thanh gốc có bản quyền, và 7.048 từ vựng ở mức Draft cần biên tập viên rà soát trước khi nâng cấp toàn bộ lên Live.")
    add_bullet(doc, "Câu 18: Hướng phát triển tiếp theo sau đồ án chuyên ngành là gì? Trả lời: Trước mắt là hoàn tất quy trình kiểm duyệt để nhập lô từ vựng sạch lên cơ sở dữ liệu Live, bổ sung âm thanh chuẩn cho bộ đề IELTS, kích hoạt tác vụ nhắc ôn tập tự động FSRS qua FCM và Email, đồng thời mở khóa đàm thoại giọng nói song công thời gian thực trên nền AI Service đã sẵn sàng.")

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

    # Check footer PAGE field
    footer_xml = doc.sections[0].footer.paragraphs[0]._p.xml
    if "PAGE" not in footer_xml:
        errors.append("Footer missing automatic PAGE field")

    if errors:
        raise AssertionError("Validation failed:\n" + "\n".join(errors))

    print(
        f"VALIDATION PASSED: paragraphs={len(doc.paragraphs)}, tables={len(doc.tables)}, "
        f"size_bytes={path.stat().st_size}"
    )


if __name__ == "__main__":
    build_document()
    validate_docx(OUTPUT_DOCX)
