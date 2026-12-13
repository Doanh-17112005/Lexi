# Bộ Hướng Dẫn và Tệp Draw.io Vẽ Lại Use Case LexiLingo

Thư mục này chứa toàn bộ **21 sơ đồ Use Case** (1 sơ đồ tổng quát + 20 sơ đồ đặc tả chi tiết `UC01–UC20`) dưới cả hai định dạng:
- Tệp `.drawio` (mở trực tiếp trên `app.diagrams.net` hoặc Draw.io Desktop để chỉnh sửa, kéo thả hoặc vẽ tay lại).
- Tệp `.png` đơn sắc nền trắng nét đen đã nhúng sẵn trong báo cáo Word.

## Quy ước vẽ tay chuẩn UML khi vẽ lại
- **Mũi tên liên kết Actor – Use Case**: nét liền không mũi tên nối từ tác nhân đến Use Case chính.
- **Mũi tên `«include»` (bắt buộc)**: nét đứt có mũi tên mở hướng **từ Use Case chính trỏ tới Use Case con bên trên**.
- **Mũi tên `«extend»` (mở rộng tùy chọn)**: nét đứt có mũi tên mở hướng **từ Use Case mở rộng bên dưới/bên phải trỏ về Use Case chính**.
- **Khung hệ thống**: hình chữ nhật nét liền bao quanh các Use Case (tác nhân nằm ngoài khung).

## Bảng đặc tả chi tiết 20 Use Case để vẽ lại

