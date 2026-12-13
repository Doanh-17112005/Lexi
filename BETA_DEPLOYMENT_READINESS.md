# LEXILINGO — BETA DEPLOYMENT READINESS

**Date:** 2026-11-26  
**Repository:** `D:\LexiLingo\LexiLingo`  
**Firebase Project:** `lexilingo-6ede8`  
**Scope:** Architecture, runtime, security, operations, and launch checklist for Private Beta (planning only — not yet deployed).

---

## 1. Current Architecture

- **Learner Web Client (`flutter-app`, port `5174` local):** Flutter Web release bundle communicating with Backend (`8000`) and AI Service (`8001`), using Firebase Auth (`lexilingo-6ede8`) for Google Sign-In and `SharedPreferences` / local cache for offline book reading.
- **Admin Web Console (`admin-service`, port `5173` local):** React 19 + TypeScript + Vite + Ant Design / Tailwind CSS. Authenticates admins via Backend JWT and consumes AI telemetry/config through Backend's `/api/v1/admin/ai-proxy/*` (never holding `X-Admin-Key` in browser code).
- **Backend API (`backend-service`, port `8000`):** FastAPI + SQLAlchemy Async (`asyncpg`) + PostgreSQL (`5432`) + Redis (`6379`). Owns auth/JWT, courses, vocabulary, SM-2 SRS, gamification/shop/wallet, books proxy (SSRF-protected), entitlements, admin RBAC, and Lexi Gemini fallback (`/api/v1/lexi-fallback/chat`).
- **AI Service (`ai-service`, port `8001`):** FastAPI + TraceCAG (LangGraph) + Kuzu Knowledge Graph (15,129 concepts) + MongoDB (`27017`) + Redis (`6379`) + `faster-whisper` STT + TTS (`gTTS` / `edge` / `piper` fallback) + Gemini (`gemini-flash-lite-latest`).

---

## 2. Runtime Dependencies

- **System / Data Stores:** PostgreSQL 15+, Redis 7+, MongoDB 7+ (Docker volumes preserved).
- **Backend (`backend-service`):** Python 3.12, `fastapi`, `uvicorn`, `sqlalchemy`, `asyncpg`, `httpx`, `firebase-admin`, `redis`, `alembic`, `pytest`, `ruff`.
- **AI Service (`ai-service`):** Python 3.12, `fastapi`, `uvicorn`, `faster-whisper>=1.2.1`, `av>=11,<17` (required for `faster-whisper` `av.open(..., metadata_errors=...)` compatibility), `ctranslate2`, `gTTS`, `httpx`, `motor`, `kuzu`.
- **Frontend / Tooling:** Flutter SDK (Web release build), Node.js 20+, `pnpm` / `npm`, Vite 8.

---

## 3. Production Environment Variable Names (No Secret Values)

### Backend (`backend-service/.env`)
- `APP_ENV`, `DEBUG`, `SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`
- `DATABASE_URL`, `REDIS_URL`
- `ALLOWED_ORIGINS`
- `FIREBASE_CREDENTIALS_PATH` (or service account JSON env)
- `AI_SERVICE_URL`, `AI_ADMIN_API_KEY`
- `GEMINI_API_KEY`, `GEMINI_MODEL`

### AI Service (`ai-service/.env`)
- `MONGODB_URI`, `MONGODB_DB`
- `REDIS_URL`
- `AI_ADMIN_API_KEY` (must match `backend-service`)
- `GEMINI_API_KEY`, `GEMINI_MODEL` (`gemini-flash-lite-latest`)
- `GROQ_API_KEY` (optional)
- `OLLAMA_ENABLED` (`false` in lightweight/cloud mode)

### Admin & Flutter Web Build-Time
- `VITE_API_URL`, `VITE_AI_URL` (`admin-service`)
- Backend/AI base URLs & Firebase `lexilingo-6ede8` public web config (`flutter-app`)

---

## 4. HTTPS, CORS & Firebase Authorized Domains

- **HTTPS Mandatory:** Both Web microphone capture (`navigator.mediaDevices.getUserMedia` / Web Speech API) and Firebase Google OAuth redirects require HTTPS in non-localhost environments. Terminate TLS at reverse proxy (Nginx / Caddy / Cloudflare / Managed Load Balancer).
- **CORS (`ALLOWED_ORIGINS`):** Restrict explicitly to production Learner Web origin, Admin Web origin, and verified preview domains (no wildcard `*` with credentials).
- **Firebase Console (`lexilingo-6ede8`):** Add production Learner Web domain(s) to **Authentication -> Settings -> Authorized domains**, and verify OAuth redirect URIs in Google Cloud Console before enabling public login.

