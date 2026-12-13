# LEXILINGO — SECURITY & PRODUCTION AUDIT REPORT

**Date:** 2026-11-26  
**Scope:** Backend FastAPI (`backend-service`), AI Service (`ai-service`), React Admin (`admin-service`), API Gateway (`gateway/nginx`), Flutter Web (`flutter-app`), and PostgreSQL (`5432`) / Redis (`6379`) / MongoDB (`27017`).

---

## 1. Security Findings Fixed During Audit

| Severity | Finding | Remediation Verified | Evidence |
|---|---|---|---|
| **High** | `backend-service/app/routes/lexi_fallback.py` passed `GEMINI_API_KEY` as a query parameter (`?key=...`), risking credential leakage in proxy logs/exception tracebacks. | Replaced URL query auth with `"x-goog-api-key"` request header, added secret-token output scrubbing (`AIza...`, `gsk_...`, `sk-...`, `Bearer ...`), bounded circuit breaker, optional Groq fallback, and history-free stateless caching. | [lexi_fallback.py](file:///D:/LexiLingo/LexiLingo/backend-service/app/routes/lexi_fallback.py), [test_lexi_fallback_reliability.py](file:///D:/LexiLingo/LexiLingo/backend-service/tests/test_lexi_fallback_reliability.py) (`3 passed`) |
| **Medium** | `gateway/nginx/templates/default.conf.template` allowed broad wildcard CORS origins (`*.vercel.app`, `*.netlify.app`, `*.devtunnels.ms`). | Restricted CORS origin map strictly to `lexilingo.me`, `*.lexilingo.me`, localhost/127.0.0.1 (local dev), and project-scoped `https://lexilingo(-[a-zA-Z0-9-]+)?\.vercel\.app$`. | [default.conf.template](file:///D:/LexiLingo/LexiLingo/gateway/nginx/templates/default.conf.template), [test_config_security.py](file:///D:/LexiLingo/LexiLingo/backend-service/tests/test_config_security.py) |

---

## 2. Verified Security Controls Matrix

| Control Area | Verified Implementation & Observations |
|---|---|
| **JWT & Refresh Tokens** | HS256 JWT + JTI-based Redis `TokenBlacklist`; logout/refresh revocation fail-closed with `503` when Redis unavailable; short-lived access tokens + refresh rotation. |
| **OAuth & Identity Linking** | Google Sign-In (`lexilingo-6ede8`) binds `(provider, provider_uid)` in `user_identities`; refuses email-only auto-merge (`409 Conflict`, requires explicit `POST /api/v1/auth/link-google`). |
| **RBAC & Privilege Escalation** | Normalized role tiers (`0=user`, `1=admin`, `2=super_admin`, accepting legacy `50`/`100`); `get_current_admin` & `get_current_super_admin` dependencies; self-demotion/super-admin deletion guards; Admin AI monitoring proxy (`X-Admin-Key`) kept server-side behind `super_admin` JWT. |
| **IDOR Protection** | Ownership enforced (`session.user_id == current_user.id`, `403`/`404` on cross-user access) across game sessions, Played Vocabulary (`/vocabulary-history/{id}`), Mistake Notebook (`/mistakes/{id}`), Lexi AI chat sessions, and learning attempts. |
| **CORS & Security Headers** | Production `Settings.validate_production_security()` rejects `devtunnels.ms`, `github.dev`, and repo-local credential paths; `SecurityHeadersMiddleware` sets `X-Frame-Options: DENY` and `Content-Security-Policy`; Gateway enforces scanner UA blocks + IP rules. |
| **Rate Limiting & Input Validation** | Pydantic strict schema validation + `RateLimitMiddleware` (sensitive auth/reward routes fail closed `503` if Redis down); per-user AI quota guard (`UserQuotaGuard` RPM/RPD/TPM/TPD in `ai-service`) + `/lexi-fallback/chat` `20 req/min/user`. |
| **File Upload & SSRF Safety** | Admin content uploads (`content_agent_uploads.py`) enforce `5 MB` cap, `20,000` row limit, valid UTF-8, `.csv/.json` allowlist, and mandatory `rights_confirmed=True` (`422` otherwise); Book/Image/Audio proxy uses `safe_get` SSRF domain allowlist. |
| **Secret Management** | `RedactSecretsLogFilter` scrubs secrets in logs; `entrypoint.sh` prints `<configured>` instead of `DATABASE_URL`; zero secrets committed in `gateway` or docs. |
| **Dependencies (`admin-service`)** | `pnpm audit --prod --json`: **`0` vulnerabilities** across `150` production dependencies (`0 critical / high / moderate / low`). |
| **Database Indexes & Queries** | Verified **31 indexes** in `lexilingo_test` across `vocabulary_items`, `game_sessions`, `user_vocabulary_encounters`, `user_question_attempts` (including unique anti-duplicate constraints `uq_vocab_word_pos`, `uq_user_vocab_encounters_user_item`, `uq_game_sessions_user_round_completion_key`). Pagination bounded (`le=50/100/200`); `selectinload` applied on hot course/roadmap queries. |
| **Health & Readiness** | `:8000/health` (`200`), `:8000/health/ready` (`200` checking PostgreSQL + Redis), `:8001/health` (`200` reporting `gemini_configured=true`, `groq_configured=false`, `ollama_enabled=false`). |

---

## 3. Remaining Pre-Production Operations Actions

1. Add `GROQ_API_KEY` (or configure multi-provider fallback) and set Google AI Studio budget alerts before Public Production traffic (**BLK-05**).
2. Execute schema-guarded Alembic migration (`f1a2b3c4d5e6`) and verified backup/restore per [LIVE_DB_MIGRATION_RUNBOOK.md](file:///D:/LexiLingo/LexiLingo/docs/LIVE_DB_MIGRATION_RUNBOOK.md) during an approved maintenance window (**BLK-02**).
3. Run Python `pip-audit` in CI behind internet access before building final release Docker images (`pyproject.toml` / `requirements.txt`).
