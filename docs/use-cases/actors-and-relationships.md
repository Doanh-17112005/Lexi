# Đặc tả Actor và Quan hệ Use Case — LexiLingo

## 1. Danh sách Actor chính (Primary Actors — 5 Actor)

| Mã | Tên Actor | Loại | Mô tả vai trò trong mã nguồn thực tế | Điểm truy cập chính |
|---|---|---|---|---|
| A01 | Guest (Khách vãng lai) | Người dùng chưa xác thực | Xem danh mục khóa học công khai, làm gói học thử 3 câu không cần đăng nhập, xem sách/tin tức/YouTube công khai, thực hiện đăng ký hoặc đăng nhập. | `guest.py`, `GuestTrialShellPage`, `WelcomePage`, `LoginPage` |
| A02 | Learner (Học viên — `user`, `role_level = 0`) | Người dùng đã xác thực | Kế thừa quyền truy cập công khai của Guest; thực hiện kiểm tra trình độ, học khóa học, luyện 6 kỹ năng, thi IELTS, ôn tập FSRS, chơi 6 mini-game, trò chuyện và luyện nói với Lexi AI, tham gia gamification, cộng đồng và quản lý hồ sơ cá nhân. | `flutter-app/lib/features/*`, `backend-service` learner routes, `ai-service` |
| A03 | Admin (Quản trị viên — `admin`, `role_level = 1`) | Quản trị viên vận hành | Đăng nhập Admin Console qua cổng `/auth/admin/login`; xem KPI analytics, quản lý người dùng, CRUD khóa học/unit/lesson/từ vựng/ngữ pháp/topic/IELTS, dùng AI Content Studio, kiểm duyệt Content Bank QA, quản lý gamification/banner, xem nhật ký và vận hành agent được phép. | `admin-service/src/pages/*`, `require_admin`, `get_current_admin` |
| A04 | Super Admin (Quản trị viên cấp cao — `super_admin`, `role_level = 2`) | Quản trị viên hệ thống | Kế thừa toàn bộ quyền của Admin (`Super Admin --|> Admin`) và nắm độc quyền quản trị danh sách Admin, phân quyền RBAC (`assign-role`), cấu hình AI Chat Proxy, giám sát tài nguyên AI Models, quản lý CSDL, chạy Seed hệ thống và Reset hạn mức API. | `/super/*` (`admin-service`), `rbac.py`, `admin_ai_proxy.py`, `admin_system.py` |
| A05 | System Scheduler (Bộ lập lịch nền Celery Beat) | Tác nhân thời gian nội bộ | Tự động kích hoạt theo lịch cron và khoảng thời gian cố định để gửi nhắc Streak, Word of the Day, thông báo chiến dịch, rút luồng Redis Stream sự kiện tương tác, tính toán xếp hạng tuần và dọn dẹp dữ liệu hết hạn. | `backend-service/app/core/celery_app.py`, `backend-service/app/tasks/*` |

## 2. Danh sách Actor hệ thống bên ngoài (External System Actors — 8 Actor)

| Mã | Tên Actor hệ thống | Mục đích tích hợp thực tế | Bằng chứng cấu hình và mã nguồn |
|---|---|---|---|
| E01 | Firebase Auth và FCM | Xác thực ID Token khi đăng nhập mạng xã hội và gửi Push Notification nhắc học hoặc chiến dịch thông báo. | `firebase_auth.py`, `dependencies.py`, `FIREBASE_PROJECT_ID`, `firebase_admin` |
| E02 | Google OAuth Identity Service | Xác thực tài khoản Google cho học viên và quản trị viên. | `GOOGLE_CLIENT_ID`, `GOOGLE_ADMIN_CLIENT_ID`, `id_token.verify_oauth2_token`, `google_sign_in` |
| E03 | Facebook OAuth Service | Hỗ trợ đăng nhập bằng tài khoản Facebook thông qua Firebase Auth (`Chưa hoàn thành` trên môi trường Web Demo). | `auth.py /facebook`, `facebook_sign_in_service.dart` |
| E04 | Cloud LLM Providers (Google Gemini, Groq, HuggingFace) | Sinh hội thoại AI Lexi, dịch ngữ cảnh, chấm điểm Writing/Speaking/IELTS, chẩn đoán lỗi, AI Content Studio và Content/Notification Agents. | `GEMINI_API_KEY`, `GROQ_API_KEY`, `HUGGINGFACE_API_KEY`, `lexi_chat.py`, `lexi_fallback.py`, `ai_content_studio.py` |
| E05 | External Content Providers | Cung cấp dữ liệu đa phương tiện và từ điển theo thời gian thực: YouTube Data và Captions API, NewsAPI/NewsData.io, PodcastIndex/RSS, Gutendex, Free Dictionary API. | `youtube.py`, `news.py`, `podcasts.py`, `books.py`, `dictionary_service.dart` |
| E06 | SMTP Email Gateway | Gửi email xác thực đăng ký, đặt lại mật khẩu và mã OTP quản trị. | `SMTP_HOST`, `email_service.py`, `reminder_service.py` |
| E07 | RevenueCat Billing Gateway | Đồng bộ trạng thái thuê bao và xác thực biên lai Premium trên Mobile (`api.revenuecat.com`). | `REVENUECAT_SECRET_API_KEY`, `revenuecat_client.py`, `purchases_service.dart` |
| E08 | Ollama Local LLM Server | Máy chủ suy luận LLM cục bộ tự host (hiện đang tắt mặc định trong cấu hình). | `ollama_router.py`, `OLLAMA_ENABLED = False`, `USE_OLLAMA = false` |

