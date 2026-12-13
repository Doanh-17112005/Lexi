# Báo Cáo Kiểm Định Hồ Sơ Đồ Án Chuyên Ngành LexiLingo (Chuẩn 5 Chương)

Ngày cập nhật kiểm định: `2026-12-13`

## 1. Tệp đầu ra chính thức và Bộ hồ sơ vẽ lại Use Case

- Tài liệu Word chuẩn 5 chương: `D:\LexiLingo\LexiLingo\docs\academic-report\Bao_Cao_Do_An_Chuyen_Nganh_LexiLingo_Chuan_5Chuong.docx` (`7,140,287` bytes — ~`7.14 MB`)
- Tài liệu PDF chuẩn 5 chương: `D:\LexiLingo\LexiLingo\docs\academic-report\Bao_Cao_Do_An_Chuyen_Nganh_LexiLingo_Chuan_5Chuong.pdf` (`5,706,125` bytes — ~`5.71 MB`)
- Bộ sơ đồ Draw.io, StarUML và ảnh (`22` `.drawio` + `1` `.mdj` + `23` `.png` + tài liệu hướng dẫn): `D:\LexiLingo\LexiLingo\docs\academic-report\drawio_use_cases\`
  - `00_use_case_tong_quat.drawio` / `.png` (Use Case tổng quát dạng mở tỏa tia nền trắng, không khung bao, `OVERVIEW_RADIAL_CROSSINGS = 0`)
  - `uc01_xac_thuc_tai_khoan.drawio` / `.png` đến `uc20_tac_vu_tu_dong_dinh_ky.drawio` / `.png` (`20` Use Case chi tiết kèm nhánh `«include»` và `«extend»`, đã bỏ dòng ghi chú kỹ thuật nghiêng dưới đáy khung)
  - `erd_20_thuc_the.mdj` (`223,986` bytes, dự án StarUML 3.0.2 mở trực tiếp, `MDJ_REF_ERRORS = 0`) / `erd_20_thuc_the.png` (`270,848` bytes, `3502x2692`, bố cục 4×5 chuẩn StarUML với ký hiệu Crow's Foot, `BOX_OVERLAPS = 0`, `LINE_THROUGH_BOX = 0`, `LINE_CROSSINGS = 0`), cùng `erd_20_thuc_the.drawio` và `class_diagram_core.png`
  - Tài liệu đặc tả hướng dẫn vẽ tay: `D:\LexiLingo\LexiLingo\docs\academic-report\drawio_use_cases\HUONG_DAN_VE_LAI_USE_CASE.md`
- Thư mục sơ đồ kỹ thuật bổ sung (`PlantUML` đơn sắc): `D:\LexiLingo\LexiLingo\docs\academic-report\figures_v3\` (`seq_01_writing_diff_mistake.png`, `seq_02_weekly_recap_quiz.png`, `seq_03_vocab_fsrs_content_qa.png`, `arch_system_microservices.png`, `state_content_qa_fsrs.png`)

## 2. Cơ cấu phân trang chuẩn HUTECH và `skillbaocao`

Kết quả đo trực tiếp từ Microsoft Word COM (`ExportAsFixedFormat` PDF):

| Thành phần | Trang vật lý PDF | Trang đánh số in | Số trang | Kiểm tra quy chuẩn |
|---|---|---|---|---|
| Phần mở đầu (`Trang bìa`, `Trang phụ bìa`, `Lời cam đoan`, `Lời cảm ơn`, `Lời mở đầu`, `Mục lục`, `Danh mục Bảng`, `Danh mục Hình`, `Danh mục Chữ viết tắt`) | 1–12 | Ẩn số trang (không có số trang, không dùng số La Mã) | 12 | Đạt (`0` số La Mã, Trang bìa 2 cột `HỌ VÀ TÊN \| MSSV` gọn 1 trang) |
| Nội dung chính 5 chương (`CHƯƠNG 1` đến `TÀI LIỆU THAM KHẢO`) | 13–77 | `1–65` (số Ả Rập căn giữa lề dưới) | **65** | **Đạt** (`CHƯƠNG 1` bắt đầu đúng trang in `1`) |
| **Tổng toàn quyển** | **1–77** | **1–65** | **77** | **Đạt** |

Chi tiết điểm bắt đầu các phần chính (`Heading 1`):
- `CHƯƠNG 1: TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT NGHIỆP VỤ`: vật lý 13 (trang in `1`)
- `CHƯƠNG 2: PHÂN TÍCH VÀ THIẾT KẾ CƠ SỞ DỮ LIỆU`: vật lý 25 (trang in `13`, `Hình 2.1` ERD chuẩn StarUML ở vật lý 27 / trang in `15`)
- `CHƯƠNG 3: PHÂN TÍCH THIẾT KẾ HƯỚNG ĐỐI TƯỢNG`: vật lý 34 (trang in `22`)
- `CHƯƠNG 4: HIỆN THỰC HÓA, KIỂM THỬ VÀ ĐÁNH GIÁ`: vật lý 53 (trang in `41`)
- `CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN`: vật lý 74 (trang in `62`)
- `TÀI LIỆU THAM KHẢO`: vật lý 76 (trang in `64`–`65`, gồm `13` tài liệu và nền tảng học tiếng Anh)

## 3. Kết quả kiểm toán quy chuẩn tự động (`verify_docx_compliance_v3`)

- Tổng đoạn văn bản: `647`
- Tổng bảng biểu: `44` (`1` khung bảng tiêu đề từ mẫu bìa HUTECH + `43` bảng nội dung chuẩn `16.0 cm` cố định, nền trắng hoàn toàn, chữ thường toàn bộ kể cả tiêu đề)
- Tổng hình ảnh nhúng: `53` (`21` sơ đồ Use Case vẽ từ bộ Draw.io/PNG đơn sắc + `1` ERD `20` thực thể + `1` Biểu đồ lớp + `3` Biểu đồ tuần tự + `1` Kiến trúc hệ thống + `1` Vòng đời QA/FSRS + `25` ảnh chụp giao diện thực tế đã tối ưu)
- Mục lục tự động: `TOC_COUNT=1`, `TOF_COUNT=2` (`DANH MỤC BẢNG` và `DANH MỤC HÌNH`)
- Yêu cầu chức năng (`FR01–FR20`) và Phi chức năng (`NFR01–NFR08`): trình bày bằng danh sách gạch đầu dòng `- ` thuần túy (không lập bảng theo đúng `skillbaocao`).
- Kiểm tra vi phạm tự động: `amp_hits = 0`, `backtick_hits = 0`, `usd_hits = 0`, `ktv_hits = 0`, `roman_hits = 0`, `bracket_citation_hits = 0` (cấm hoàn toàn `[N]` trong toàn bộ văn bản), `hybrid_bullet_hits = 0`, `bold_bullet_hits = 0`, `indented_bullet_hits = 0`, `bold_table_runs = 0`, `shaded_table_cells = 0`, `autofit_tables = 0`, `PLACEHOLDER_HITS = 0`, `PAREN_IN_DOCX_STRUCT = 0` (`PAREN_HITS = 0` trên toàn bộ tiêu đề mục, tên bảng và chú thích hình).
- Kiểm tra trực quan ảnh kết xuất: `erd_20_thuc_the.png`, `page_10.png` (`Danh mục Hình`), `page_26.png`–`page_28.png` (`Hình 2.1` chuẩn StarUML rõ nét trên trang in `15` và `Bảng 2.2`–`2.3`), `page_13.png`–`page_14.png` (Chương 1 và Bảng 1.1 sạch trích dẫn `[N]`), `page_35.png` (Chương 3 không còn `[4], [5], [7]`), `page_76.png` (cuối Chương 5), `page_77.png`–`page_78.png` (`TÀI LIỆU THAM KHẢO` chỉ giữ `13` nguồn liên quan tiếng Anh).

## 4. Thông tin chính thức đã điền đầy đủ (0 ô chờ còn sót)

- Chuyên ngành: **CÔNG NGHỆ PHẦN MỀM** (Ngành: **CÔNG NGHỆ THÔNG TIN**)
- Giảng viên hướng dẫn: **Nguyễn Đình Ánh**
- Nhóm sinh viên thực hiện: **Nguyễn Vân Doanh** (MSSV `2380600287`), **Lê Công Danh** (MSSV `2380600270`).
- Trạng thái rà soát toàn văn bản: `PLACEHOLDER_HITS = 0` (sẵn sàng in nộp ngay hoặc thay hình vẽ tay Use Case nếu muốn).
