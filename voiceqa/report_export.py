"""Exportable Markdown and JSON review reports for pilot customers."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any


def build_review_report_data(
    brand_slug: str,
    brand_version: str,
    draft: str,
    facts: list[str],
    evaluation: dict[str, Any],
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "brand": brand_slug,
        "brand_version": brand_version,
        "rubric_version": evaluation.get("rubric_version"),
        "draft_sha256": hashlib.sha256(draft.encode("utf-8")).hexdigest(),
        "facts_count": len(facts),
        "verdict": (
            "PASS"
            if evaluation.get("passed")
            else ("BLOCKED" if evaluation.get("blocking_failure") else "NEEDS_REVIEW")
        ),
        "scores": {
            "overall": evaluation.get("overall_score"),
            "voice": evaluation.get("voice_score"),
            "factuality": evaluation.get("factuality_score"),
            "criteria": evaluation.get("criterion_scores", {}),
        },
        "factuality": evaluation.get("factuality", {}),
        "violations": evaluation.get("violations", []),
        "recommendations": evaluation.get("recommendations", []),
        "before_after": {
            "original_draft": draft,
            "suggested_rewrite": (evaluation.get("suggested_rewrite") or {}).get("text"),
            "rewrite_note": (evaluation.get("suggested_rewrite") or {}).get("note"),
        },
        "limitations": (
            "Deterministic checks and uncalibrated LLM evaluations cannot guarantee semantic "
            "correctness, legal compliance, or brand approval. Human review is required before publishing."
        ),
    }


def render_review_report_markdown(report: dict[str, Any]) -> str:
    s = report["scores"]
    f = report.get("factuality", {})
    lines = [
        f"# Brand Voice QA Review Report — {report['brand']} (v{report['brand_version']})",
        "",
        f"- **Generated:** `{report['generated_at']}`",
        f"- **Verdict:** **{report['verdict']}**",
        f"- **Draft SHA256:** `{report['draft_sha256'][:16]}…` (content omitted from header metadata)",
        f"- **Supporting facts supplied:** {report['facts_count']}",
        f"- **Scores:** Overall **{s['overall']:.2f}/5** · Voice **{s['voice']:.2f}/5** · Factuality **{s['factuality']:.2f}/5**",
        "",
        "## Evidence-Grounded Factuality Findings",
        "",
        f"{f.get('summary', '')}",
        "",
    ]
    findings = f.get("findings") or []
    if findings:
        lines += [
            "| Claim | Status | Confidence | Supporting Source | Reason | Next Action |",
            "|---|---|---|---|---|---|",
        ]
        for item in findings:
            src = item.get("source_quote") or "No matching source fact supplied"
            label = item.get("display_label") or item.get("status")
            lines.append(
                f"| `{item.get('claim', '').replace('|', '/')}` | **{label}** | "
                f"{item.get('confidence', 'medium')} | {src.replace('|', '/')} | "
                f"{item.get('evidence', '').replace('|', '/')} | "
                f"{item.get('recommendation', '').replace('|', '/')} |"
            )
    else:
        lines.append("_No factual claims flagged against supplied facts._")

    lines += ["", "## Brand Voice & Policy Violations", ""]
    viols = report.get("violations") or []
    if viols:
        for v in viols:
            lines.append(
                f"- **[{v['severity'].upper()} · {v['confidence']} conf] `{v['rule_id']}`:** "
                f"{v['message']} — _Suggestion:_ {v['suggestion']}"
            )
    else:
        lines.append("_Zero rule violations detected._")

    ba = report.get("before_after") or {}
    if ba.get("suggested_rewrite"):
        lines += [
            "",
            "## Before vs. After Comparison",
            "",
            f"> _{ba.get('rewrite_note', '')}_",
            "",
            "### Original Draft",
            "",
            ba["original_draft"],
            "",
            "### Suggested Rewrite",
            "",
            ba["suggested_rewrite"],
        ]

    lines += [
        "",
        "## Limitations",
        "",
        report["limitations"],
        "",
    ]
    return "\n".join(lines)


def serialize_review_report_json(report: dict[str, Any]) -> str:
    return json.dumps(report, indent=2) + "\n"
