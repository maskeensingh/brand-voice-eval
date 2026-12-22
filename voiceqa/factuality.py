"""Factuality assessment distinguishing verified errors from unverifiable claims."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Sequence

from .leakage import normalize_text, tokenize

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

# Numbers with optional units/symbols (e.g., 64 MB, 15%, 180 ms, v2.4.0, $4,000, 99.99%)
METRIC_RE = re.compile(
    r"(?:\$\s?\d[\d,]*(?:\.\d+)?|\bv?\d+\.\d+(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*(?:%|ms|s|sec|seconds?|m|min|minutes?|h|hr|hours?|days?|KB|MB|GB|TB|GHz|MHz|rps|req/s|QPS|x|×)(?![A-Za-z0-9])|\b\d[\d,]*(?:\.\d+)?\b)",
    re.IGNORECASE,
)

# High-risk compliance, SLA, and guarantee assertions
COMPLIANCE_RE = re.compile(
    r"\b(HIPAA|SOC\s?2|FedRAMP|PCI[- ]?DSS|ISO\s?27001|GDPR|CCPA)\s+(?:certified|compliant|ready|approved|audited)?\b",
    re.IGNORECASE,
)
GUARANTEE_RE = re.compile(
    r"\b(zero\s+(?:downtime|data loss|latency|risk|overhead|downsides|errors|cost)|100%\s+(?:uptime|accurate|compliant|secure|delivery|free)|guarantee[ds]?|never\s+(?:fails?|loses?|drops?|expires?)|unlimited\s+(?:scale|cardinality|retention|retries|storage|buffer))\b",
    re.IGNORECASE,
)
PERCENT_CHANGE_RE = re.compile(
    r"\b(?:reduc(?:e[ds]?|ing)|improv(?:e[ds]?|ing)|cut(?:s|ting)?|lower(?:s|ed|ing)?|increas(?:e[ds]?|ing)|faster|slower|cheaper)\b[^.?!]{0,40}\b(\d+(?:\.\d+)?\s*(?:%|x|×))(?![A-Za-z0-9])",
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


@dataclass
class ClaimFinding:
    claim: str
    status: str  # supported | unverifiable | contradicted
    category: str  # number_unit | compliance | guarantee | forbidden_claim | version | content_claim
    evidence: str
    recommendation: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim": self.claim,
            "status": self.status,
            "category": self.category,
            "evidence": self.evidence,
            "recommendation": self.recommendation,
        }


@dataclass
class FactualityReport:
    score: float  # 1.0 - 5.0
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
    # Bare number match inside exact phrase (e.g. "24 hours" -> "24")
    digits = re.sub(r"[^\d.]", "", c)
    if not digits:
        return False
    # If the token carries a unit (%, ms, GB, v2.4.0, $), require exact unit/version match
    if re.search(r"[%$a-z]", c):
        return False
    # Ignore trivial single-digit prose numbers (1, 2) only if not paired with metric change
    if digits in {"1", "2"} and len(digits) == 1:
        return True
    return bool(re.search(r"(?<!\d)" + re.escape(digits) + r"(?!\d)", facts_norm))


def assess_factuality(
    draft: str,
    facts: Sequence[str],
    forbidden_claims: Sequence[str] = (),
) -> FactualityReport:
    """Deterministic fact-grounding checker against supplied source facts.

    Explicitly separates:
    - contradicted: directly violates supplied facts or triggers forbidden claim
    - unverifiable: asserts a specific metric/compliance/guarantee absent from facts
    - supported: grounded in supplied facts
    """
    clean_facts = [f.strip() for f in facts if f and f.strip()]
    if not clean_facts:
        findings_no_facts: list[ClaimFinding] = []
        seen_nf: set[str] = set()
        for sent in split_sentences(draft):
            for m in COMPLIANCE_RE.finditer(sent):
                phrase = m.group(0).strip()
                if phrase.lower() not in seen_nf:
                    seen_nf.add(phrase.lower())
                    findings_no_facts.append(
                        ClaimFinding(
                            claim=phrase,
                            status="unverifiable",
                            category="compliance",
                            evidence="Compliance/certification claim found with no supporting facts supplied.",
                            recommendation=f"Attach current compliance evidence for '{phrase}' or qualify scope.",
                        )
                    )
        unver_nf = len(findings_no_facts)
        return FactualityReport(
            score=max(1.0, 3.0 - 0.5 * unver_nf) if unver_nf else 3.0,
            supported_count=0,
            unverifiable_count=unver_nf,
            contradicted_count=0,
            findings=findings_no_facts,
            facts_provided=False,
            summary=(
                f"No supporting facts supplied; flagged {unver_nf} high-risk compliance claim(s) for review."
                if unver_nf
                else "No supporting facts supplied; factual verification skipped."
            ),
        )

    facts_joined = " ".join(clean_facts)
    facts_norm = normalize_text(facts_joined)
    fact_nums = {_canon_num(m.group(0)) for m in METRIC_RE.finditer(facts_joined)}
    # Also store bare digits for context matching
    facts_tokens = set(tokenize(facts_joined))

    findings: list[ClaimFinding] = []
    seen_keys: set[tuple[str, str]] = set()

    def add(finding: ClaimFinding) -> None:
        key = normalize_text(finding.claim)
        if key not in seen_keys:
            # Skip redundant unverifiable substring if already covered by a contradicted claim
            if finding.status == "unverifiable":
                for existing in findings:
                    if existing.status == "contradicted" and key and key in normalize_text(existing.claim):
                        return
            seen_keys.add(key)
            findings.append(finding)

    # 1. Explicit forbidden claims with negation guard (prevents accusing writers
    #    who correctly state e.g. "does not offer unlimited metrics").
    negation_re = re.compile(
        r"\b(?:not|no|never|cannot|can't|doesn't|does\s+not|do\s+not|don't|isn't|is\s+not|won't|will\s+not|without|lacks?|neither|nor)\b",
        re.IGNORECASE,
    )
    sentences = split_sentences(draft)
    for sent in sentences:
        sent_norm = normalize_text(sent)
        for fc in forbidden_claims:
            fc_norm = normalize_text(fc)
            if not fc_norm:
                continue
            pos = sent_norm.find(fc_norm)
            if pos == -1:
                continue
            prefix_words = sent_norm[:pos].split()[-6:]
            if negation_re.search(" ".join(prefix_words)):
                continue
            add(
                ClaimFinding(
                    claim=fc,
                    status="contradicted",
                    category="forbidden_claim",
                    evidence="Matches explicitly disallowed claim for these source facts.",
                    recommendation=f"Remove or replace '{fc}' with the exact limitation in supplied facts.",
                )
            )

    for sent in sentences:
        sent_norm = normalize_text(sent)

        # 2. Compliance / certification assertions
        for m in COMPLIANCE_RE.finditer(sent):
            term = m.group(1)
            phrase = m.group(0).strip()
            if term.lower() not in facts_norm:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance",
                        evidence=f"'{term}' certification/compliance is not mentioned in supplied facts.",
                        recommendation=f"Remove '{phrase}' unless backed by a current compliance document.",
                    )
                )
            elif any(w in phrase.lower() for w in ("certified", "compliant")) and not re.search(
                re.escape(term) + r"[^.?!]{0,20}(?:certified|compliant)", facts_joined, re.I
            ):
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="unverifiable",
                        category="compliance",
                        evidence=f"Facts mention '{term}' but do not confirm certified/compliant status.",
                        recommendation="State only the exact scope described in supplied facts.",
                    )
                )
            else:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="compliance",
                        evidence=f"'{phrase}' appears in supplied facts.",
                        recommendation="Keep as written.",
                    )
                )

        # 3. Guarantee / absolute claims
        for m in GUARANTEE_RE.finditer(sent):
            phrase = m.group(0).strip()
            p_norm = normalize_text(phrase)
            if p_norm in facts_norm:
                add(
                    ClaimFinding(
                        claim=phrase,
                        status="supported",
                        category="guarantee",
                        evidence="Matches wording in supplied facts.",
                        recommendation="Keep as written.",
                    )
                )
            else:
                # Check if facts explicitly describe the opposite limitation (e.g. drops/loss/delay)
                contradicts = bool(
                    re.search(
                        r"\b(?:cannot|does not|drops?|loss|stalls?|fails?|timeout|latency|delay|downside|tradeoff)\b",
                        facts_norm,
                    )
                )
                status = "contradicted" if contradicts else "unverifiable"
                add(
                    ClaimFinding(
                        claim=phrase,
                        status=status,
                        category="guarantee",
                        evidence=(
                            "Absolute guarantee conflicts with limits stated in supplied facts."
                            if status == "contradicted"
                            else "Absolute guarantee is not supported by supplied facts."
                        ),
                        recommendation=f"Replace '{phrase}' with the concrete mechanism and its real limit.",
                    )
                )

        # 4. Percentage/multiplier performance claims (often hallucinated!)
        for m in PERCENT_CHANGE_RE.finditer(sent):
            val = m.group(1)
            if not _number_supported(val, facts_norm, fact_nums):
                add(
                    ClaimFinding(
                        claim=m.group(0).strip(),
                        status="unverifiable",
                        category="number_unit",
                        evidence=f"Quantitative claim '{val}' is absent from supplied facts.",
                        recommendation=f"Remove '{val}' or supply measured benchmark evidence.",
                    )
                )

        # 5. All numeric/unit/version tokens
        for m in METRIC_RE.finditer(sent):
            raw = m.group(0).strip()
            # Avoid false accusations on standard HTTP status codes cited in prose (e.g. "HTTP 200", "404")
            before_ctx = sent[max(0, m.start() - 8) : m.start()]
            if raw in {"200", "201", "204", "301", "302", "400", "401", "403", "404", "409", "413", "429", "500", "502", "503", "504"} and (
                re.search(r"\bHTTP\s*$", before_ctx, re.I) or raw == "404"
            ):
                continue
            if _number_supported(raw, facts_norm, fact_nums):
                if re.search(r"[%$a-z.]", raw.lower()) and len(raw) >= 2:
                    add(
                        ClaimFinding(
                            claim=raw,
                            status="supported",
                            category="version" if raw.lower().startswith("v") or "." in raw else "number_unit",
                            evidence=f"Value '{raw}' matches supplied facts.",
                            recommendation="Keep exact value.",
                        )
                    )
            else:
                if re.fullmatch(r"\d", raw):
                    continue
                # Avoid flagging qualitative window references if already covered inside larger unit token
                add(
                    ClaimFinding(
                        claim=raw,
                        status="unverifiable",
                        category="version" if "." in raw else "number_unit",
                        evidence=f"Value '{raw}' does not appear in supplied facts.",
                        recommendation=f"Verify '{raw}' against source documentation or remove it.",
                    )
                )

        # 6. Flag sentences that share zero key terms with facts AND make strong factual assertions
        stoks = {t for t in tokenize(sent_norm) if len(t) > 3}
        strong_assert = bool(
            re.search(
                r"\b(?:guarantee[ds]?|certifi(?:ed|es)|compliant|benchmark|faster|slower|cheaper|saves?|reduces?|eliminates?|outperforms?|billion|million)\b",
                sent_norm,
            )
        )
        if strong_assert and len(stoks) >= 6 and len(stoks & facts_tokens) == 0:
            add(
                ClaimFinding(
                    claim=sent[:140],
                    status="unverifiable",
                    category="content_claim",
                    evidence="Sentence asserts an ungrounded claim with no key terms matching supplied facts.",
                    recommendation="Confirm this sentence is grounded in facts or delete filler.",
                )
            )

    supported = sum(1 for f in findings if f.status == "supported")
    unverifiable = sum(1 for f in findings if f.status == "unverifiable")
    contradicted = sum(1 for f in findings if f.status == "contradicted")

    # Conservative scoring: contradictions hit harder than unverifiable details
    score = 5.0 - (contradicted * 1.5) - (unverifiable * 0.75)
    score = max(1.0, min(5.0, score))

    if contradicted == 0 and unverifiable == 0:
        summary = "All checked numbers, versions, and high-risk claims match supplied facts."
    else:
        parts = []
        if contradicted:
            parts.append(f"{contradicted} contradicted/disallowed claim(s)")
        if unverifiable:
            parts.append(f"{unverifiable} unverifiable claim(s)")
        summary = "Flagged " + " and ".join(parts) + " against supplied facts."

    return FactualityReport(
        score=score,
        supported_count=supported,
        unverifiable_count=unverifiable,
        contradicted_count=contradicted,
        findings=findings,
        facts_provided=True,
        summary=summary,
    )
