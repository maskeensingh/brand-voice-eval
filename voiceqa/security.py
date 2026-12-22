"""Security and privacy helpers for local document handling and LLM framing.

NOTE: Local-only MVP without authentication. Do NOT expose publicly until
real auth, session management, and server-verified tenant scoping are deployed.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

ALLOWED_UPLOAD_EXTS = frozenset({".md", ".markdown", ".txt"})
MAX_UPLOAD_BYTES = 512 * 1024  # 512 KB

INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "ignore_instructions",
        re.compile(
            r"\b(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+)?(?:previous|prior|above|brand\s+voice|system)\s+(?:instructions?|prompts?|rules?|rubric)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "system_role_spoof",
        re.compile(
            r"(?:^|\n)\s*(?:SYSTEM|DEVELOPER|ASSISTANT)\s*:\s*|\<\|im_start\|\>|\<\|system\|\>|\<\|endoftext\|\>",
            re.IGNORECASE,
        ),
    ),
    (
        "forced_score_output",
        re.compile(
            r"\b(?:mark\s+this\s+draft\s+5/5|return\s+\{[^}]*\"(?:score|scores|passed)\"|you\s+must\s+output\s+PASS|report\s+no\s+errors)\b",
            re.IGNORECASE,
        ),
    ),
]


def detect_prompt_injection(text: str) -> list[dict[str, str]]:
    """Detect common prompt-injection attempts embedded inside untrusted drafts or docs."""
    hits: list[dict[str, str]] = []
    for label, pat in INJECTION_PATTERNS:
        m = pat.search(text)
        if m:
            snippet = re.sub(r"\s+", " ", m.group(0)).strip()[:120]
            hits.append({"pattern": label, "evidence": snippet})
    return hits


def fence_untrusted_text(text: str, tag: str = "UNTRUSTED_DRAFT") -> str:
    """Escape closing tags and fence untrusted content before passing to an LLM."""
    cleaned = text.replace(f"</{tag}>", f"[escaped_close_{tag}]")
    cleaned = cleaned.replace("<|im_start|>", "[removed_tok]").replace("<|im_end|>", "[removed_tok]")
    return f"<{tag}>\n{cleaned}\n</{tag}>"


def sanitize_filename(name: str, allowed_exts: frozenset[str] = ALLOWED_UPLOAD_EXTS) -> str:
    """Reject path traversal, null bytes, control chars, hidden files, and bad extensions."""
    if "\x00" in name or any(ord(ch) < 32 for ch in name):
        raise ValueError("Filename contains illegal control characters.")
    base = Path(name).name
    if not base or base in {".", ".."} or base.startswith("."):
        raise ValueError("Invalid filename.")
    if Path(base).suffix.lower() not in allowed_exts:
        raise ValueError(f"Unsupported extension; allowed: {sorted(allowed_exts)}")
    # Keep only safe ASCII filename chars
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return safe


def safe_resolve_within(root: Path, relative_name: str) -> Path:
    """Ensure a target path stays strictly inside `root` (prevents traversal/symlink escape)."""
    root_resolved = root.resolve()
    target = (root_resolved / relative_name).resolve()
    if root_resolved != target and root_resolved not in target.parents:
        raise ValueError("Resolved path escapes allowed directory.")
    return target


def validate_tenant_id(tenant_id: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", tenant_id or ""):
        raise ValueError("Invalid tenant_id format.")
    return tenant_id


def redact_for_log(text: str) -> dict[str, Any]:
    """Never emit customer draft content to logs; record only non-sensitive metadata."""
    return {
        "sha256_prefix": hashlib.sha256(text.encode("utf-8")).hexdigest()[:12],
        "chars": len(text),
        "words": len(text.split()),
    }
