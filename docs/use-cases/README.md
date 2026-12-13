# Báo cáo Kiểm toán Use Case Hệ thống LexiLingo

Ngày kiểm toán: 28/11/2026  
Phạm vi kiểm toán: Toàn bộ mã nguồn triển khai thực tế tại `backend-service/`, `ai-service/`, `flutter-app/` và `admin-service/`.

## 1. Nguyên tắc kiểm toán

- Chỉ thống kê các chức năng thực sự có đường dẫn API, màn hình giao diện, dịch vụ xử lý hoặc tác vụ nền hoạt động trong mã nguồn hiện tại.
- Không tính các tính năng chỉ nằm trong tài liệu kế hoạch, đặc tả cũ hoặc phần cấu hình chưa có mã gọi (ví dụ: không tồn tại mã gọi DeepSeek hoặc Cloudflare R2 nên không đưa vào danh sách Actor).
- Gom nhóm theo mục tiêu nghiệp vụ hoàn chỉnh của người dùng hoặc tác vụ nền, không đếm từng endpoint REST hay từng nút bấm thành Use Case riêng.
- Phân tách rõ ba trạng thái triển khai thực tế từ mã nguồn và cấu hình:
  - **Hoàn thành**: Có đầy đủ luồng UI/API/xử lý nghiệp vụ hoạt động.
  - **Chưa hoàn thành**: Đã có một phần mã nguồn nhưng chưa hoàn thiện đầy đủ hoặc bị giới hạn theo nền tảng (Web so với Mobile).
  - **Đang bị khóa**: Mã nguồn tồn tại nhưng bị vô hiệu hóa mặc định qua cờ cấu hình (`config.py`, `main.dart`) hoặc khóa UI giao dịch trên bản Web.

## 2. Tổng hợp số lượng Actor

Hệ thống gồm tổng cộng **13 Actor**, chia làm **5 Actor chính** và **8 Actor hệ thống bên ngoài**.

| Nhóm Actor | Số lượng | Danh sách Actor |
|---|---:|---|
| Actor chính (Primary Actors) | 5 | Guest, Learner, Admin, Super Admin, System Scheduler |
| Actor hệ thống bên ngoài (External System Actors) | 8 | Firebase Auth và FCM, Google OAuth, Facebook OAuth, Cloud LLM Providers, External Content Providers, SMTP Email Gateway, RevenueCat Billing Gateway, Ollama Local LLM Server |
| Tổng cộng | 13 | |

Ghi chú phân loại hạ tầng nội bộ: PostgreSQL, Redis, MongoDB, KuzuDB, Piper TTS cục bộ và Faster-Whisper STT là thành phần lõi nằm bên trong ranh giới hệ thống LexiLingo, không tính là Actor hệ thống bên ngoài.

## 3. Tổng hợp số lượng Use Case theo nhóm chức năng

Hệ thống có tổng cộng **51 Use Case** (`UC01` đến `UC51`) phân bổ trên **10 nhóm chức năng**.

| STT | Nhóm chức năng | Mã UC | Tổng số UC | Hoàn thành | Chưa hoàn thành | Đang bị khóa |
|---:|---|---|---:|---:|---:|---:|
| 1 | Khám phá công khai và Xác thực | UC01–UC06 | 6 | 4 | 1 | 1 |
| 2 | Học tập cốt lõi và Đánh giá trình độ | UC07–UC13 | 7 | 6 | 1 | 0 |
| 3 | Từ vựng SRS và Trò chơi học tập | UC14–UC19 | 6 | 6 | 0 | 0 |
| 4 | Trợ lý AI Lexi và Luyện nói | UC20–UC25 | 6 | 4 | 0 | 2 |
| 5 | Tài nguyên đa phương tiện | UC26–UC29 | 4 | 4 | 0 | 0 |
| 6 | Gamification, Cộng đồng và Premium | UC30–UC35 | 6 | 4 | 1 | 1 |
| 7 | Hồ sơ cá nhân, Thông báo và Cài đặt | UC36–UC38 | 3 | 2 | 0 | 1 |
| 8 | Quản trị vận hành và Học liệu (Admin) | UC39–UC45 | 7 | 6 | 1 | 0 |
| 9 | Quản trị hệ thống cấp cao (Super Admin) | UC46–UC48 | 3 | 3 | 0 | 0 |
| 10 | Tác vụ hệ thống tự động (System Scheduler) | UC49–UC51 | 3 | 2 | 0 | 1 |
| **Tổng cộng** | **10 nhóm** | **UC01–UC51** | **51** | **41** | **4** | **6** |

## 4. Điểm nhấn các hạng mục chưa hoàn thành hoặc đang bị khóa

### 4.1. Danh sách 4 Use Case chưa hoàn thành

