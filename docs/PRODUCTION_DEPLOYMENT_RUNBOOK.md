# LEXILINGO — PRODUCTION DEPLOYMENT & OPERATIONS RUNBOOK

**Updated:** 2026-11-26  
**Scope:** Full production/beta deployment blueprint across all 7 LexiLingo runtime components (**reference blueprint only — do NOT run public deploy or provision billed cloud infrastructure without explicit project owner approval**).

---

## 1. Seven-Component Production Topology & Docker Layout

| Service | Runtime / Artifact | Port | Compose / Template Reference | Minimum RAM / Sizing |
|---|---|---|---|---|
| **1. Flutter Learner Web** | Static bundle (`flutter build web --release --no-source-maps`) | `443` HTTPS | [lexilingo.web.conf](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/nginx/conf.d/lexilingo.web.conf) | CDN / Nginx static (`69.49 MB` disk) |
| **2. React Admin Console** | Static Vite bundle (`pnpm run build:check`) | `443` HTTPS | [lexilingo.web.conf](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/nginx/conf.d/lexilingo.web.conf) | CDN / Nginx static (`~1.5 MB` disk) |
| **3. FastAPI Backend (`api`)** | Python 3.12 + Uvicorn (`Dockerfile.prod` + `entrypoint.sh`) | `8000` (proxied) | [docker-compose.backend.yml](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/docker-compose.backend.yml) | `1–2 vCPU`, `1–2 GB RAM` |
| **4. AI Service (`ai`)** | Python 3.12 + TraceCAG + Kuzu KG + `faster-whisper-base.en` | `8001` (proxied) | [docker-compose.ai.yml](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/docker-compose.ai.yml) | **`2–4 vCPU`, `4–6 GB RAM`** (`680 MB` base + Whisper weights) |
| **5. PostgreSQL 16** | `postgres:16-alpine` (source of truth: users, courses, vocab, XP/wallet, FSRS) | `127.0.0.1:5432` | [docker-compose.yml](file:///D:/LexiLingo/LexiLingo/docker-compose.yml) | `512 MB–2 GB` + SSD volume + WAL backup |
| **6. MongoDB 7.0** | `mongo:7.0` (`--wiredTigerCacheSizeGB 0.25`; chat history & AI logs) | `27017` internal | [docker-compose.yml](file:///D:/LexiLingo/LexiLingo/docker-compose.yml) | `512 MB–1 GB` + SSD volume |
| **7. Redis 7 Alpine** | `redis:7-alpine` (`--appendonly yes`, rate-limit & JWT blacklist) | `6379` internal | [docker-compose.yml](file:///D:/LexiLingo/LexiLingo/docker-compose.yml) | `512 MB` (`allkeys-lru` + password required) |

Reverse proxy gateway templates: [docker-compose.gateway.yml](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/docker-compose.gateway.yml), [default.conf.template](file:///D:/LexiLingo/LexiLingo/gateway/nginx/templates/default.conf.template), [lexilingo.https.conf](file:///D:/LexiLingo/LexiLingo/deploy/docker-templates/nginx/conf.d/lexilingo.https.conf), and fail2ban jails under `deploy/fail2ban/`.

---

## 2. Subdomains, HTTPS TLS & OAuth Redirect URLs

| Hostname | Role | Notes |
|---|---|---|
| `https://lexilingo.me`, `https://www.lexilingo.me`, `https://app.lexilingo.me` | Flutter Learner Web | HTTPS required for microphone access (`getUserMedia`) & Google OAuth redirects; Let's Encrypt certbot or Cloudflare Origin TLS. |
| `https://admin.lexilingo.me` | React Admin Console | Protected by Backend JWT + RBAC (`admin` / `super_admin`); calls `/api/v1/admin/ai-proxy/*`, never direct `:8001`. |
| `https://api.lexilingo.me` | FastAPI Backend (`:8000`) | Nginx terminates TLS; set `GATEWAY_HANDLES_CORS=true` when Nginx injects CORS headers. |
| `https://ai.lexilingo.me` | AI Service (`:8001`) | Internal/gateway proxied (`180s` read timeout for STT/TraceCAG). |

### Firebase (`lexilingo-6ede8`) & Google Cloud OAuth Checklist
1. Add `lexilingo.me`, `www.lexilingo.me`, `app.lexilingo.me`, and `admin.lexilingo.me` in **Firebase Console -> Authentication -> Settings -> Authorized domains**.
2. Add exact OAuth 2.0 JavaScript origins & authorized redirect URIs (`https://app.lexilingo.me/__/auth/handler`, `https://lexilingo.me/__/auth/handler`, `https://admin.lexilingo.me`) in **Google Cloud Console -> APIs & Services -> Credentials**.
3. Keep CORS strictly restricted (`default.conf.template` already excludes third-party `devtunnels.ms`, `netlify.app`, and generic `*.vercel.app` wildcards).

---

## 3. Environment Variable Matrix (Variable Names Only — Zero Secrets)

### Backend (`backend-service/.env.production`)
- **Runtime:** `APP_ENV=production`, `DEBUG=False`, `DEV_AUTO_VERIFY_EMAIL=False`, `UVICORN_WORKERS`
- **Auth & Security:** `SECRET_KEY` (>=32 random bytes), `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`, `ALLOWED_ORIGINS`, `ALLOWED_HOSTS`, `CORS_ALLOW_ORIGIN_REGEX`, `GATEWAY_HANDLES_CORS`
- **Data Stores:** `DATABASE_URL`, `REDIS_URL`, `MONGODB_URI`
- **Firebase & Email:** `FIREBASE_CREDENTIALS_FILE` or `FIREBASE_CREDENTIALS_PATH` (strictly outside repository directory), `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`
- **AI & Observability:** `AI_SERVICE_URL`, `AI_ADMIN_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY` (optional fallback), `SENTRY_DSN`

### AI Service (`ai-service/.env`)
- **Data & Auth:** `MONGODB_URI`, `MONGODB_DB`, `REDIS_URL`, `AI_ADMIN_API_KEY` (must match Backend), `KUZU_DB_PATH` (persistent volume path)
- **LLM & Voice Quota:** `GEMINI_API_KEY`, `GEMINI_MODEL`, `GROQ_API_KEY` / `GROQ_API_KEYS`, `GROQ_MODEL`, `OLLAMA_ENABLED`, `AI_USER_RPM_LIMIT`, `AI_USER_RPD_LIMIT`, `AI_USER_TPM_LIMIT`, `AI_USER_TPD_LIMIT`

### Frontend Build-Time (`admin-service` & `flutter-app`)
- **React Admin:** `VITE_API_URL=https://api.lexilingo.me/api/v1`, `VITE_AI_URL=https://ai.lexilingo.me`, `VITE_GOOGLE_CLIENT_ID`
- **Flutter Web (`--dart-define`):** `API_BASE_URL=https://api.lexilingo.me/api/v1`, `AI_SERVICE_URL=https://ai.lexilingo.me/api/v1`

---

## 4. Database Migration, Backup, Restore & Rollback Sequence

**NEVER run migrations or content seeds directly against live `lexilingo` without maintenance-window approval.**

Follow the rehearsed checklist in [LIVE_DB_MIGRATION_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/LIVE_DB_MIGRATION_RUNBOOK.md):
1. Verify preflight container health (`lexilingo-postgres`, `lexilingo-redis`, `lexilingo-mongodb`) and snapshot row counts.
2. Create custom-format `pg_dump -Fc` backup + `mongodump` archive.
3. Verify backup integrity via clean restore onto an isolated scratch database.
4. Apply schema-guarded Alembic migration (`alembic upgrade head` -> `f1a2b3c4d5e6`).
5. Import approved `--only-confirmed-source` vocabulary batches cleanly (defaulting to `NEEDS_REVIEW` + `DRAFT`; zero auto-publish), then complete human editorial `VERIFIED` QA approval in Admin (`:5173`).
6. Flush public course/vocab Redis keys and run post-migration read/health verification (`/health/ready` == `200`).
7. **Rollback:** Prefer forward fix; if schema rollback is required cleanly before traffic hits, run `alembic downgrade e9f1c3a7b204` or restore pre-deploy `pg_dump` dump into a fresh database.

---

## 5. Monitoring, Health Probes & Alerting

- **Liveness / Readiness:** `:8000/health`, `:8000/health/ready` (verifies Postgres + Redis -> `200 ready` / `503 degraded`), `:8001/health` (reports `gemini_configured`, `groq_configured`, `ollama_enabled`).
- **Metrics & Error Tracking:** Prometheus endpoint `:8000/metrics`, optional `SENTRY_DSN` (`send_default_pii=False`), Admin Super Monitoring (`/super/monitoring` -> `/api/v1/admin/ai-proxy/monitoring/dashboard`), fail2ban logs (`deploy/fail2ban/jail.d/lexilingo-nginx.local`).
- **Recommended Alerts:** 5xx rate > 1% for 5 min, `/health/ready != 200`, PostgreSQL disk > 80%, Gemini 429 spike / fallback circuit breaker open, Google AI Studio daily spend budget threshold.

---

## 6. Cost-Effective Hosting Options: Free Tier vs. Paid Tier (VNĐ)

| Tier / Topology | Monthly Estimate (VNĐ) | Suitable Components | Hard Technical Constraints |
|---|---|---|---|
| **Static Free Tier** (Cloudflare Pages / Vercel Hobby) | **0 VNĐ** *(bandwidth limits apply)* | `flutter-app/build/web` (`69.49 MB`) + `admin-service/dist` (`~1.5 MB`) + Cloudflare CDN Brotli & TLS | Static files only; cannot host Python backends, Postgres, Mongo, or Kuzu KG. Keep `index.html`/`version.json` `no-cache`. |
| **Free PaaS Compute Tiers** (Render Free `512 MB`, Fly `256–512 MB`, Railway Trial) | **0 VNĐ** | **NOT VIABLE for AI Service** (can only test Backend without Whisper) | **Will OOM-crash `ai-service`:** Kuzu KG (`15,129` concepts) consumes `~680 MB` before loading `faster-whisper-base.en` (`1.2–1.8 GB` peak); 15-min cold starts trigger HTTP `504` timeouts; ephemeral disk wipes Whisper/Kuzu caches. |
| **Recommended Private Beta — Single VPS + Static CDN** *(1× 4 vCPU / 8 GB RAM / 40 GB SSD VPS + Cloudflare Pages Free)* | **~625,000 – 1,250,000 VNĐ/tháng** *(~\$25–\$50 + biến động API Gemini/Groq)* | Full Docker Compose (`postgres` 512M + `mongo` 512M + `redis` 512M + `backend` + `ai-service` + Nginx TLS + Fail2ban) + CDN frontends | Optimal cost/reliability for Private Beta: zero cold starts, persistent SSD volumes for `pg_dump`/Kuzu, ample headroom for `faster-whisper`. |
| **Public Production Baseline** *(Managed PostgreSQL + MongoDB/Redis + 2× App Nodes 4 vCPU / 8 GB + Load Balancer)* | **~2,000,000 – 4,500,000 VNĐ/tháng** *(~\$80–\$180 + biến động API)* | Separated Stateful DBs with PITR backups, scaled Backend/AI replicas behind Managed LB, CDN Edge Caching | Zero single-node downtime, automated daily DB backups, multi-provider Gemini + Groq quota redundancy. |
