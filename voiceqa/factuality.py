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
    r"\b(HIPAA|SOC\s?2(?:\s+Type\s+(?:I|II|1|2))?|FedRAMP|PCI[- ]?DSS|ISO\s?27001|GDPR|CCPA)(?:\s+(?:certified|certification|compliant|compliance|ready|approved|audited|attestation))?\b",
    re.IGNORECASE,
)
STRONG_COMPLIANCE_RE = re.compile(
    r"\b(?:certified|certification|compliant|compliance|audited|attestation|approved)\b",
    re.IGNORECASE,
)
WEAK_COMPLIANCE_RE = re.compile(
    r"\b(?:ready|in\s+progress|planned|roadmap|working\s+toward|pursuing|exploring)\b",
    re.IGNORECASE,
)
CONDITIONAL_SCOPE_RE = re.compile(
    r"\b(?:only\s+(?:on|for|in)|enterprise\s+only|except|excluding|not\s+on\s+(?:the\s+)?(?:standard|free|self[- ]serve|hobby)|add[- ]on|custom\s+plan)\b",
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
    r"\b(?:not|no|never|cannot|can't|doesn't|does\s+not|do\s+not|don't|isn't|is\s+not|aren't|are\s+not|won't|will\s+not|without|lacks?|lacked|neither|nor|deny|denies)\b",
    re.IGNORECASE,
)
NEGATIVE_LEXICAL_RE = re.compile(
    r"\b(?:un(?:certified|verified|compliant|approved|audited)|non[- ]compliant|lacks?|lacked|missing|absent|fails?\s+to|no\s+longer|not\s+yet)\b",
    re.IGNORECASE,
)
RANGE_METRIC_RE = re.compile(
    r"\b(\d[\d,]*(?:\.\d+)?)\s*(?:[-–—]|to)\s*(\d[\d,]*(?:\.\d+)?)\s*(%|ms|s|sec|seconds?|min|minutes?|h|hr|hours?|days?|KB|MB|GB|TB|rps|req/s|QPS)\b",
    re.IGNORECASE,
)
VERSION_RE = re.compile(r"\bv?(\d+\.\d+(?:\.\d+)?)\b", re.IGNORECASE)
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


def _stem_word(word: str) -> str:
    w = word.lower()
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ing") and len(w) > 5:
        return w[:-3]
    if w.endswith("ed") and len(w) > 4:
        return w[:-2]
    if w.endswith("es") and len(w) > 4 and not w.endswith(("ses", "xes", "zes")):
        return w[:-1]
    if w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        return w[:-1]
    return w


def _content_words(text: str) -> set[str]:
    return {_stem_word(t) for t in tokenize(text) if t not in STOPWORDS and len(t) > 2}


def _find_best_source(
    claim_text: str,
    facts: Sequence[str],
    *,
    min_overlap: int = 1,
    must_contain_raw: str | None = None,
) -> tuple[int | None, str]:
    c_words = _content_words(claim_text)
    if not c_words or not facts:
        return (None, "")
    target_canon = _canon_num(must_contain_raw) if must_contain_raw else None
    best_idx: int | None = None
    best_ov = 0
    for idx, f in enumerate(facts, start=1):
        if target_canon is not None:
            f_nums = {_canon_num(m.group(0)) for m in METRIC_RE.finditer(f)}
            f_nums.update(_canon_num(m.group(0)) for m in UNIT_METRIC_RE.finditer(f))
            if target_canon not in f_nums and target_canon not in normalize_text(f).replace(" ", ""):
                continue
        ov = len(c_words & _content_words(f))
        if ov > best_ov:
            best_ov = ov
            best_idx = idx
    if best_idx is None or best_ov < min_overlap:
        return (None, "")
    return (best_idx, facts[best_idx - 1])


def _find_forbidden_source(forbidden_claim: str, facts: Sequence[str]) -> tuple[int | None, str]:
    """Attach source evidence to a policy violation ONLY if the forbidden claim itself matches."""
    fc_norm = normalize_text(forbidden_claim)
    fc_words = _content_words(forbidden_claim)
    if not fc_norm or not facts:
        return (None, "")
    # Direct mention of the disallowed phrase inside a source fact
    for idx, f in enumerate(facts, start=1):
        if fc_norm in normalize_text(f):
            return (idx, f)
    # Otherwise require >= 2 shared meaningful words from the disallowed claim itself (never the whole sentence!)
    if len(fc_words) < 2:
        return (None, "")
    best_idx: int | None = None
    best_ov = 0
    for idx, f in enumerate(facts, start=1):
        ov = len(fc_words & _content_words(f))
        if ov > best_ov:
            best_ov = ov
            best_idx = idx
    if best_idx is None or best_ov < 2:
        return (None, "")
    return (best_idx, facts[best_idx - 1])


