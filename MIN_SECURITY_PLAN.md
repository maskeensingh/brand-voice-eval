# Minimum-Security Implementation Plan (External Pilot)

> **Status:** `auth_enabled: false` by default for local-only demos. **Do NOT expose this app publicly until all "Required Before Hosting" items below are completed and tested.**

## Implemented & Tested Locally Today (Zero Secrets, Zero Paid Services)
1. **Optional bearer-token gate (`VOICEQA_API_KEY`):** Constant-time `hmac.compare_digest` check protecting all `/api/*` routes except `/api/health` when configured. Tested in `tests/test_phase6.py`.
2. **In-memory per-IP rate limiter (`VOICEQA_RATE_LIMIT_PER_MIN`, default `120/min`):** Sliding 60-second window returning HTTP `429` + `Retry-After: 60`.
3. **ASGI pre-parse request body cap (`1 MB`):** Returns HTTP `413` before Pydantic/JSON parsing.
4. **Upload & path safety (`voiceqa/security.py`):** `.md/.markdown/.txt` allowlist, 512 KB cap, null-byte/control-char rejection, `sanitize_filename`, `safe_resolve_within`.
5. **Prompt-injection detection + XML delimiter fencing** in `evaluator.py` & `judge.py`.
6. **Security headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, strict CSP, localhost-only CORS.
7. **Zero-content logging helper (`redact_for_log`)** and gitignored `voiceqa.db` / scraped files.

## Required Before Hosting for an External Customer Pilot
| Control | Minimum Concrete Implementation | Why Non-Negotiable |
|---|---|---|
| **Authentication** | OIDC/SSO or hashed per-tenant API keys stored in DB (never single shared env var for >1 customer) | Prevents unauthorized access to private drafts |
| **Server-derived `tenant_id`** | Resolve tenant strictly from authenticated token; reject client-supplied `tenant_id` overrides | Stops cross-tenant spoofing |
| **RBAC** | `admin` / `editor` / `reviewer` scopes (block reviewers from `?unblind=true` keys) | Protects blind eval integrity & config writes |
| **TLS + Reverse Proxy** | Caddy/Nginx/Cloudflare TLS 1.3 + HSTS + exact production CORS origin | Encrypts customer drafts in transit |
| **Encrypted Storage + Retention** | Managed Postgres (or encrypted disk volume), automated backups, `DELETE` endpoint & TTL | Supports confidentiality & deletion promises |
| **Safe Logging** | Strip query params containing IDs/secrets; log only hashed draft metadata | Prevents accidental draft leaks into logs |
| **CI Supply Chain** | `pip-audit` + secret scanning in GitHub Actions | Catches vulnerable dependencies early |
