# Security & Deployment Readiness Audit

**Date:** 2026-12-22
**Current status:** **LOCAL-ONLY MVP — NOT SAFE FOR PUBLIC MULTI-CUSTOMER HOSTING.**
`/api/health` explicitly reports `"auth_enabled": false` and `"deployment_mode": "local_only_do_not_expose_publicly"`.

---

## 1. Current Control Status

| Surface | Current State | Risk Rating | Notes |
|---|---|---|---|
| **Authentication** | None (`auth_enabled: false`) | **CRITICAL** (blocker for public hosting) | Acceptable only on `127.0.0.1` for local demos. |
| **Tenant isolation** | `tenant_id` column & folder separation implemented and tested | **HIGH** (blocker until auth) | Server currently trusts client-supplied `tenant_id` — trivial spoofing if exposed. |
| **File uploads** | 512 KB cap, `.md/.markdown/.txt` allowlist, null-byte/control-char rejection, `sanitize_filename`, `safe_resolve_within` | **LOW** (good for MVP) | Still lacks ASGI-level body-size middleware before JSON parsing & virus scanning for binary formats (not accepted). |
| **Prompt injection** | Regex detection (`prompt_injection_suspected` blocking violation) + XML delimiter fencing in `judge.py` | **MEDIUM** | Reduces obvious overrides; determined adversarial phrasing can still evade regexes when passed to an LLM. |
| **Data storage** | Local plaintext SQLite (`voiceqa.db`, gitignored) + local files in `brands/*/references/` | **MEDIUM** | No encryption at rest, no automated retention/deletion TTL, no backup policy. |
| **Logging & privacy** | `redact_for_log()` helper provided; no draft bodies logged by `voiceqa/api.py` | **LOW** | Standard `uvicorn` access logs still record query params (`tenant_id`, `brand`). Avoid sensitive IDs in URLs. |
| **HTTP security headers** | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, strict CSP, localhost-only CORS | **LOW** | Good baseline. Add HSTS once TLS termination is added. |
| **Rate limiting & DoS** | None | **HIGH** (blocker for public hosting) | Expose only locally until request rate limiting + max JSON body middleware are added. |
| **Secrets handling** | OpenAI-compatible provider reads API key from env var only; repo scan returned `NO_SECRETS_FOUND` | **LOW** | Never paste API keys into `brand.yaml` or client requests. |
| **Third-party IP/data** | `finetune/scraped/` and verbatim Fly.io excerpt outputs are gitignored | **LOW** | Confirm customer data licensing before running any external pilot. |

---

## 2. Deployment Readiness Checklist (Must Complete ALL Before Public/Private Customer Hosting)

- [ ] **Authentication:** Add OIDC/SSO (e.g., Auth0/Clerk/WorkOS) or hashed per-tenant API keys (`Bearer` token).
- [ ] **Server-derived tenant identity:** Derive `tenant_id` exclusively from verified auth claims — remove client-supplied `tenant_id` overrides.
- [ ] **Authorization / RBAC:** Separate `admin`, `editor`, and `reviewer` permissions (prevent reviewers from viewing blind answer keys!).
- [ ] **Transport & Edge Security:** TLS 1.3 termination, HSTS, strict production CORS origin list, ASGI max-body-size middleware, and per-IP/per-tenant rate limiting.
- [ ] **Storage & Retention:** Migrate from SQLite to managed Postgres with encryption at rest, automated backups, per-tenant deletion endpoint (`DELETE /api/tenant/data`), and retention TTLs.
- [ ] **Audit Logging:** Record config changes, brand creations, reference uploads, and report exports without logging raw draft text.
- [ ] **LLM Data Processing:** Sign DPAs / zero-data-retention agreements with any external LLM provider used for judging or rewriting, or deploy local/VPC inference only.
- [ ] **External Security Check:** Dependency vulnerability scan (`pip-audit`), secret scanning in CI, and basic penetration test of upload/auth/tenant routes.

---

## 3. Safe Rule for External Pilots Today

Until the checklist above is complete:
- **OK:** Run live screen-shared demos locally (`127.0.0.1`) using synthetic data (`meridian-cloud`, `northstar-api`), or let a pilot partner run the open-source CLI/repo **inside their own local environment / private GitHub Actions runner**.
- **NOT OK:** Host this FastAPI app on a public URL or upload confidential customer docs to a shared machine.