- **UC04 (Đăng nhập mạng xã hội Google và Facebook)**: Luồng Google OAuth hoàn chỉnh qua `GOOGLE_CLIENT_ID` và `google_sign_in`, trong khi Facebook OAuth mới dừng ở route `/auth/facebook` và service phía Flutter, chưa cấu hình hoàn chỉnh ứng dụng/redirect cho môi trường Web Demo.
- **UC13 (Đồng bộ học tập ngoại tuyến và quản lý bộ nhớ đệm)**: Hoạt động qua SQLite cục bộ và `BackgroundSyncQueueService` trên thiết bị di động, nhưng bị tắt trên Web (`skipDatabase: kIsWeb` tại `flutter-app/lib/main.dart`) và hiển thị trạng thái chưa hỗ trợ hàng đợi đồng bộ trên trình duyệt.
- **UC34 (Chia sẻ vị trí và tìm người học lân cận)**: Backend đã triển khai endpoint `/users/location` và `/users/nearby` dùng Redis coarse coordinates, nhưng UI Web chưa hoàn thiện luồng xin quyền GPS tương tác.
- **UC45 (Vận hành các AI Agent tự động)**: Ranking Agent (`RANKING_AGENT_ENABLED=True`) và Notification Campaign Agent (`NOTIFICATION_CAMPAIGN_ENABLED=True`) đã mở, riêng **Content Agent ETL** đang bị khóa (`CONTENT_AGENT_ENABLED=False`, `CONTENT_ETL_ENABLED=False`, trả HTTP 503).

### 4.2. Danh sách 6 Use Case đang bị khóa

- **UC06 (Đăng nhập Admin bằng Email OTP)**: Tồn tại endpoint `/auth/admin/request-otp` và `/auth/admin/verify-otp` nhưng bị khóa mặc định khi ưu tiên đăng nhập mật khẩu `/auth/admin/login` (dùng store bộ nhớ cục bộ trong dev).
- **UC24 (Đàm thoại giọng nói song công thời gian thực)**: Bị khóa tại `ai-service/api/core/config.py` (`VOICE_DUPLEX_ENABLED = False`), endpoint `/api/v1/voice/ticket` trả HTTP 404.
- **UC25 (Suy luận Ollama cục bộ và TRACE-CAG đồ thị ngoài)**: Mặc định `OLLAMA_ENABLED = False`, `USE_OLLAMA = false` và `TRACE_CAG_EXTERNAL_ENABLED = False`.
- **UC35 (Gói Premium và thanh toán nâng cấp)**: Trên Flutter Web nút thanh toán bị vô hiệu hóa với nhãn `"Thanh toán Web chưa mở (Beta)"`; giao dịch IAP chỉ mở trên Mobile RevenueCat hoặc admin grant/sandbox backend.
- **UC38 (Thiết lập lịch nhắc nhở ôn tập FSRS tự động)**: Route `/users/me/reminder-preferences` tồn tại nhưng bộ lập lịch bị tắt bởi `REMINDERS_ENABLED = False` tại `backend-service/app/core/config.py`.
- **UC51 (Quét tự động nhắc ôn tập FSRS định kỳ)**: Tác vụ Celery `scan-fsrs-reminders` bị vô hiệu hóa tương ứng với cờ `REMINDERS_ENABLED = False`.

### 4.3. Ghi nhận thành phần kế thừa cũ không còn kích hoạt

- Module `flutter-app/lib/features/admin/` vẫn tồn tại trong cây thư mục Flutter nhưng không còn được gắn vào luồng khởi chạy chính tại `flutter-app/lib/main.dart`, đã được thay thế hoàn toàn bằng ứng dụng web quản trị độc lập `admin-service/` (React + Vite).

## 5. Cấu trúc tài liệu trong `docs/use-cases/`

- [README.md](./README.md): Tổng quan phương pháp kiểm toán, bảng thống kê Actor và bảng thống kê Use Case theo nhóm.
- [actors-and-relationships.md](./actors-and-relationships.md): Mô tả chi tiết 13 Actor, ma trận quyền hạn và toàn bộ quan hệ Association, Include, Extend, Generalization.
- [use-case-catalog-and-specs.md](./use-case-catalog-and-specs.md): Danh mục đối chiếu mã nguồn và bảng đặc tả đầy đủ 51 Use Case (UC01–UC51).
- `diagrams/00-overall-use-case.puml`: Sơ đồ Use Case tổng quát toàn hệ thống bằng PlantUML.
- `diagrams/01-guest-auth.puml`: Sơ đồ phân rã Nhóm 1 (Công khai, Xác thực và Hồ sơ).
- `diagrams/02-learning-assessment.puml`: Sơ đồ phân rã Nhóm 2 (Học tập cốt lõi và Đánh giá trình độ).
- `diagrams/03-vocab-games.puml`: Sơ đồ phân rã Nhóm 3 (Từ vựng SRS và Mini-games).
- `diagrams/04-ai-speech.puml`: Sơ đồ phân rã Nhóm 4 (Trợ lý AI Lexi và Luyện nói).
- `diagrams/05-media-gamification-account.puml`: Sơ đồ phân rã Nhóm 5, 6, 7 (Đa phương tiện, Gamification, Cộng đồng và Hồ sơ).
- `diagrams/06-admin-superadmin-scheduler.puml`: Sơ đồ phân rã Nhóm 8, 9, 10 (Admin, Super Admin và System Scheduler).
