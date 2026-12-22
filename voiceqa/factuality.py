"""Evidence-grounded factuality assessment.

Distinguishes:
- supported: claim matches a cited supplied fact
- contradicted: direct conflict with supplied facts (numerical, feature polarity,
  or explicitly disallowed claim) — includes exact supporting source quote
- unverifiable: claim lacks sufficient evidence in supplied facts (NEVER labeled false)

Always uses conservative language: deterministic checks cannot prove semantic
truth beyond the supplied source facts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Sequence

from .leakage import STOPWORDS, normalize_text, tokenize

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

METRIC_RE = re.compile(
    r"(?:\$\s?\d[\d,]*(?:\.\d+)?|\bv?\d+\.\d+(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*(?:%|ms|s|sec|seconds?|m|min|minutes?|h|hr|hours?|days?|KB|MB|GB|TB|GHz|MHz|rps|req/s|QPS|x|×)(?![A-Za-z0-9])|\b\d[\d,]*(?:\.\d+)?\b)",
    re.IGNORECASE,
)
UNIT_METRIC_RE = re.compile(
    r"\b(\d[\d,]*(?:\.\d+)?)\s*(%|ms|s|sec|seconds?|min|minutes?|h|hr|hours?|days?|KB|MB|GB|TB|rps|req/s|QPS)\b",
    re.IGNORECASE,
)
COMPLIANCE_RE = re.compile(
    r"\b(HIPAA|SOC\s?2|FedRAMP|PCI[- ]?DSS|ISO\s?27001|GDPR|CCPA)\s+(?:certified|compliant|ready|approved|audited)?\b",
    re.IGNORECASE,
)
GUARANTEE_RE = re.compile(
    r"\b(zero\s+(?:downtime|data loss|latency|risk|overhead|downsides|errors|cost)|100%\s+(?:uptime|accurate|compliant|secure|delivery|free)|guarantee[ds]?|never\s+(?:fails?|loses?|drops?|expires?)|unlimited\s+(?:scale|cardinality|retention|retries|storage|buffer))\b",
    re.IGNORECASE,
)
PERCENT_CHANGE_RE = re.compile(
    r"\b(?:reduc(?:e[ds]?|ing)|improv(?:e[ds]?|ing)|cut(?:s|ting)?|lower(?:s|ed|ing)?|increas(?:e[ds]?|ing)|sav(?:e[ds]?|ing)|faster|slower|cheaper)\b[^.?!]{0,40}\b(\d+(?:\.\d+)?\s*(?:%|x|×))(?![A-Za-z0-9])",
    re.IGNORECASE,
)
NEGATION_RE = re.compile(
    r"\b(?:not|no|never|cannot|can't|doesn't|does\s+not|do\s+not|don't|isn't|is\s+not|won't|will\s+not|without|lacks?|neither|nor)\b",
    re.IGNORECASE,
)
HTTP_STATUS_CODES = frozenset(
    {"200", "201", "204", "301", "302", "400", "401", "403", "404", "409", "413", "429", "500", "502", "503", "504"}
)

# Normalize em-dashes and punctuation to spaces when checking negation windows
DASH_SPACE_RE = re.compile(r"[—–-]+")

# Feature polarity patterns extracted from supplied facts
FACT_NO_SUPPORT_RE = re.compile(
    r"\b(?:does\s+not|do\s+not|doesn't|don't|cannot)\s+(?:support|include|allow|provide)\s+([^.;,]+)",
    re.IGNORECASE,
)
FACT_NOT_SUPPORTED_RE = re.compile(
    r"\b([a-z0-9][a-z0-9\s-]{2,40}?)\s+(?:is|are)\s+not\s+supported\b",
    re.IGNORECASE,
)
FACT_REQUIRES_RE = re.compile(
    r"\brequires?\s+(?:a\s+|an\s+|the\s+)?([^.;,]+?)(?=\s+(?:with\s+no|without|instead\s+of|rather\s+than)\b|[.;,]|$)",
    re.IGNORECASE,
)


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    return [s.strip() for s in SENTENCE_SPLIT_RE.split(text) if s.strip()]


def _canon_num(raw: str) -> str:
    s = re.sub(r"\s+", "", raw.lower()).replace(",", "")
    s = s.replace("×", "x")
    s = re.sub(r"seconds?$", "s", s)
    s = re.sub(r"minutes?$", "min", s)
    s = re.sub(r"hours?$", "h", s)
    return s


def _unit_family(unit: str) -> str:
    u = unit.lower()
    if u in {"kb", "mb", "gb", "tb"}:
        return "bytes"
    if u in {"ms", "s", "sec", "second", "seconds", "min", "minute", "minutes", "h", "hr", "hour", "hours"}:
        return "time"
    if u in {"day", "days"}:
        return "days"
    if u == "%":
        return "percent"
    return u


def _to_base_value(num_str: str, unit: str) -> float:
    val = float(num_str.replace(",", ""))
    u = unit.lower()
    scale = {
        "kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12,
        "ms": 0.001, "s": 1.0, "sec": 1.0, "second": 1.0, "seconds": 1.0,
        "min": 60.0, "minute": 60.0, "minutes": 60.0,
        "h": 3600.0, "hr": 3600.0, "hour": 3600.0, "hours": 3600.0,
    }.get(u, 1.0)
    return val * scale


def _content_words(text: str) -> set[str]:
    return {t for t in tokenize(text) if t not in STOPWORDS and len(t) > 2}


def _find_best_source(claim_text: str, facts: Sequence[str]) -> tuple[int | None, str]:
    c_words = _content_words(claim_text)
    if not c_words or not facts:
        return (None, "")
    best_idx: int | None = None
    best_ov = 0
    for idx, f in enumerate(facts, start=1):
        ov = len(c_words & _content_words(f))
        if ov > best_ov:
            best_ov = ov
            best_idx = idx
    if best_idx is None or best_ov == 0:
        return (None, "")
    return (best_idx, facts[best_idx - 1])


@dataclass
class ClaimFinding:
    claim: str
    status: str  # supported | unverifiable | contradicted
    category: str
    evidence: str
    recommendation: str
    source_quote: str = ""
    source_index: int | None = None
    confidence: str = "medium"  # high | medium | low

    @property
    def display_label(self) -> str:
        return {
            "supported": "Supported",
            "contradicted": "Contradicted",
            "unverifiable": "Unverified (insufficient evidence)",
        }.get(self.status, self.status)

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim": self.claim,
            "status": self.status,
            "display_label": self.display_label,
            "category": self.category,
            "confidence": self.confidence,
            "source_index": self.source_index,
            "source_quote": self.source_quote or "No matching source fact supplied.",
            "evidence": self.evidence,
            "recommendation": self.recommendation,
        }


@dataclass
class FactualityReport:
    score: float
    supported_count: int
    unverifiable_count: int
    contradicted_count: int
    findings: list[ClaimFinding] = field(default_factory=list)
    facts_provided: bool = True
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "score": round(self.score, 2),
            "facts_provided": self.facts_provided,
            "supported_count": self.supported_count,
            "unverifiable_count": self.unverifiable_count,
            "contradicted_count": self.contradicted_count,
            "summary": self.summary,
            "findings": [f.to_dict() for f in self.findings],
        }


def _number_supported(token: str, facts_norm: str, fact_nums: set[str]) -> bool:
    c = _canon_num(token)
    if c in fact_nums:
        return True
    digits = re.sub(r"[^\d.]", "", c)
    if not digits:
        return False
    if re.search(r"[%$a-z]", c):
        return False
    if digits in {"1", "2"} and len(digits) == 1:
        return True
    return bool(re.search(r"(?<!\d)" + re.escape(digits) + r"(?!\d)", facts_norm))


def _has_negation_before(text: str, pos: int, window_words: int = 7) -> bool:
    prefix = DASH_SPACE_RE.sub(" ", text[:pos])
    words = prefix.split()[-window_words:]
    return bool(NEGATION_RE.search(" ".join(words)))


def assess_factuality(
    draft: str,
    facts: Sequence[str],
    forbidden_claims: Sequence[str] = (),
) -> FactualityReport:
    """Assess claims against supplied source facts with explicit evidence quotes."""
    clean_facts = [f.strip() for f in facts if f and f.strip()]
    if not clean_facts:
        findings_nf: list[ClaimFinding] = []
        seen_nf: set[str] = set()
        for sent in split_sentences(draft):
            for m in COMPLIANCE_RE.finditer(sent):
                phrase = m.group(0).strip()
                if phrase.lower() not in seen_nf:
                    seen_nf.add(phrase.lower())
                    findings_nf.append(
                        ClaimFinding(
                            claim=phrase,
                            status="unverifiable",
                            category="compliance",
                            evidence="No source facts supplied to confirm this compliance/certification claim.",
                            recommendation=f"Attach current compliance evidence for '{phrase}' or qualify scope.",
                            confidence="high",
                        )
                    )
        unver_nf = len(findings_nf)
        return FactualityReport(
            score=max(1.0, 3.0 - 0.5 * unver_nf) if unver_nf else 3.0,
            supported_count=0,
            unverifiable_count=unver_nf,
            contradicted_count=0,
            findings=findings_nf,
            facts_provided=False,
            summary=(
                f"No supporting facts supplied; flagged {unver_nf} unverified compliance claim(s) for human check."
                if unver_nf
                else "No supporting facts supplied; factual comparison skipped (cannot confirm truth)."
            ),
        )

    facts_joined = " ".join(clean_facts)
    facts_norm = normalize_text(facts_joined)
    fact_nums = {_canon_num(m.group(0)) for m in METRIC_RE.finditer(facts_joined)}
    fact_nums.update(_canon_num(m.group(0)) for m in UNIT_METRIC_RE.finditer(facts_joined))
    facts_tokens = set(tokenize(facts_joined))

    # Pre-extract structured numeric metrics from facts: list of (idx, fact, unit_fam, base_val, raw, words)
    fact_metrics: list[tuple[int, str, str, float, str, set[str]]] = []
    for idx, f in enumerate(clean_facts, start=1):
        fw = _content_words(f)
        for m in UNIT_METRIC_RE.finditer(f):
            num_s, unit_s = m.group(1), m.group(2)
            fact_metrics.append(
                (idx, f, _unit_family(unit_s), _to_base_value(num_s, unit_s), m.group(0), fw)
            )

    findings: list[ClaimFinding] = []
    seen_keys: set[str] = set()

    def add(finding: ClaimFinding) -> None:
        key = normalize_text(finding.claim)
        if key not in seen_keys:
            if finding.status == "unverifiable":
                for existing in findings:
                    ek = normalize_text(existing.claim)
                    # Deduplicate redundant numeric/phrase substrings only against short specific claims
                    # (never let a full-sentence feature_contradiction swallow unrelated claims like 'zero downtime').
                    if existing.status == "contradicted" and existing.category != "feature_contradiction" and key and key in ek:
                        return
                    if existing.status == "unverifiable" and existing.category != "content_claim" and key and key in ek:
                        return
                    # Also suppress a redundant smaller unverifiable number if a longer unverifiable phrase covers it
                    if existing.status == "unverifiable" and finding.category != "content_claim" and ek and ek in key and len(key) > 50:
                        return
            if finding.status == "contradicted" and finding.category != "feature_contradiction":
                findings[:] = [
                    f for f in findings
                    if not (f.status == "unverifiable" and normalize_text(f.claim) in key)
                ]
            seen_keys.add(key)
            findings.append(finding)

    sentences = split_sentences(draft)

    # 1. Explicit forbidden claims with em-dash-safe negation guard
    for sent in sentences:
        sent_norm = normalize_text(sent)
        for fc in forbidden_claims:
            fc_norm = normalize_text(fc)
            if not fc_norm:
                continue
            pos = sent_norm.find(fc_norm)
            if pos == -1 or _has_negation_before(sent_norm, pos):
                continue
            s_idx, s_quote = _find_best_source(sent, clean_facts)
            add(
                ClaimFinding(
                    claim=fc,
                    status="contradicted",
                    category="forbidden_claim",
                    evidence="Matches an explicitly disallowed claim for the supplied facts.",
                    recommendation=f"Remove or replace '{fc}' with the exact limitation in the source fact.",
                    source_quote=s_quote,
                    source_index=s_idx,
                    confidence="high",
                )
            )

    # 2. Automatic feature polarity contradictions from supplied facts
    for f_idx, fact in enumerate(clean_facts, start=1):
        # 2a. "does not support/include/allow X"
        for m in FACT_NO_SUPPORT_RE.finditer(fact):
            feat_words = _content_words(m.group(1))
            if not feat_words:
                continue
            for sent in sentences:
                s_low = normalize_text(sent)
                # Look for affirmative "support(s)/include(s)/allow(s) ... <feat>"
                am = re.search(r"\b(?:supports?|includes?|allows?|provides?)\b", s_low)
                if not am or _has_negation_before(s_low, am.start()):
                    continue
                after_words = _content_words(s_low[am.start() :])
                shared = feat_words & after_words
                if len(shared) >= min(2, len(feat_words)) and (len(shared) / len(feat_words)) >= 0.6:
                    # Guard against sentence mentioning another negation directly on the feature
                    add(
                        ClaimFinding(
                            claim=sent[:180],
                            status="contradicted",
                            category="feature_contradiction",
                            evidence=(
                                f"Draft affirmatively states support for '{' '.join(sorted(shared))}', "
                                f"conflicting with source fact #{f_idx}."
                            ),
                            recommendation="Correct the statement to match the unsupported capability in the source fact.",
                            source_quote=fact,
                            source_index=f_idx,
                            confidence="high",
                        )
                    )

        # 2b. "X is not supported" -> draft says "supports X" / "with X"
        for m in FACT_NOT_SUPPORTED_RE.finditer(fact):
            feat_words = _content_words(m.group(1))
            if not feat_words:
                continue
            for sent in sentences:
                s_low = normalize_text(sent)
                if _has_negation_before(s_low, len(s_low)):
                    continue
                if len(feat_words & _content_words(s_low)) >= min(2, len(feat_words)):
                    add(
                        ClaimFinding(
                            claim=sent[:180],
                            status="contradicted",
                            category="feature_contradiction",
                            evidence=f"Draft appears to affirm a feature marked 'not supported' in source fact #{f_idx}.",
                            recommendation="Align with the exact limitation in the source fact.",
                            source_quote=fact,
                            source_index=f_idx,
                            confidence="medium",
                        )
                    )

        # 2c. "requires X" -> draft says "without X"
        for m in FACT_REQUIRES_RE.finditer(fact):
            req_words = _content_words(m.group(1))
            if not req_words:
                continue
            for sent in sentences:
                s_low = normalize_text(sent)
                wm = re.search(r"\bwithout\s+([^.;,]+)", s_low)
                if not wm:
                    continue
                without_words = _content_words(wm.group(1))
                # Match root prefix (e.g. "restart" vs "restarting")
                def stem(w: str) -> str:
                    return re.sub(r"(?:ing|ed|s)$", "", w) if len(w) > 4 else w

                req_stems = {stem(w) for w in req_words}
                wo_stems = {stem(w) for w in without_words}
                if req_stems & wo_stems:
                    add(
                        ClaimFinding(
                            claim=wm.group(0).strip()[:160],
                            status="contradicted",
                            category="feature_contradiction",
                            evidence=f"Draft says '{wm.group(0).strip()}', conflicting with requirement in source fact #{f_idx}.",
                            recommendation="State the required step clearly instead of claiming it can be skipped.",
                            source_quote=fact,
                            source_index=f_idx,
                            confidence="high",
                        )
                    )

    # 3. Per-sentence compliance, guarantee, and numerical grounding checks
    for sent in sentences:
        sent_norm = normalize_text(sent)
        s_words = _content_words(sent)

        # 3a. Compliance / certification assertions
        for m in COMPLIANCE_RE.finditer(sent):
            term = m.group(1)
            phrase = m.group(0).strip()
            if term.lower() not in facts_norm:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance",
                        evidence=f"No source fact mentions '{term}' certification or compliance.",
                        recommendation=f"Remove '{phrase}' or attach current compliance documentation.",
                        confidence="high",
                    )
                )
            elif any(w in phrase.lower() for w in ("certified", "compliant")) and not re.search(
                re.escape(term) + r"[^.?!]{0,20}(?:certified|compliant)", facts_joined, re.I
            ):
                s_idx, s_quote = _find_best_source(term, clean_facts)
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance",
                        evidence=f"Source mentions '{term}' but does not confirm certified/compliant status.",
                        recommendation="Qualify the claim to match the exact scope stated in source facts.",
                        source_quote=s_quote,
                        source_index=s_idx,
                        confidence="high",
                    )
                )
            else:
                s_idx, s_quote = _find_best_source(term, clean_facts)
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="compliance",
                        evidence=f"Matches scope in source fact #{s_idx}.",
                        recommendation="Keep as written.",
                        source_quote=s_quote,
                        source_index=s_idx,
                        confidence="high",
                    )
                )

        # 3b. Guarantee / absolute claims (with negation guard)
        for m in GUARANTEE_RE.finditer(sent):
            phrase = m.group(0).strip()
            if _has_negation_before(sent, m.start()):
                continue
            p_norm = normalize_text(phrase)
            if p_norm in facts_norm:
                s_idx, s_quote = _find_best_source(phrase, clean_facts)
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="guarantee",
                        evidence=f"Matches wording in source fact #{s_idx}.",
                        recommendation="Keep as written.",
                        source_quote=s_quote,
                        source_index=s_idx,
                        confidence="high",
                    )
                )
            else:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="guarantee",
                        evidence="Absolute guarantee is not supported by the supplied facts.",
                        recommendation=f"Replace '{phrase}' with the concrete mechanism and its real limit.",
                        confidence="medium",
                    )
                )

        # 3c. Quantitative change claims (often hallucinated benchmarks)
        for m in PERCENT_CHANGE_RE.finditer(sent):
            val = m.group(1)
            if not _number_supported(val, facts_norm, fact_nums):
                add(
                    ClaimFinding(
                        claim=m.group(0).strip(),
                        status="unverifiable",
                        category="number_unit",
                        evidence=f"Quantitative claim '{val}' is absent from supplied facts (unverified, not proven false).",
                        recommendation=f"Remove '{val}' or attach measured benchmark evidence.",
                        confidence="high",
                    )
                )

        # 3d. Automatic numerical contradiction detection (same unit family + shared subject, different value!)
        for m in UNIT_METRIC_RE.finditer(sent):
            raw_draft = m.group(0).strip()
            num_s, unit_s = m.group(1), m.group(2)
            fam = _unit_family(unit_s)
            base_val = _to_base_value(num_s, unit_s)
            if _number_supported(raw_draft, facts_norm, fact_nums):
                s_idx, s_quote = _find_best_source(raw_draft, clean_facts)
                add(
                    ClaimFinding(
                        claim=raw_draft,
                        status="supported",
                        category="number_unit",
                        evidence=f"Exact value '{raw_draft}' matches source fact #{s_idx}.",
                        recommendation="Keep exact value.",
                        source_quote=s_quote,
                        source_index=s_idx,
                        confidence="high",
                    )
                )
                continue
            matched_conflict = None
            for f_idx, f_text, f_fam, f_val, f_raw, f_words in fact_metrics:
                if f_fam != fam or abs(f_val - base_val) < 1e-9:
                    continue
                shared = s_words & f_words
                if len(shared) >= 2:
                    matched_conflict = (f_idx, f_text, f_raw, shared)
                    break
            if matched_conflict is not None:
                f_idx, f_text, f_raw, shared = matched_conflict
                add(
                    ClaimFinding(
                        claim=raw_draft,
                        status="contradicted",
                        category="numerical_contradiction",
                        evidence=(
                            f"Draft states '{raw_draft}', contradicting '{f_raw}' in source fact #{f_idx} "
                            f"(shared context: {', '.join(sorted(shared)[:4])})."
                        ),
                        recommendation=f"Verify and update '{raw_draft}' to '{f_raw}' unless the source fact changed.",
                        source_quote=f_text,
                        source_index=f_idx,
                        confidence="high",
                    )
                )
            else:
                add(
                    ClaimFinding(
                        claim=raw_draft,
                        status="unverifiable",
                        category="number_unit",
                        evidence=f"Value '{raw_draft}' does not appear in supplied facts (unverified, not proven false).",
                        recommendation=f"Confirm '{raw_draft}' against source documentation or remove it.",
                        confidence="high",
                    )
                )

        # 3e. Remaining version/bare numbers not covered by unit regex
        for m in METRIC_RE.finditer(sent):
            raw = m.group(0).strip()
            if re.fullmatch(r"\d", raw):
                continue
            before_ctx = sent[max(0, m.start() - 8) : m.start()]
            if raw in HTTP_STATUS_CODES and (
                re.search(r"\bHTTP\s*$", before_ctx, re.I) or raw == "404"
            ):
                continue
            if _number_supported(raw, facts_norm, fact_nums):
                if re.search(r"[%$a-z.]", raw.lower()) and len(raw) >= 2:
                    s_idx, s_quote = _find_best_source(raw, clean_facts)
                    add(
                        ClaimFinding(
                            claim=raw,
                            status="supported",
                            category="version" if raw.lower().startswith("v") or "." in raw else "number_unit",
                            evidence=f"Exact value '{raw}' matches source fact #{s_idx}.",
                            recommendation="Keep exact value.",
                            source_quote=s_quote,
                            source_index=s_idx,
                            confidence="high",
                        )
                    )
            else:
                add(
                    ClaimFinding(
                        claim=raw,
                        status="unverifiable",
                        category="version" if "." in raw else "number_unit",
                        evidence=f"Value '{raw}' does not appear in supplied facts (unverified, not proven false).",
                        recommendation=f"Verify '{raw}' against source documentation or remove it.",
                        confidence="medium",
                    )
                )

        # 3f. Zero-overlap strong assertion sentence (skip if a specific claim in this sentence is already flagged)
        already_flagged_in_sent = any(
            normalize_text(f.claim) in sent_norm and f.status in {"unverifiable", "contradicted"}
            for f in findings
        )
        stoks = {t for t in tokenize(sent_norm) if len(t) > 3}
        strong_assert = bool(
            re.search(
                r"\b(?:guarantee[ds]?|certifi(?:ed|es)|compliant|benchmark|faster|slower|cheaper|saves?|reduces?|eliminates?|outperforms?|billion|million)\b",
                sent_norm,
            )
        )
        if not already_flagged_in_sent and strong_assert and len(stoks) >= 6 and len(stoks & facts_tokens) == 0:
            add(
                ClaimFinding(
                    claim=sent[:140],
                    status="unverifiable",
                    category="content_claim",
                    evidence="Sentence asserts an ungrounded claim with no key terms matching supplied facts.",
                    recommendation="Confirm this sentence is backed by evidence or delete it.",
                    confidence="low",
                )
            )

    supported = sum(1 for f in findings if f.status == "supported")
    unverifiable = sum(1 for f in findings if f.status == "unverifiable")
    contradicted = sum(1 for f in findings if f.status == "contradicted")

    score = max(1.0, min(5.0, 5.0 - (contradicted * 1.5) - (unverifiable * 0.75)))
    if contradicted == 0 and unverifiable == 0:
        summary = (
            "No mismatches found against supplied facts. "
            "(Deterministic checks cannot prove semantic truth beyond supplied facts.)"
        )
    else:
        parts = []
        if contradicted:
            parts.append(f"{contradicted} contradiction(s) vs. supplied facts")
        if unverifiable:
            parts.append(f"{unverifiable} unverified claim(s) (insufficient evidence)")
        summary = "Flagged " + " and ".join(parts) + "."

    return FactualityReport(
        score=score,
        supported_count=supported,
        unverifiable_count=unverifiable,
        contradicted_count=contradicted,
        findings=findings,
        facts_provided=True,
        summary=summary,
    )