## 3. Quan hệ UML giữa các Actor và Use Case

### 3.1. Quan hệ Tổng quát hóa (Generalization)

| Actor / Use Case con | Quan hệ | Actor / Use Case cha | Ý nghĩa thực tế trong mã nguồn |
|---|---|---|---|
| Learner | `--|>` | Guest | Học viên kế thừa quyền xem khóa học công khai, đọc sách, đọc tin tức và học qua YouTube mà không mất quyền sau khi đăng nhập. |
| Super Admin | `--|>` | Admin | Hàm kiểm tra `get_current_admin` và `require_admin` kiểm tra `role_level >= 1`, cho phép `super_admin` (`role_level = 2`) thực hiện toàn bộ nghiệp vụ của `admin` cộng thêm các route `require_super_admin`. |

### 3.2. Quan hệ Bao gồm (`<<include>>`)

| Use Case nguồn | Quan hệ | Use Case được bao gồm | Giải thích luồng bắt buộc |
|---|---|---|---|
| UC03 (Đăng nhập hệ thống) | `<<include>>` | UC02 (Xác thực Email khi tài khoản mới chưa kích hoạt) | Tài khoản chưa `is_verified` bị từ chối đăng nhập và yêu cầu hoàn tất xác thực Email. |
| UC08 (Học khóa học theo Lộ trình) | `<<include>>` | UC30 (Tích lũy XP và cập nhật Streak) | Hoàn thành bài học luôn cộng XP và cập nhật chuỗi ngày học liên tiếp. |
| UC09 (Luyện tập 6 kỹ năng CEFR) | `<<include>>` | UC12 (Theo dõi hồ sơ năng lực) | Kết quả luyện 6 kỹ năng cập nhật trực tiếp điểm kỹ năng CEFR của học viên. |
| UC10 (Luyện tập thích ứng hàng ngày) | `<<include>>` | UC09 (Luyện tập 6 kỹ năng CEFR) | Phiên thích ứng điều phối trực tiếp qua `content_bank/adaptive-session` trên 6 kỹ năng. |
| UC11 (Thi thử IELTS 4 kỹ năng) | `<<include>>` | UC12 (Theo dõi hồ sơ năng lực) | Điểm thi IELTS ghi nhận vào hồ sơ đánh giá trình độ. |
| UC16 (Ôn tập FSRS) | `<<include>>` | UC15 (Quản lý bộ từ cá nhân) | Ôn tập FSRS đọc và cập nhật lịch lặp lại trên tập từ vựng cá nhân của học viên. |
| UC16 (Ôn tập FSRS) | `<<include>>` | UC30 (Tích lũy XP và Streak) | Mỗi phiên ôn tập từ vựng hoàn tất sẽ ghi nhận XP và duy trì Streak. |
| UC18 (Chơi 6 mini-game) | `<<include>>` | UC30 (Tích lũy XP và Streak) | Kết thúc phiên game ghi nhận XP và cập nhật Streak thông qua `games.py`. |
| UC20 (Chat AI Lexi Smart Auto) | `<<include>>` | UC22 (Quản lý phiên hội thoại) | Mọi lượt chat bắt buộc gắn với một phiên lưu trữ tại MongoDB hoặc fallback session. |
| UC21 (Hội thoại theo chủ đề/câu chuyện) | `<<include>>` | UC22 (Quản lý phiên hội thoại) | Khởi tạo và lưu trữ lịch sử tin nhắn phiên Topic Chat phân trang. |