---

## 5. Database Backup & Restore

- **PostgreSQL (`lexilingo`):**
  - Backup: `pg_dump -Fc -U <user> -h <host> <db> > lexilingo_$(date +%F).dump`
  - Restore (to staging/new target first): `pg_restore --clean --if-exists -U <user> -h <host> -d <db> lexilingo_YYYY-MM-DD.dump`
- **MongoDB (`lexilingo`):**
  - Backup: `mongodump --uri="<MONGODB_URI>" --out=/backups/mongo_$(date +%F)`
  - Restore: `mongorestore --uri="<MONGODB_URI>" /backups/mongo_YYYY-MM-DD`
- **Redis:** Enable AOF (`appendonly yes`) + periodic RDB snapshots; treat cache keys as ephemeral and rate-limit/session keys as recoverable.
- **Policy:** Take verified daily automated backups before every release migration; never run `DROP`/`TRUNCATE` or remove Docker data volumes.

---

## 6. Production Security Configuration

- Set `APP_ENV=production` and `DEBUG=False` in `backend-service`.
- Keep `POST /api/v1/entitlements/activate` blocked (`403`) for ordinary users without verified server-side payment authorization, and keep Flutter Web `PaywallScreen` Beta mode active (`"Thanh toán Web chưa mở (Beta)"`).
- Keep `AI_ADMIN_API_KEY` strictly server-side: browser Admin UI calls Backend `/api/v1/admin/ai-proxy/*` (`get_current_super_admin` JWT + RBAC for `/config` and `/monitoring/dashboard`), never `:8001` directly with `X-Admin-Key`.
- Enforce strict OAuth identity binding via `user_identities` (`(provider, provider_uid)` unique constraints) — never auto-merge external OAuth tokens with `local` password accounts purely by email (`409 Conflict`, explicit `POST /api/v1/auth/link-google` required).
- Keep SSRF `safe_get` domain allowlist (`ALLOWED_PROXY_DOMAINS`) active on book/image/text proxy endpoints, CSRF-safe Bearer token auth (no credentialed wildcard CORS), and `RedactSecretsLogFilter` active on logs.
- Keep `content_publication_policy` active so `DRAFT` / `QUARANTINED` items (e.g., `ephemeralcefe`) never appear in learner APIs or generate XP/progress.

---

## 7. Resource Requirements (Backend & `faster-whisper`)

- **Backend (`:8000`):** 1–2 vCPU, 1–2 GB RAM (2–4 Uvicorn workers behind reverse proxy).
- **AI Service (`:8001`) with `faster-whisper-base.en` (CPU `int8`) + Kuzu KG:** Minimum **2–4 vCPU, 4–6 GB RAM** (4 GB minimum recommended for concurrent STT + KG + TraceCAG without OOM).
- **Data Stores (PostgreSQL + Redis + MongoDB):** 2 vCPU, 2–4 GB RAM, 20+ GB SSD with automated backups.
- **Combined Single-Node Beta VM Baseline:** **4 vCPU / 8 GB RAM / 40 GB SSD**.

---

## 8. AI API Cost & Rate-Limit Controls

- **Model Choice:** `gemini-flash-lite-latest` configured in both `ai-service` and `backend-service` fallback to minimize latency and per-token cost.
- **Rate Limits:**
  - `/api/v1/lexi-fallback/chat`: enforced at `20 req/min/user`.
  - AI Service Redis rate limiter active on chat/STT/TTS routes.
- **Budget Guardrails:** Set daily/monthly Gemini API quota caps and billing alerts in Google AI Studio / GCP Console; keep `safe_tutor_fallback` enabled so quota exhaustion degrades gracefully instead of crashing.

---

## 9. Hosting Options & Estimated Recurring Costs

1. **Option A — Single-Region VPS / Cloud VM (Recommended for Private Beta):**
   - 1× 4 vCPU / 8 GB RAM VM (Hetzner / DigitalOcean / Linode / Vultr) running Docker Compose + Caddy/Nginx TLS + Cloudflare DNS/CDN for static Flutter/React builds: **~\$25–\$50 / month** (~625,000–1,250,000 VNĐ/month) + variable Gemini API usage.
2. **Option B — Managed PaaS + Managed DBs (AWS/GCP/Render/Railway):**
   - Separate Web Services (Backend + AI Service 4–8 GB RAM) + Managed Postgres/Redis/Mongo + Static Hosting: **~\$80–\$180 / month** (~2,000,000–4,500,000 VNĐ/month) + variable Gemini API usage.