| Mã | Tên tệp `.drawio` / `.png` | Tác nhân (Actor) | Nhánh `«include»` | Nhánh `«extend»` |
|---|---|---|---|---|
| UC01 | `uc01_xac_thuc_tai_khoan.drawio` | Guest, Learner, Admin, Super Admin | Kiểm tra tài khoản hoạt động; Xác thực mật khẩu hoặc OAuth Google; Cấp cặp JWT và Refresh Token | Báo lỗi sai thông tin; Đặt lại mật khẩu qua Email; Thu hồi phiên đăng nhập |
| UC02 | `uc02_kham_pha_ho_so.drawio` | Guest, Learner | Xem danh mục khóa học và từ vựng mẫu; Hiển thị hồ sơ học viên | Cập nhật mục tiêu và sở thích CEFR; Chuyển ngôn ngữ giao diện VI và EN; Cấu hình nhắc học trong ngày |
| UC03 | `uc03_danh_gia_cefr.drawio` | Learner | Tải bộ câu hỏi phân tầng 6 kỹ năng; Chấm điểm và tính bậc CEFR A1 đến C2; Lưu hồ sơ năng lực đầu vào | Đề xuất khóa học phù hợp trình độ; Xem chi tiết điểm từng kỹ năng |
| UC04 | `uc04_hoc_khoa_hoc_ngu_phap.drawio` | Learner | Tải lộ trình Unit và Lesson; Thực hiện bài tập và Grammar Quiz; Lưu tiến độ hoàn thành bài học | Xem giải thích ngữ pháp tiếng Việt; Cộng điểm XP chống trùng lặp; Ghi câu sai vào Sổ lỗi sai |
| UC05 | `uc05_luyen_6_ky_nang_ielts.drawio` | Learner | Chọn kỹ năng hoặc đề thi IELTS Published; Nộp bài làm và chấm điểm theo tiêu chí; Lưu lịch sử lượt thi và Band điểm | Xem phản hồi chi tiết theo từng tiêu chí; Mở luồng AI Writing Diff View cho bài viết |
| UC06 | `uc06_ai_writing_diff_view.drawio` | Learner | Lọc an toàn đầu vào qua AI Safety; Gọi mô hình LLM qua QuotaGuard; Hiển thị so sánh trực tiếp và song song | Chuyển dự phòng khi chạm hạn mức 429; Xem thẻ giải thích lỗi tiếng Việt; Lưu cụm lỗi vào Sổ lỗi sai |
| UC07 | `uc07_so_loi_sai.drawio` | Learner | Tải danh sách lỗi theo kỹ năng và trạng thái; Hiển thị đáp án đúng và giải thích tiếng Việt | Lọc lỗi từ bài học hoặc Writing Diff; Ôn tập và đánh dấu đã khắc phục; Mở lại hoặc xóa mục lỗi |
| UC08 | `uc08_tu_vung_fsrs.drawio` | Learner | Tra cứu từ vựng CEFR và Lexi Galaxy; Lên lịch lặp lại ngắt quãng FSRS; Cập nhật trạng thái ghi nhớ thẻ | Lưu nhanh từ vào danh sách đánh dấu; Xem lại từ đã lưu trong phiên học; Tạo và quản lý Bộ thẻ từ vựng |
| UC09 | `uc09_luyen_phat_am_nghe.drawio` | Learner | Phát âm thanh mẫu theo tốc độ tùy chọn; Ghi âm giọng đọc của học viên; Chấm điểm phát âm từng âm vị IPA | Bật hoặc tắt âm thanh phản hồi hệ thống; Xem nhận xét sửa phát âm tiếng Việt |
| UC10 | `uc10_sau_tro_choi_hoc_tap.drawio` | Learner | Khởi tạo phiên trò chơi theo bậc CEFR; Nộp kết quả từng lượt và chấm điểm; Lưu lịch sử phiên và từ vựng đã gặp | Cộng XP chống trùng phiên hoàn thành; Mở khóa thành tựu trò chơi; Chơi lại vòng ôn tập từ sai |
| UC11 | `uc11_tai_nguyen_da_phuong_tien.drawio` | Learner | Tải nguồn YouTube, Tin tức, Podcast hoặc Sách; Hiển thị nội dung và phụ đề đồng bộ | Chạm từ để dịch ngữ cảnh tiếng Việt; Làm Quiz đọc hiểu sau nội dung; Lưu từ mới vào Sổ từ vựng |
| UC12 | `uc12_tro_ly_ai_lexi_tts.drawio` | Learner | Kiểm tra AI Safety và định tuyến ý định; Sinh phản hồi song ngữ từ Cloud LLM; Lưu lịch sử hội thoại vào MongoDB | Bật hoặc tắt tự động đọc giọng nói TTS; Nghe lại từng tin nhắn theo yêu cầu; Chuyển dự phòng khi quá tải API |
| UC13 | `uc13_luyen_noi_chu_de.drawio` | Learner | Chọn chủ đề hội thoại và cấp độ CEFR; Nhận dạng giọng nói thành văn bản STT; Phản hồi hội thoại và chấm độ trôi chảy | Gợi ý câu trả lời mẫu tiếng Anh; Sửa lỗi diễn đạt bằng tiếng Việt |
| UC14 | `uc14_gamification_streak_league.drawio` | Learner | Ghi nhận giao dịch XP chống trùng lặp; Cập nhật chuỗi Streak và hoạt động ngày; Kiểm tra điều kiện mở 48 Thành tựu | Kích hoạt bảo vệ Streak Freeze; Xem bảng xếp hạng League tuần; Theo dõi bạn bè và bảng tin hoạt động |
| UC15 | `uc15_vi_gems_cua_hang.drawio` | Learner | Xem số dư Gems và lịch sử giao dịch ví; Duyệt danh mục vật phẩm cửa hàng | Mua vật phẩm và kiểm tra số dư Gems; Kích hoạt XP Boost hoặc trang bị Avatar |
| UC16 | `uc16_weekly_ai_recap_quiz.drawio` | Learner | Đối chiếu Radar 6 kỹ năng với 7 ngày trước; Tổng hợp Top 3 lỗi từ Sổ lỗi sai; Hiển thị chỉ số XP, chuỗi và từ đã ôn | Sinh Mini-Quiz 5 câu đánh trúng 3 lỗi; Nộp bài xem giải thích và cộng XP; Giảm ưu tiên lỗi đã khắc phục |
| UC17 | `uc17_quan_tri_nguoi_dung_rbac.drawio` | Admin, Super Admin | Xem danh sách tài khoản và quyền vai trò; Ghi nhật ký kiểm toán AuditLog | Khóa hoặc mở khóa tài khoản học viên; Đổi vai trò và cấu hình hệ thống cấp cao; Giám sát sức khỏe và hạn mức AI |
| UC18 | `uc18_quan_tri_khoa_hoc_tu_vung_ielts.drawio` | Admin, Super Admin | Xem và lọc danh mục học liệu hệ thống; Xác thực dữ liệu biểu mẫu theo bậc CEFR | Tạo và cập nhật Khóa học hoặc Bài học; Quản lý 8.723 Từ vựng và Ngữ pháp; Tạo và xuất bản đề thi IELTS |
| UC19 | `uc19_kiem_duyet_content_bank_qa.drawio` | Admin, Super Admin | Kiểm tra trùng lặp bằng mã băm near_dup_hash; Xem trước nội dung đa kỹ năng; Ghi vết lịch sử ContentBankAuditLog | Nhập hàng loạt học liệu chờ duyệt; Phê duyệt hoặc từ chối kèm ghi chú QA; Xuất bản học liệu sang PUBLISHED |
| UC20 | `uc20_tac_vu_tu_dong_dinh_ky.drawio` | System Scheduler | Chụp mốc điểm 6 kỹ năng phục vụ Weekly Recap; Tổng kết xếp hạng League cuối tuần; Xử lý Event Stream và dọn dẹp phiên cũ | Gửi nhắc Streak và Word of the Day qua FCM; Thử lại tác vụ lỗi theo chu kỳ Celery |