def _span_polarity(text: str, start: int, end: int) -> tuple[int, bool]:
    """Return (polarity, is_ambiguous) for a span at [start:end].

    polarity = +1 (affirmative), -1 (negated). Handles single and double negation.
    """
    prefix_raw = DASH_SPACE_RE.sub(" ", text[:start])
    # Restrict to the current local clause so an earlier clause's negation doesn't bleed across commas/conjunctions
    clause = re.split(r"[.;:,!?]|\b(?:but|however|while|although|whereas|and\s+is|yet)\b", prefix_raw, flags=re.I)[-1]
    pre_words = clause.split()[-8:]
    pre_text = " ".join(pre_words)
    post_text = DASH_SPACE_RE.sub(" ", text[end : end + 36])
    # Only count standalone negations right around the target phrase
    neg_hits = re.findall(
        r"\b(?:does\s+not|do\s+not|is\s+not|are\s+not|will\s+not|not|no|never|cannot|can't|doesn't|don't|isn't|aren't|won't|without|neither|nor|deny|denies)\b",
        pre_text,
        re.IGNORECASE,
    )
    lex_hits = re.findall(
        r"\b(?:uncertified|unverified|unapproved|unaudited|non[- ]compliant|lacks?|lacked|missing|absent|fails?\s+to)\b",
        pre_text + " " + post_text[:28],
        re.IGNORECASE,
    )
    # Also catch trailing "is not ..." / "not supported" / "not compliant" directly inside phrase or just after
    span_text = text[start:end]
    span_neg = re.findall(r"\b(?:uncertified|non[- ]compliant|unaudited|unapproved)\b", span_text, re.I)
    total_neg = len(neg_hits) + len(lex_hits) + len(span_neg)
    if total_neg == 0:
        return (1, False)
    if total_neg % 2 == 1:
        return (-1, False)
    # Even count (>=2) = double negation (positive, mark mildly ambiguous if >2)
    return (1, total_neg > 2)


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
        if self.category == "forbidden_claim":
            return "Policy Violation"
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

    # Pre-extract structured numeric metrics, ranges, and product versions from facts
    fact_metrics: list[tuple[int, str, str, float, str, set[str]]] = []
    fact_ranges: list[tuple[int, str, str, float, float, str, set[str]]] = []
    fact_versions: list[tuple[int, str, str, str, set[str]]] = []
    for idx, f in enumerate(clean_facts, start=1):
        fw = _content_words(f)
        for rm in RANGE_METRIC_RE.finditer(f):
            lo_s, hi_s, unit_s = rm.group(1), rm.group(2), rm.group(3)
            lo_v, hi_v = _to_base_value(lo_s, unit_s), _to_base_value(hi_s, unit_s)
            if lo_v > hi_v:
                lo_v, hi_v = hi_v, lo_v
            fact_ranges.append((idx, f, _unit_family(unit_s), lo_v, hi_v, rm.group(0), fw))
        for m in UNIT_METRIC_RE.finditer(f):
            # Skip numbers that are inside an explicit range match
            if any(rm.start() <= m.start() and m.end() <= rm.end() for rm in RANGE_METRIC_RE.finditer(f)):
                continue
            num_s, unit_s = m.group(1), m.group(2)
            fact_metrics.append(
                (idx, f, _unit_family(unit_s), _to_base_value(num_s, unit_s), m.group(0), fw)
            )
        for vm in VERSION_RE.finditer(f):
            raw_v = vm.group(0)
            # Only treat dotted versions with >=2 segments as product versions (skip bare decimals followed by unit)
            after_v = f[vm.end() : vm.end() + 4].lstrip()
            if re.match(r"^(?:%|ms|s|sec|min|h|hr|KB|MB|GB|TB|x|×)\b", after_v, re.I):
                continue
            fact_versions.append((idx, f, vm.group(1), raw_v, fw))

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

    # 1. Explicit forbidden claims (Policy Violation) — NEVER attach unrelated source facts!
    for sent in sentences:
        sent_norm = normalize_text(sent)
        for fc in forbidden_claims:
            fc_norm = normalize_text(fc)
            if not fc_norm:
                continue
            pos = sent_norm.find(fc_norm)
            if pos == -1 or _has_negation_before(sent_norm, pos):
                continue
            s_idx, s_quote = _find_forbidden_source(fc, clean_facts)
            ev = (
                f"Policy violation: '{fc}' is explicitly disallowed by brand/review rules"
                + (f" (matches source fact #{s_idx})." if s_idx is not None else " (no matching source fact cited).")
            )
            add(
                ClaimFinding(
                    claim=fc,
                    status="contradicted",
                    category="forbidden_claim",
                    evidence=ev,
                    recommendation=f"Remove or replace '{fc}' with approved wording matching the source facts.",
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

        # 3a. Compliance / certification assertions (polarity, double negation, scope, conflicts!)
        for m in COMPLIANCE_RE.finditer(sent):
            term = m.group(1)
            phrase = m.group(0).strip()
            term_re = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
            # Consider ONLY facts that actually mention this compliance term
            matching_facts: list[tuple[int, str, int, bool, bool, bool]] = []
            # Tuple: (fact_idx, fact_text, polarity, is_strong, is_weak, is_conditional)
            for f_idx, f_text in enumerate(clean_facts, start=1):
                for fm in COMPLIANCE_RE.finditer(f_text):
                    if normalize_text(fm.group(1)).split()[0] != normalize_text(term).split()[0]:
                        continue
                    f_pol, f_amb = _span_polarity(f_text, fm.start(), fm.end())
                    if f_amb:
                        f_pol = 0
                    f_span_window = f_text[max(0, fm.start() - 12) : min(len(f_text), fm.end() + 28)]
                    f_strong = bool(STRONG_COMPLIANCE_RE.search(f_span_window))
                    f_weak = bool(WEAK_COMPLIANCE_RE.search(f_span_window)) and not f_strong
                    f_cond = bool(CONDITIONAL_SCOPE_RE.search(f_text))
                    matching_facts.append((f_idx, f_text, f_pol, f_strong, f_weak, f_cond))
                    break

            if not matching_facts:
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
                continue

            d_pol, d_amb = _span_polarity(sent, m.start(), m.end())
            d_strong = bool(STRONG_COMPLIANCE_RE.search(phrase))
            d_cond = bool(CONDITIONAL_SCOPE_RE.search(sent))
            pos_facts = [mf for mf in matching_facts if mf[2] == 1]
            neg_facts = [mf for mf in matching_facts if mf[2] == -1]
            amb_facts = [mf for mf in matching_facts if mf[2] == 0]

            # Conflicting reference facts (one affirms, one negates the same compliance standard!)
            if (pos_facts and neg_facts) or d_amb or amb_facts:
                refs = ", ".join(f"#{mf[0]}" for mf in matching_facts[:3])
                first = matching_facts[0]
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance_conflict",
                        evidence=f"Conflicting or ambiguous source evidence for '{term}' across fact(s) {refs}. Preferring Unverified over false Support.",
                        recommendation=f"Reconcile conflicting reference facts ({refs}) before claiming '{phrase}'.",
                        source_quote=first[1],
                        source_index=first[0],
                        confidence="high",
                    )
                )
                continue

            # Draft affirms (+1) while source fact negates (-1) -> CONTRADICTED!
            if d_pol == 1 and neg_facts:
                nf = neg_facts[0]
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="contradicted",
                        category="compliance_contradiction",
                        evidence=f"Draft claims '{phrase}', directly contradicting negative statement in source fact #{nf[0]}.",
                        recommendation=f"Remove or qualify '{phrase}' to match source fact #{nf[0]}.",
                        source_quote=nf[1],
                        source_index=nf[0],
                        confidence="high",
                    )
                )
                continue

            # Draft accurately states negation (-1) matching negative source fact (-1) -> SUPPORTED!
            if d_pol == -1 and neg_facts:
                nf = neg_facts[0]
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="compliance",
                        evidence=f"Negative statement aligns with source fact #{nf[0]}.",
                        recommendation="Keep as written.",
                        source_quote=nf[1],
                        source_index=nf[0],
                        confidence="high",
                    )
                )
                continue

            # Draft denies (-1) while source fact affirms (+1) -> CONTRADICTED (unless tier-conditional caveat)
            if d_pol == -1 and pos_facts:
                pf = pos_facts[0]
                if pf[5] and d_cond:
                    add(
                        ClaimFinding(
                            claim=phrase,
                            status="supported",
                            category="compliance",
                            evidence=f"Scoped exclusion aligns with conditional fact #{pf[0]}.",
                            recommendation="Keep exact scope qualifier.",
                            source_quote=pf[1],
                            source_index=pf[0],
                            confidence="medium",
                        )
                    )
                else:
                    add(
                        ClaimFinding(
                            claim=phrase,
                            status="contradicted",
                            category="compliance_contradiction",
                            evidence=f"Draft negates '{term}', conflicting with affirmative source fact #{pf[0]}.",
                            recommendation=f"Verify '{term}' status against source fact #{pf[0]}.",
                            source_quote=pf[1],
                            source_index=pf[0],
                            confidence="medium",
                        )
                    )
                continue

            # Positive draft (+1) vs positive source fact (+1): verify tier/strength match!
            pf = pos_facts[0]
            if d_strong and not pf[3]:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance",
                        evidence=f"Source fact #{pf[0]} mentions '{term}' but does not confirm certified/compliant status.",
                        recommendation="Qualify the claim to match the exact scope stated in source facts.",
                        source_quote=pf[1],
                        source_index=pf[0],
                        confidence="high",
                    )
                )
            elif pf[5] and not d_cond:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance_partial",
                        evidence=f"Source fact #{pf[0]} restricts '{term}' to a specific plan/scope omitted from the draft.",
                        recommendation="Add the exact plan/tier condition from the source fact.",
                        source_quote=pf[1],
                        source_index=pf[0],
                        confidence="high",
                    )
                )
            else:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="compliance",
                        evidence=f"Matches scope in source fact #{pf[0]}.",
                        recommendation="Keep as written.",
                        source_quote=pf[1],
                        source_index=pf[0],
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

        # 3d. Automatic numerical & range contradiction detection (same unit family + stemmed shared subject!)
        draft_ranges = list(RANGE_METRIC_RE.finditer(sent))
        for m in UNIT_METRIC_RE.finditer(sent):
            if any(rm.start() <= m.start() and m.end() <= rm.end() for rm in draft_ranges):
                continue
            raw_draft = m.group(0).strip()
            num_s, unit_s = m.group(1), m.group(2)
            fam = _unit_family(unit_s)
            base_val = _to_base_value(num_s, unit_s)

            # Check conflicting source facts on same unit family + shared subject across DISTINCT facts only!
            # (Never flag a single range/transition fact like "from 4s to 1.5s" or "7 days standard and 30 days archive"!)
            related_facts = [
                fm for fm in fact_metrics
                if fm[2] == fam and len(s_words & fm[5]) >= 2
            ]
            distinct_fact_ids = {fm[0] for fm in related_facts}
            distinct_vals = {round(fm[3], 6) for fm in related_facts}
            has_real_conflict = False
            if len(distinct_fact_ids) >= 2 and len(distinct_vals) >= 2:
                # Confirm at least two distinct facts strongly describe the same subject without opposite tier labels
                tier_markers = {"starter", "pro", "enterprise", "free", "hobby", "standard", "archive", "warm", "cold", "hot"}
                for i in range(len(related_facts)):
                    for j in range(i + 1, len(related_facts)):
                        a, b = related_facts[i], related_facts[j]
                        if a[0] == b[0] or abs(a[3] - b[3]) < 1e-9:
                            continue
                        if len(a[5] & b[5]) >= 2 and not ((a[5] ^ b[5]) & tier_markers):
                            has_real_conflict = True
                            break
                    if has_real_conflict:
                        break
            if has_real_conflict:
                refs = ", ".join(f"#{fid}" for fid in sorted(distinct_fact_ids)[:3])
                add(
                    ClaimFinding(
                        claim=raw_draft,
                        status="unverifiable",
                        category="conflicting_facts",
                        evidence=f"Conflicting reference values for '{fam}' across source facts {refs}. Preferring Unverified over guessing.",
                        recommendation=f"Resolve conflicting facts ({refs}) before verifying '{raw_draft}'.",
                        source_quote=related_facts[0][1],
                        source_index=related_facts[0][0],
                        confidence="high",
                    )
                )
                continue

            # Check exact value support (cite ONLY a fact that actually contains this number!)
            if _number_supported(raw_draft, facts_norm, fact_nums):
                s_idx, s_quote = _find_best_source(sent, clean_facts, min_overlap=1, must_contain_raw=raw_draft)
                if s_idx is not None:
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

            # Check against explicit numerical ranges in source facts
            range_hit = None
            for f_idx, f_text, f_fam, lo_v, hi_v, f_raw, f_words in fact_ranges:
                if f_fam != fam or len(s_words & f_words) < 2:
                    continue
                range_hit = (f_idx, f_text, lo_v, hi_v, f_raw)
                break
            if range_hit is not None:
                f_idx, f_text, lo_v, hi_v, f_raw = range_hit
                if lo_v - 1e-9 <= base_val <= hi_v + 1e-9:
                    add(
                        ClaimFinding(
                            claim=raw_draft,
                            status="supported",
                            category="number_unit",
                            evidence=f"Value '{raw_draft}' falls within range '{f_raw}' in source fact #{f_idx}.",
                            recommendation="Keep exact value or cite range bounds.",
                            source_quote=f_text,
                            source_index=f_idx,
                            confidence="high",
                        )
                    )
                else:
                    add(
                        ClaimFinding(
                            claim=raw_draft,
                            status="contradicted",
                            category="numerical_contradiction",
                            evidence=f"Draft states '{raw_draft}', outside range '{f_raw}' in source fact #{f_idx}.",
                            recommendation=f"Update '{raw_draft}' to stay within '{f_raw}' unless the spec changed.",
                            source_quote=f_text,
                            source_index=f_idx,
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

        # 3e. Remaining version/bare numbers (including product version contradictions!)
        sent_versions = [
            vm for vm in VERSION_RE.finditer(sent)
            if not re.match(r"^(?:%|ms|s|sec|min|h|hr|KB|MB|GB|TB|x|×)\b", sent[vm.end() : vm.end() + 4].lstrip(), re.I)
        ]
        multi_ver_in_sent = len({vm.group(1) for vm in sent_versions}) >= 2
        for m in METRIC_RE.finditer(sent):
            raw = m.group(0).strip()
            if re.fullmatch(r"\d", raw):
                continue
            if any(rm.start() <= m.start() and m.end() <= rm.end() for rm in draft_ranges):
                continue
            before_ctx = sent[max(0, m.start() - 8) : m.start()]
            if raw in HTTP_STATUS_CODES and (
                re.search(r"\bHTTP\s*$", before_ctx, re.I) or raw == "404"
            ):
                continue
            if _number_supported(raw, facts_norm, fact_nums):
                if re.search(r"[%$a-z.]", raw.lower()) and len(raw) >= 2:
                    s_idx, s_quote = _find_best_source(sent, clean_facts, min_overlap=1, must_contain_raw=raw)
                    if s_idx is not None:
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
                # Check dotted product-version mismatch (only when sentence talks about a single version, not "from v2.5 to v2.6")
                vm = re.fullmatch(r"v?(\d+\.\d+(?:\.\d+)?)", raw, re.I)
                matched_ver_conflict = None
                if vm and not multi_ver_in_sent:
                    d_ver = vm.group(1)
                    d_major = d_ver.split(".")[0]
                    for f_idx, f_text, f_ver, f_raw, f_words in fact_versions:
                        if f_ver != d_ver and f_ver.split(".")[0] == d_major and len(s_words & f_words) >= 2:
                            matched_ver_conflict = (f_idx, f_text, f_raw)
                            break
                if matched_ver_conflict is not None:
                    f_idx, f_text, f_raw = matched_ver_conflict
                    add(
                        ClaimFinding(
                            claim=raw,
                            status="unverifiable",
                            category="version_mismatch",
                            evidence=(
                                f"Draft cites version '{raw}', while source fact #{f_idx} cites '{f_raw}' "
                                f"for related context (unverified — confirm whether this is a new release or typo)."
                            ),
                            recommendation=f"Verify version '{raw}' against '{f_raw}' in source fact #{f_idx}.",
                            source_quote=f_text,
                            source_index=f_idx,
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