### 3.3. Quan hệ Mở rộng (`<<extend>>`)

| Use Case mở rộng | Quan hệ | Use Case gốc | Điều kiện kích hoạt |
|---|---|---|---|
| UC04 (Đăng nhập Google/Facebook) | `<<extend>>` | UC03 (Đăng nhập hệ thống) | Người dùng chọn nút đăng nhập nhanh qua Google hoặc Facebook thay cho biểu mẫu Email/Mật khẩu. |
| UC06 (Đăng nhập Admin Email OTP) | `<<extend>>` | UC03 (Đăng nhập hệ thống) | Chỉ kích hoạt khi cờ Admin OTP được mở trên hệ thống (hiện đang khóa mặc định). |
| UC05 (Đổi mật khẩu) | `<<extend>>` | UC36 (Hồ sơ và Cài đặt) | Học viên mở mục đổi mật khẩu từ trang Cài đặt tài khoản. |
| UC12 (Ghi nhận Sổ lỗi sai) | `<<extend>>` | UC08, UC18, UC20 | Phát sinh khi người học trả lời sai câu hỏi bài học, mini-game hoặc có lỗi ngữ pháp trong Lexi Chat. |
| UC31 (Mở khóa Thành tựu) | `<<extend>>` | UC08, UC18 | Phát sinh sau khi hoàn thành bài học hoặc mini-game nếu đạt ngưỡng điều kiện thành tựu. |
| UC15 (Lưu nhanh từ tra cứu) | `<<extend>>` | UC14 (Tra cứu từ điển và thư viện) | Học viên bấm lưu từ mới trực tiếp từ màn hình thư viện hoặc chi tiết từ. |
| UC19 (Xem lịch sử và giải thích sâu) | `<<extend>>` | UC18 (Chơi 6 mini-game) | Học viên mở lại từ đã gặp sau lượt chơi để xem giải thích sâu tiếng Việt. |
| UC15 (Thêm từ vào SRS) | `<<extend>>` | UC19 (Lịch sử từ đã chơi) | Học viên bấm thêm từ từng làm sai trong game vào hàng đợi ôn tập FSRS. |
| UC23 (Nhập liệu giọng nói) | `<<extend>>` | UC20 (Chat AI Lexi) | Học viên bật micro để nói thay cho nhập văn bản trong khung chat. |
| UC24 (Đàm thoại song công) | `<<extend>>` | UC23 (Luyện nói một chiều) | Chỉ kích hoạt khi cờ `VOICE_DUPLEX_ENABLED = True` (hiện đang khóa). |
| UC32 (Sử dụng Streak Freeze / XP Boost) | `<<extend>>` | UC30 (XP và Streak) | Học viên sử dụng vật phẩm đã mua trong túi đồ để bảo vệ chuỗi ngày học hoặc nhân đôi XP. |
| UC34 (Tìm bạn lân cận) | `<<extend>>` | UC33 (Mạng xã hội) | Học viên bật tùy chọn chia sẻ vị trí thô tạm thời trong màn hình Cộng đồng. |
| UC42 (Xuất bản học liệu mới) | `<<extend>>` | UC41 (Quản lý khóa học và học liệu) | Admin sinh bài học từ AI Studio hoặc duyệt bản ghi Content Bank để đẩy sang danh mục xuất bản chính thức. |

### 3.4. Quan hệ Liên kết (Association)

Tóm tắt liên kết trực tiếp giữa Actor và Use Case:
- **Guest**: `UC01`, `UC02`, `UC03`, `UC05`, `UC26`, `UC27`, `UC29`.
- **Learner**: Toàn bộ Use Case của `Guest` (qua kế thừa), cộng thêm `UC07`–`UC25`, `UC28`, `UC30`–`UC38`.
- **Admin**: `UC03`, `UC06`, `UC39`–`UC45`.
- **Super Admin**: Toàn bộ Use Case của `Admin` (qua kế thừa), cộng thêm `UC46`–`UC48`.
- **System Scheduler**: `UC49`–`UC51`.
- **External Actors**: Liên kết tới các Use Case cần dịch vụ ngoài như thể hiện trong sơ đồ `00-overall-use-case.puml` và bảng đặc tả tại `use-case-catalog-and-specs.md`.