### Free-Tier Hosting Limitations (Critical for `faster-whisper` & AI Service)
- **RAM / OOM Limits:** Free tiers (Render Free `512 MB` RAM, Railway Trial `512 MB–1 GB`, Fly.io Free `256 MB–512 MB`) **cannot run** `ai-service` (`680 MB` private memory observed locally for Kuzu KG + FastAPI BEFORE loading `faster-whisper` CTranslate2 weights). Loading `faster-whisper-base.en` pushes memory beyond `1.2–1.8 GB` and triggers instant OOM kills.
- **Cold-Start Spin-Down & Timeouts:** Free PaaS dynos sleep after 15 minutes idle and take 30–90s to reload Kuzu + Whisper, exceeding default 30s HTTP/WebSocket timeouts for STT/Chat.
- **Ephemeral Filesystem:** Free containers wipe `/tmp`, Kuzu mastery writes, and downloaded HuggingFace model caches (`faster-whisper`) on every restart unless mounted to persistent volume storage.
- **Recommendation:** Host static frontends (`flutter-app` + `admin-service`) on Cloudflare Pages / Vercel Free, and run `backend-service` + `ai-service` + data stores on at least a **4 vCPU / 8 GB RAM** persistent VM with SSD volumes.

### Measured Frontend Bundle Baseline & Applied Asset Optimization
- **Admin Web (`admin-service/dist`):** Built in `2.40s` (`pnpm run build:check`); `13` test files / `68` tests passed; `pnpm audit --prod` returned `0` vulnerabilities across `150` prod deps; largest chunks `GlobeBackground` (`613.42 kB`, `163.64 kB` gzip) + `PolarChart` (`381.27 kB`, `108.63 kB` gzip), `index` (`351.32 kB`, `110.72 kB` gzip).
- **Flutter Web (`flutter-app/build/web`):** Compressed `62` raster PNG assets (`94.84 MB -> 9.23 MB`), added `#lexi-boot-splash` (`web/index.html`), added [lexilingo.web.conf](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/nginx/conf.d/lexilingo.web.conf), added `favicon.ico` & missing `animation/{PulseLoader,HeartBeat,Live Love Learn}.json`, and built with `--no-source-maps` (`0` `.map` files): final release build (`2026-11-26`, `80.4s`) outputs **`69.49 MB` (`72,867,791` bytes, `146` files)** (`flutter analyze --no-pub lib` `0` issues, `1055/1055` Flutter tests passing). Largest remaining files are `NotoSansKR-VariableFont_wght.ttf` (`9.93 MB`), `main.dart.js` (`8.38 MB`), and CanvasKit WASM runtimes.
- **CDN Caching / Compression:** Use [lexilingo.web.conf](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/nginx/conf.d/lexilingo.web.conf) for Gzip/Brotli + `Cache-Control: public, max-age=31536000, immutable` on hashed/versioned assets (`no-cache` on `index.html`, `flutter_bootstrap.js`, `version.json`, `manifest.json`, `favicon.png`).

---

## 10. Verified Full Suite, Security & Runbook Status (2026-11-26)

1. **Automated Test Suites & Builds (`4,060` passed, `0` failed, `2` Windows-skipped POSIX verified in Linux container):**
   - `backend-service`: **`1926 passed, 2 skipped in 244.41s`** (includes `test_content_factory_pipeline.py`, `test_six_skill_learning_system.py`, `test_gameplay_quality_audit.py`, `test_lexi_fallback_reliability.py`, `test_config_security.py` `11 passed`; the `2` Windows-skipped POSIX tests in `tests/test_entrypoint_bootstrap.py` were additionally executed inside Docker `mongo:7.0` using bash shims and passed both `fresh` and `unreachable` scenarios at exit `0`).
   - `ai-service`: **`1011 passed in 72.78s`** (`0` failed, `0` skipped, isolated `KUZU_DB_PATH`).
   - `admin-service`: **`13 files / 68 passed`** (`1.93s`) + `pnpm run build:check` exit `0` (`2.40s`) + `pnpm audit --prod` (`0` vulnerabilities across `150` prod deps).
   - `flutter-app`: `flutter analyze --no-pub lib` (`0` issues in `127.7s`), **`1055 passed`** (`0` failed in `02:09`), `flutter build web --no-pub --release --no-source-maps` (`69.49 MB`, `146` files, `0` `.map` files, `80.4s`, exit `0`).
