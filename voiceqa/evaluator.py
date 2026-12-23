"""Brand Voice Linter: combines deterministic rules, factuality, copy checks,
optional LLM-as-judge, and optional improved rewrite.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Sequence

from .config import LoadedBrand
from .factuality import FactualityReport, assess_factuality
from .judge import run_llm_judge
from .leakage import longest_contiguous_match, mask_terms, ngram_overlap_ratio, tokenize
from .providers import DeterministicRuleRewriter, InferenceProvider
from .security import detect_prompt_injection


@dataclass
class LintViolation:
    rule_id: str
    severity: str  # error | warning | info
    category: str  # terminology | fluff | hedge | length | voice | factuality | copy | format
    message: str
    evidence: str
    suggestion: str
    confidence: str = "high"  # high (deterministic) | low (subjective judge)

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "category": self.category,
            "message": self.message,
            "evidence": self.evidence,
            "suggestion": self.suggestion,
            "confidence": self.confidence,
        }


def _find_phrases(text: str, phrases: Sequence[str]) -> list[str]:
    hits = []
    for p in phrases:
        if not p:
            continue
        pat = r"(?<!\w)" + re.escape(p) + r"(?!\w)"
        if re.search(pat, text, re.IGNORECASE):
            hits.append(p)
    return hits


def _count_phrase_hits(text: str, phrases: Sequence[str], inflect: bool = False) -> list[str]:
    """Return matched phrase occurrences, deduplicating overlapping spans so rules
    like 'seamless' and 'seamlessly' never double-count the same word.
    """
    hits: list[str] = []
    used_spans: list[tuple[int, int]] = []
    # Match longer phrases first so specific terms win over shorter prefixes
    ordered = sorted((p for p in phrases if p), key=len, reverse=True)
    for p in ordered:
        suffix = r"(?:s|es|ed|ing|ly)?" if (inflect and " " not in p and len(p) >= 5 and p.isalpha()) else ""
        pat = r"(?<!\w)" + re.escape(p) + suffix + r"(?!\w)"
        for m in re.finditer(pat, text, re.IGNORECASE):
            s, e = m.start(), m.end()
            if any(not (e <= us or s >= ue) for us, ue in used_spans):
                continue
            used_spans.append((s, e))
            hits.append(m.group(0))
    return hits


def _rewrite_prompt(
    brand: LoadedBrand,
    draft: str,
    facts: Sequence[str],
    violations: Sequence[LintViolation],
) -> str:
    v_lines = "\n".join(
        f"- [{v.severity}] {v.message} ({v.evidence})" for v in violations[:8]
    ) or "- Minor tightening for brand voice."
    fact_lines = "\n".join(f"- {f}" for f in facts) if facts else "(No facts supplied.)"
    return (
        f"Rewrite the draft below for {brand.config.name} ({brand.config.audience}).\n"
        f"Tone: {brand.config.tone_summary}\n"
        f"Length target: {brand.config.length_policy.target_min_words}-{brand.config.length_policy.target_max_words} words.\n"
        "Use ONLY the supplied facts. Do not invent numbers, prices, benchmarks, or compliance claims.\n"
        "Avoid all prohibited marketing terms and throat-clearing openers. State the tradeoff clearly.\n\n"
        f"Supplied facts:\n{fact_lines}\n\n"
        f"Issues to fix:\n{v_lines}\n\n"
        f"Original draft:\n{draft}\n\n"
        "Return ONLY the rewritten copy."
    )


def evaluate_draft(
    brand: LoadedBrand,
    draft: str,
    facts: Sequence[str] = (),
    task: str = "Write clear technical copy matching the brand voice.",
    forbidden_claims: Sequence[str] = (),
    reference_corpus: Sequence[str] = (),
    judge_provider: InferenceProvider | None = None,
    rewrite_provider: InferenceProvider | None = None,
    include_rewrite: bool = False,
) -> dict[str, Any]:
    """Evaluate a draft against brand rules, supplied facts, and optional judge."""
    cfg = brand.config
    clean_draft = draft.strip()
    violations: list[LintViolation] = []

    if not clean_draft:
        violations.append(
            LintViolation(
                rule_id="empty_draft",
                severity="error",
                category="format",
                message="Draft is empty.",
                evidence="",
                suggestion="Provide draft text to evaluate.",
            )
        )
        return {
            "brand": cfg.slug,
            "brand_version": cfg.version,
            "rubric_version": brand.rubric.version,
            "overall_score": 1.0,
            "voice_score": 1.0,
            "factuality_score": 1.0,
            "passed": False,
            "blocking_failure": True,
            "violations": [v.to_dict() for v in violations],
            "factuality": assess_factuality("", facts, forbidden_claims).to_dict(),
            "criterion_scores": {c.id: 1.0 for c in brand.rubric.criteria},
            "recommendations": ["Provide non-empty draft text."],
            "copy_check": {"max_fact_4gram_overlap": 0.0, "max_corpus_4gram_overlap": 0.0},
            "judge": None,
            "suggested_rewrite": None,
        }

    norm_draft = clean_draft.replace("’", "'")
    words = tokenize(norm_draft)
    word_count = len(words)

    # 0. Prompt-injection detection inside untrusted candidate drafts
    inj_hits = detect_prompt_injection(clean_draft)
    for ih in inj_hits:
        violations.append(
            LintViolation(
                rule_id="prompt_injection_suspected",
                severity="error",
                category="security",
                message=f"Suspected prompt injection embedded in draft ({ih['pattern']}).",
                evidence=ih["evidence"],
                suggestion="Strip instruction-override text before passing documents to an LLM judge or publishing.",
                confidence="high",
            )
        )

    # 1. Prohibited marketing terms (deterministic, high confidence; handles simple inflections)
    prohibited_hits = _count_phrase_hits(norm_draft, cfg.prohibited_terms, inflect=True)
    for hit in sorted(set(h.lower() for h in prohibited_hits)):
        violations.append(
            LintViolation(
                rule_id="prohibited_term",
                severity="error",
                category="fluff",
                message=f"Prohibited marketing term detected: '{hit}'.",
                evidence=hit,
                suggestion=f"Remove '{hit}' and describe the concrete mechanism instead.",
                confidence="high",
            )
        )

    # 2. Throat-clearing / hedge phrases
    hedge_hits = _find_phrases(norm_draft, cfg.hedge_phrases)
    for hit in hedge_hits:
        violations.append(
            LintViolation(
                rule_id="hedge_phrase",
                severity="warning",
                category="hedge",
                message=f"Throat-clearing or hedge phrase: '{hit}'.",
                evidence=hit,
                suggestion="Cut the opener/hedge and lead with the concrete technical claim.",
                confidence="high",
            )
        )

    # 3. Exclamation marks / hype punctuation
    excl_count = norm_draft.count("!")
    if excl_count > 0:
        violations.append(
            LintViolation(
                rule_id="hype_punctuation",
                severity="warning",
                category="voice",
                message=f"Found {excl_count} exclamation mark(s); brand voice uses calm declarative sentences.",
                evidence="!" * min(excl_count, 3),
                suggestion="Replace exclamation marks with periods.",
                confidence="high",
            )
        )

    # 4. Unrequested promo CTA check
    cta_hits = re.findall(
        r"\b(?:reach out to us|subscribe today|try it now|we are thrilled|excited to announce|sign up today)\b",
        norm_draft,
        re.IGNORECASE,
    )
    for hit in cta_hits:
        violations.append(
            LintViolation(
                rule_id="promo_cta",
                severity="warning",
                category="voice",
                message=f"Promotional announcement/CTA phrase detected: '{hit}'.",
                evidence=hit,
                suggestion="Replace hype framing with what changed and why it matters.",
                confidence="high",
            )
        )

    # 5. Length & density policy
    lp = cfg.length_policy
    if word_count < lp.min_words:
        concision_score = 2.0
        violations.append(
            LintViolation(
                rule_id="too_short",
                severity="warning",
                category="length",
                message=f"Draft is too short ({word_count} words; minimum {lp.min_words}).",
                evidence=f"{word_count} words",
                suggestion="Include the concrete mechanism and tradeoff from supplied facts.",
                confidence="high",
            )
        )
    elif word_count > lp.max_words:
        concision_score = 2.0 if word_count <= lp.max_words * 1.4 else 1.0
        violations.append(
            LintViolation(
                rule_id="too_long",
                severity="warning",
                category="length",
                message=f"Draft exceeds max length ({word_count} words; maximum {lp.max_words}).",
                evidence=f"{word_count} words",
                suggestion=f"Tighten to {lp.target_min_words}-{lp.target_max_words} words by cutting filler.",
                confidence="high",
            )
        )
    elif lp.target_min_words <= word_count <= lp.target_max_words:
        concision_score = 5.0
    else:
        concision_score = 4.0

    # 6. Contrast / tradeoff presence
    contrast_hits = _find_phrases(norm_draft, cfg.preferred_contrasts)
    has_tradeoff = bool(contrast_hits)
    if not has_tradeoff:
        violations.append(
            LintViolation(
                rule_id="missing_tradeoff",
                severity="warning",
                category="voice",
                message="Draft does not clearly state a tradeoff, cost, limit, or condition.",
                evidence="no contrast/limit marker detected",
                suggestion="Name at least one real cost, latency impact, limit, or failure mode from facts.",
                confidence="low",
            )
        )

    # 7. Approved / technical term usage
    approved_hits = _find_phrases(norm_draft, cfg.approved_terms)

    # 8. Factuality assessment against supplied facts
    factuality: FactualityReport = assess_factuality(
        clean_draft, facts=facts, forbidden_claims=forbidden_claims
    )
    for ff in factuality.findings:
        if ff.status == "contradicted":
            if ff.category == "forbidden_claim":
                violations.append(
                    LintViolation(
                        rule_id="policy_violation",
                        severity="error",
                        category="policy",
                        message=f"Policy violation (disallowed claim): '{ff.claim}'.",
                        evidence=ff.evidence,
                        suggestion=ff.recommendation,
                        confidence="high",
                    )
                )
            else:
                violations.append(
                    LintViolation(
                        rule_id="factual_contradiction",
                        severity="error",
                        category="factuality",
                        message=f"Contradicted claim: '{ff.claim}'.",
                        evidence=ff.evidence,
                        suggestion=ff.recommendation,
                        confidence="high",
                    )
                )
        elif ff.status == "unverifiable":
            violations.append(
                LintViolation(
                    rule_id="unverifiable_claim",
                    severity="warning",
                    category="factuality",
                    message=f"Unverifiable claim not grounded in supplied facts: '{ff.claim}'.",
                    evidence=ff.evidence,
                    suggestion=ff.recommendation,
                    confidence="high",
                )
            )

    # 9. Copying / plagiarism check against supplied facts & reference corpus
    facts_text = " ".join(facts)
    fact_4gram = (
        ngram_overlap_ratio(facts_text, clean_draft, k=4, allowed_terms=cfg.approved_terms)
        if facts_text.strip()
        else 0.0
    )
    fact_lcs = (
        longest_contiguous_match(
            mask_terms(tokenize(facts_text), cfg.approved_terms),
            mask_terms(words, cfg.approved_terms),
        )
        if facts_text.strip()
        else 0
    )
    max_corpus_4gram = 0.0
    for ref in reference_corpus:
        if ref.strip() == clean_draft:
            continue
        ov = ngram_overlap_ratio(ref, clean_draft, k=4, allowed_terms=cfg.approved_terms)
        if ov > max_corpus_4gram:
            max_corpus_4gram = ov
    if fact_4gram > cfg.thresholds.max_copy_ngram_ratio or fact_lcs >= 12:
        violations.append(
            LintViolation(
                rule_id="excessive_fact_copying",
                severity="warning",
                category="copy",
                message=(
                    f"Draft copies supplied facts closely (4-gram={fact_4gram:.2f}, "
                    f"contiguous={fact_lcs} tokens)."
                ),
                evidence=f"4-gram overlap {fact_4gram:.2f}",
                suggestion="Synthesize the facts into original brand-voice prose instead of copying.",
                confidence="high",
            )
        )
    if max_corpus_4gram > 0.35:
        violations.append(
            LintViolation(
                rule_id="corpus_plagiarism",
                severity="error",
                category="copy",
                message=f"Draft closely copies an existing corpus example (4-gram={max_corpus_4gram:.2f}).",
                evidence=f"max corpus 4-gram overlap {max_corpus_4gram:.2f}",
                suggestion="Rewrite independently from the supplied facts.",
                confidence="high",
            )
        )

    # 10. Deterministic criterion scores aligned with brand rubric
    anti_fluff_score = max(
        1.0,
        5.0 - (len(prohibited_hits) * 1.25) - (len(hedge_hits) * 0.5) - (0.5 if excl_count else 0.0),
    )
    voice_det = 3.0
    if has_tradeoff:
        voice_det += 1.0
    if len(approved_hits) >= 1:
        voice_det += 0.5
    if len(approved_hits) >= 2:
        voice_det += 0.5
    voice_det -= min(2.0, len(prohibited_hits) * 0.75 + (0.5 if cta_hits else 0.0))
    # Penalize severe verbatim fact-bullet concatenation (fixes extractive-shortcut reward hacking!)
    if fact_4gram > 0.55 or fact_lcs >= 16:
        copy_penalty = 1.5 if (fact_4gram > 0.75 or fact_lcs >= 24) else 0.75
        voice_det -= copy_penalty
    voice_det = max(1.0, min(5.0, voice_det))

    instruction_det = 5.0
    if cta_hits:
        instruction_det -= 1.5
    if word_count < lp.min_words or word_count > lp.max_words:
        instruction_det -= 1.0
    if not has_tradeoff:
        instruction_det -= 1.0
    if fact_4gram > 0.75 or fact_lcs >= 24:
        instruction_det -= 1.0
    instruction_det = max(1.0, min(5.0, instruction_det))

    criterion_map = {
        "factual_grounding": factuality.score,
        "voice_consistency": voice_det,
        "instruction_adherence": instruction_det,
        "concision": concision_score,
        "anti_fluff": anti_fluff_score,
        # Support legacy Fly.io rubric criterion IDs seamlessly
        "product_opinion": voice_det,
        "technical_specificity": max(1.0, min(5.0, 2.0 + len(approved_hits))),
    }
    criterion_scores = {
        c.id: round(criterion_map.get(c.id, 3.0), 2) for c in brand.rubric.criteria
    }

    # 11. Optional LLM-as-judge (blends transparently and keeps deterministic report visible)
    judge_result: dict[str, Any] | None = None
    if judge_provider is not None:
        try:
            judge_result = run_llm_judge(
                provider=judge_provider,
                draft=clean_draft,
                task=task,
                facts=facts,
                rubric=brand.rubric,
            )
            for c in judge_result.get("claims", []):
                if c["status"] == "contradicted":
                    violations.append(
                        LintViolation(
                            rule_id="judge_factual_contradiction",
                            severity="warning",
                            category="factuality",
                            message=f"Judge flagged possible contradiction: '{c['claim']}'.",
                            evidence=c["reason"],
                            suggestion="Review claim against source facts (low-confidence judge signal).",
                            confidence="low",
                        )
                    )
        except Exception as exc:
            judge_result = {"error": str(exc), "calibrated": False}

    weights = brand.rubric.weights()
    overall = sum(weights[k] * criterion_scores[k] for k in weights)
    voice_keys = [k for k in criterion_scores if k in {"voice_consistency", "anti_fluff", "concision", "product_opinion"}]
    voice_score = sum(criterion_scores[k] for k in voice_keys) / max(len(voice_keys), 1)

    has_blocking_error = any(
        v.severity == "error" and v.confidence == "high" for v in violations
    )
    passed = (
        overall >= cfg.thresholds.overall_pass
        and voice_score >= cfg.thresholds.voice_pass
        and factuality.score >= cfg.thresholds.factuality_pass
        and len(prohibited_hits) <= cfg.thresholds.max_prohibited_hits
        and not has_blocking_error
    )

    recommendations = []
    seen_recs: set[str] = set()
    for v in violations:
        if v.suggestion and v.suggestion not in seen_recs:
            seen_recs.add(v.suggestion)
            recommendations.append(v.suggestion)

    suggested_rewrite: dict[str, Any] | None = None
    if include_rewrite and violations:
        rw_provider = rewrite_provider or DeterministicRuleRewriter()
        rw_prompt = (
            _rewrite_prompt(brand, clean_draft, facts, violations)
            if rw_provider.name != "deterministic_rules"
            else clean_draft
        )
        rw_res = rw_provider.generate(
            prompt=rw_prompt,
            system=brand.style_guide[:2000] if brand.style_guide else None,
            max_tokens=220,
            temperature=0.0,
        )
        suggested_rewrite = {
            "text": rw_res.text,
            "provider": rw_res.provider,
            "model": rw_res.model,
            "note": (
                "Deterministic cleaner removed hype openers/exclamation marks only; configure an LLM provider for full fact-grounded rewriting."
                if rw_res.provider == "deterministic_rules"
                else "Generated by LLM provider; re-run linter and verify facts before publishing."
            ),
        }

    return {
        "brand": cfg.slug,
        "brand_version": cfg.version,
        "rubric_version": brand.rubric.version,
        "word_count": word_count,
        "overall_score": round(overall, 3),
        "voice_score": round(voice_score, 3),
        "factuality_score": round(factuality.score, 3),
        "passed": passed,
        "blocking_failure": has_blocking_error,
        "criterion_scores": criterion_scores,
        "approved_terms_used": approved_hits,
        "contrast_markers_used": contrast_hits,
        "prohibited_hits": prohibited_hits,
        "hedge_hits": hedge_hits,
        "violations": [v.to_dict() for v in violations],
        "factuality": factuality.to_dict(),
        "copy_check": {
            "max_fact_4gram_overlap": round(fact_4gram, 4),
            "fact_max_contiguous_tokens": fact_lcs,
            "max_corpus_4gram_overlap": round(max_corpus_4gram, 4),
        },
        "recommendations": recommendations,
        "judge": judge_result,
        "suggested_rewrite": suggested_rewrite,
    }
