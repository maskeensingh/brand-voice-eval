# Post-Launch Engineering Backlog (Deferred — Fix Only When Customer Needs It)

> **Rule:** Zero proactive coding during customer discovery. Record real edge cases here honestly; only fix once a real pilot hits them.

## Open Factuality Edge Cases (from Untouched `heldout_factuality_v3`, `n=20`)
1. **`h3-15` — Unbounded temporal/absolute claim `"indefinitely"` not flagged as `Unverified`**
   - **Draft:** *"QuartzAuth sessions stay valid indefinitely with zero downtime rotation."*
   - **Facts:** `["QuartzAuth sessions expire after 24 hours of inactivity."]`
   - **Observed:** `zero downtime` correctly flagged as `Policy Violation` (`source_index: None`), **but** `"stay valid indefinitely"` was not extracted as an unverified guarantee/duration claim (neither a number+unit nor currently in `GUARANTEE_RE`).
   - **Proposed fix (when prioritized):** Add `indefinitely`, `forever`, `permanently`, `always\s+valid` to `GUARANTEE_RE` (with negation guard) and add a regression test outside `heldout_factuality_v3`.
2. **`h3-16` — Uncommon double-negation spelling `"uncompliant"` missed**
   - **Draft:** *"HarborVault is not uncompliant with HIPAA and encrypts secrets at rest with AES-256-GCM."*
   - **Facts:** `["HarborVault is HIPAA compliant."]`
   - **Observed:** Our double-negation regex handles `uncertified` and `non-compliant`, **not** `"uncompliant"`, so it counted only 1 negation (`"not"`) and flagged a false contradiction.
   - **Proposed fix (when prioritized):** Add `uncompliant` to `NEGATIVE_LEXICAL_RE` (and consider a neutral morphology check for `un(?:certified|compliant|verified|approved|audited)`) + unit test.

## Known Non-Blocking Product Limitations
3. **`auth_enabled: false` default (local-only):** Do not host publicly or ingest private/PII customer files until `MIN_SECURITY_PLAN.md` (OIDC/SSO, server-derived `tenant_id`, Postgres, TLS, deletion/audit logs) is completed.
4. **LLM judge (`judge.py`) uncalibrated:** Requires 2 real independent human reviewers (`launch_ready/BLIND_HUMAN_REVIEW_SHAREABLE.md`).
5. **Rule-based rewriter:** Strips hype openers/exclamation marks only; does not perform automated factual rewriting.
6. **Automated feedback → retrain loop:** Planned roadmap direction only — not built in MVP.
7. **Synthetic evals ≠ production accuracy:** All metrics (`53/53` tests, `heldout_factuality_v3` `0/7` false-supported, `18/18` citations) come from synthetic test suites, not live customer PRs.
8. **Dashboard UI tiny clip:** `Supporting source facts` textarea clips line 3 slightly at `rows="5"` on `1440×960` — minor visual tweak, low priority.