2. **Security, AI Reliability & Operations Documentation:**
   - Added [SECURITY_PRODUCTION_AUDIT.md](file:///D:/LexiLingo/LexiLingo/docs/SECURITY_PRODUCTION_AUDIT.md) and [PRODUCTION_DEPLOYMENT_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/PRODUCTION_DEPLOYMENT_RUNBOOK.md); hardened `backend-service/app/routes/lexi_fallback.py` (`x-goog-api-key` header, `_CircuitBreaker`, bounded retry, optional Groq fallback, secret scrubbing, stateless-only cache) and tightened CORS in `gateway/nginx/templates/default.conf.template`.
3. **Database Migration Runbook & Rehearsal:**
   - Documented and rehearsed end-to-end on isolated `lexilingo_rehearsal_test` (`e9f1c3a7b204 -> f1a2b3c4d5e6` -> staging x2 -> `downgrade e9f1c3a7b204` -> clean re-upgrade) in [LIVE_DB_MIGRATION_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/LIVE_DB_MIGRATION_RUNBOOK.md); live `lexilingo` schema untouched (`e9f1c3a7b204|6|6|34|15|44`; external browser activity observed adding `user_vocabulary=7->8`, `game_sessions=67->71` with zero agent mutations).

---

## 11. Proposed CI/CD Pipeline (GitHub Actions — Proposal Only)

1. **PR Quality Gate (Automated):**
   - `backend-service`: `ruff check --select F,E9` + `pytest` against ephemeral PostgreSQL + Redis service containers.
   - `ai-service`: `ruff` + `pytest` (`KUZU_DB_PATH` isolated).
   - `admin-service`: `pnpm install --frozen-lockfile`, `pnpm test -- --run`, `pnpm run build:check`, `pnpm audit --prod`.
   - `flutter-app`: `flutter analyze` + `flutter test` + `flutter build web --release --no-source-maps`.
2. **Staging / Beta Release Workflow (Manual Tag / Dispatch):**
   - Pre-deploy PostgreSQL `pg_dump` + MongoDB `mongodump` artifact snapshot.
   - Run `alembic upgrade head` (forward-only verified migrations), deploy container images/bundles, verify `/health`, `/api/v1/admin/ai-proxy/monitoring/dashboard` RBAC, and synthetic smoke checks before switching reverse proxy upstream.

---

## 12. Deployment Sequence

1. Take full PostgreSQL + MongoDB backups and verify restore integrity.
2. Provision production `.env` secrets (`APP_ENV=production`, `DEBUG=False`, matching `AI_ADMIN_API_KEY`, `GEMINI_API_KEY`, `ALLOWED_ORIGINS`).
3. Deploy PostgreSQL, Redis, MongoDB; run non-destructive Alembic migrations (`alembic upgrade head`).
4. Start `ai-service` (`:8001`), verify `/health` (`gemini_configured: true`) and warm `faster-whisper-base.en` cache.
5. Start `backend-service` (`:8000`), verify `/health` and `/api/v1/admin/ai-proxy/monitoring/dashboard` RBAC (`403` for learner, `200` for admin).
6. Build & deploy `admin-service` (`npm run build:check`) and `flutter-app` (`flutter build web --release`) behind HTTPS reverse proxy; register domains in Firebase `lexilingo-6ede8`.
7. Run post-deploy smoke checks (login, courses, vocabulary, shop, Lexi chat, TTS/STT, admin dashboard).

---

## 13. Rollback Plan

- **Application Rollback:** Re-point reverse proxy / redeploy previous container tag or `build/web` / `dist` artifact; restart `backend-service` and `ai-service`.
- **Database Rollback:** Only run `alembic downgrade -1` if schema migration is backward-compatible; otherwise restore pre-deploy `pg_dump` snapshot into a fresh recovery DB and switch `DATABASE_URL` after verifying zero data loss.

---

## 14. Remaining Blockers Before Public Production

- **P0 (Google OAuth E2E):** Complete interactive Google Sign-In + reload persistence + logout verification on normal Chrome (`lexilingo-6ede8`).
- **P1 (Web Payments):** Integrate real payment provider checkout + server-side webhook verification before enabling Web Premium purchases (currently disabled in Beta UI and `403`-gated on backend).
- **P1 (Live Browser Mic):** Verify interactive microphone permission grant/deny and recording flow in normal Chrome over HTTPS/localhost.
- **P2 (Content Depth):** Expand course curriculum beyond 1 unit / 1 lesson per CEFR level and add dedicated listening/speaking/reading/writing lesson exercises.
