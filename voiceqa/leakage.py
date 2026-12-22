"""Leakage, copying, and cross-split near-duplicate detection.

Distinguishes legitimate shared technical terminology (approved brand/domain
terms and short factual tokens) from genuine prompt-to-target leakage and
cross-split contamination.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Sequence

TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-'./][a-z0-9]+)*", re.IGNORECASE)
STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
        "if", "in", "into", "is", "it", "its", "of", "on", "or", "over", "so",
        "such", "than", "that", "the", "their", "then", "there", "these", "they",
        "this", "to", "too", "up", "was", "we", "were", "what", "when", "which",
        "while", "with", "you", "your", "not", "no", "can", "will", "should",
    }
)


def normalize_text(text: str) -> str:
    text = text.replace("’", "'").replace("“", '"').replace("”", '"').replace("–", "-")
    return re.sub(r"\s+", " ", text.lower()).strip()


def tokenize(text: str) -> list[str]:
    return [m.group(0).lower() for m in TOKEN_RE.finditer(text.replace("’", "'"))]


def mask_terms(tokens: list[str], allowed_terms: Sequence[str]) -> list[str]:
    """Replace declared technical terms with placeholder tokens so shared
    domain vocabulary does not trigger false-positive leakage flags.
    """
    if not allowed_terms:
        return tokens
    term_seqs = sorted(
        (tokenize(t) for t in allowed_terms if t and t.strip()),
        key=len,
        reverse=True,
    )
    term_seqs = [seq for seq in term_seqs if seq]
    masked: list[str] = []
    i = 0
    n = len(tokens)
    while i < n:
        matched = 0
        for seq in term_seqs:
            k = len(seq)
            if k <= n - i and tokens[i : i + k] == seq:
                matched = k
                break
        if matched:
            masked.append("<TERM>")
            i += matched
        else:
            masked.append(tokens[i])
            i += 1
    return masked


def ngrams(tokens: Sequence[str], k: int) -> list[tuple[str, ...]]:
    if len(tokens) < k or k <= 0:
        return []
    return [tuple(tokens[i : i + k]) for i in range(len(tokens) - k + 1)]


def meaningful_ngrams(tokens: Sequence[str], k: int) -> set[tuple[str, ...]]:
    """Return k-grams that are not exclusively placeholders or stopwords."""
    out: set[tuple[str, ...]] = set()
    for g in ngrams(tokens, k):
        if any(tok != "<TERM>" and tok not in STOPWORDS for tok in g):
            out.add(g)
    return out


def longest_contiguous_match(a: Sequence[str], b: Sequence[str]) -> int:
    """Return length of longest contiguous non-placeholder token run in both."""
    if not a or not b:
        return 0
    positions: dict[str, list[int]] = {}
    for j, tok in enumerate(b):
        if tok == "<TERM>":
            continue
        positions.setdefault(tok, []).append(j)
    best = 0
    for i, tok in enumerate(a):
        if tok == "<TERM>" or tok not in positions:
            continue
        for j in positions[tok]:
            length = 0
            while (
                i + length < len(a)
                and j + length < len(b)
                and a[i + length] == b[j + length]
                and a[i + length] != "<TERM>"
            ):
                length += 1
            if length > best:
                best = length
    return best


def ngram_overlap_ratio(source: str, target: str, k: int = 4, allowed_terms: Sequence[str] = ()) -> float:
    """Fraction of target's meaningful k-grams that appear verbatim in source."""
    s_toks = mask_terms(tokenize(source), allowed_terms)
    t_toks = mask_terms(tokenize(target), allowed_terms)
    s_ng = meaningful_ngrams(s_toks, k)
    t_ng = meaningful_ngrams(t_toks, k)
    if not t_ng:
        return 0.0
    return len(s_ng & t_ng) / len(t_ng)


def jaccard_shingles(a: str, b: str, k: int = 3, allowed_terms: Sequence[str] = ()) -> float:
    sa = meaningful_ngrams(mask_terms(tokenize(a), allowed_terms), k)
    sb = meaningful_ngrams(mask_terms(tokenize(b), allowed_terms), k)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def content_overlap_ratio(a: str, b: str, allowed_terms: Sequence[str] = ()) -> float:
    """Bag-of-content-words overlap ignoring stopwords and declared terms."""
    ta = {t for t in mask_terms(tokenize(a), allowed_terms) if t != "<TERM>" and t not in STOPWORDS}
    tb = {t for t in mask_terms(tokenize(b), allowed_terms) if t != "<TERM>" and t not in STOPWORDS}
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


@dataclass
class LeakageFinding:
    kind: str  # exact_copy | prompt_target_leak | fact_copy | cross_split_dup | doc_group_leak | semantic_near_dup
    severity: str  # error | warning
    ids: list[str]
    score: float
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "severity": self.severity,
            "ids": self.ids,
            "score": round(self.score, 4),
            "detail": self.detail,
        }


@dataclass
class LeakageReport:
    passed: bool
    checked_examples: int
    findings: list[LeakageFinding] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "checked_examples": self.checked_examples,
            "error_count": sum(1 for f in self.findings if f.severity == "error"),
            "warning_count": sum(1 for f in self.findings if f.severity == "warning"),
            "stats": self.stats,
            "findings": [f.to_dict() for f in self.findings],
        }


def check_within_example_leakage(
    example_id: str,
    prompt_text: str,
    response_text: str,
    facts_text: str = "",
    allowed_terms: Sequence[str] = (),
    max_ngram_ratio: float = 0.25,
    max_contiguous_tokens: int = 8,
    max_fact_copy_ratio: float = 0.45,
) -> list[LeakageFinding]:
    """Detect prompt-to-target leakage while allowing shared technical terms."""
    findings: list[LeakageFinding] = []
    norm_resp = normalize_text(response_text)
    norm_prompt = normalize_text(prompt_text)

    if len(norm_resp) >= 25 and norm_resp in norm_prompt:
        findings.append(
            LeakageFinding(
                kind="exact_copy",
                severity="error",
                ids=[example_id],
                score=1.0,
                detail="Target response appears verbatim inside prompt.",
            )
        )
        return findings

    p_toks = mask_terms(tokenize(prompt_text), allowed_terms)
    r_toks = mask_terms(tokenize(response_text), allowed_terms)
    ov4 = ngram_overlap_ratio(prompt_text, response_text, k=4, allowed_terms=allowed_terms)
    lcs = longest_contiguous_match(p_toks, r_toks)
    if ov4 > max_ngram_ratio or lcs >= max_contiguous_tokens:
        findings.append(
            LeakageFinding(
                kind="prompt_target_leak",
                severity="error",
                ids=[example_id],
                score=max(ov4, lcs / max(len(r_toks), 1)),
                detail=(
                    f"Prompt/target overlap too high (4-gram={ov4:.2f}, "
                    f"max_contiguous={lcs} tokens)."
                ),
            )
        )

    if facts_text:
        fov4 = ngram_overlap_ratio(facts_text, response_text, k=4, allowed_terms=allowed_terms)
        f_toks = mask_terms(tokenize(facts_text), allowed_terms)
        flcs = longest_contiguous_match(f_toks, r_toks)
        if fov4 > max_fact_copy_ratio or flcs >= max(max_contiguous_tokens + 4, 12):
            findings.append(
                LeakageFinding(
                    kind="fact_copy",
                    severity="warning",
                    ids=[example_id],
                    score=fov4,
                    detail=(
                        f"Target response closely copies supplied facts "
                        f"(4-gram={fov4:.2f}, max_contiguous={flcs} tokens)."
                    ),
                )
            )
    return findings


def _try_embed(texts: list[str], model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> Any | None:
    """Compute local sentence embeddings if cached locally (never downloads)."""
    try:
        import os

        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer(model_name, local_files_only=True)
        return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    except Exception:
        return None


def audit_dataset_leakage(
    examples: Sequence[dict[str, Any]],
    allowed_terms: Sequence[str] = (),
    max_prompt_target_4gram: float = 0.25,
    max_contiguous_tokens: int = 8,
    max_cross_split_jaccard: float = 0.35,
    semantic_threshold: float = 0.85,
    use_semantic: bool = False,
) -> LeakageReport:
    """Audit both within-example prompt leakage and cross-split contamination."""
    findings: list[LeakageFinding] = []
    prompt_target_scores: list[float] = []

    seen_doc_groups: dict[str, set[str]] = {}
    seen_resp_hashes: dict[str, list[tuple[str, str]]] = {}

    for ex in examples:
        ex_id = str(ex["id"])
        split = str(ex.get("split", "unknown"))
        # Support both new structured schema (`task` + `facts` + `reference_response`)
        # and legacy schema (`prompt` + `response`).
        facts = ex.get("facts") or []
        facts_text = " ".join(facts) if isinstance(facts, list) else str(facts)
        if "prompt" in ex:
            prompt_text = str(ex["prompt"])
        else:
            prompt_text = f"{ex.get('task', '')}\n{facts_text}"
        response_text = str(ex.get("reference_response") or ex.get("response") or "")
        ex_terms = list(allowed_terms) + list(ex.get("terms") or [])

        ov4 = ngram_overlap_ratio(prompt_text, response_text, k=4, allowed_terms=ex_terms)
        prompt_target_scores.append(ov4)
        findings.extend(
            check_within_example_leakage(
                example_id=ex_id,
                prompt_text=prompt_text,
                response_text=response_text,
                facts_text=facts_text,
                allowed_terms=ex_terms,
                max_ngram_ratio=max_prompt_target_4gram,
                max_contiguous_tokens=max_contiguous_tokens,
            )
        )

        # Document-group leakage check across splits
        doc_group = ex.get("doc_group") or ex.get("source_url")
        if doc_group:
            key = normalize_text(str(doc_group))
            seen_doc_groups.setdefault(key, set()).add(split)

        # Exact normalized response hash across examples
        rh = hashlib.sha256(normalize_text(response_text).encode("utf-8")).hexdigest()
        seen_resp_hashes.setdefault(rh, []).append((ex_id, split))

    # Document group spanning >1 split
    for doc_group, splits in seen_doc_groups.items():
        if len(splits) > 1:
            ids = [
                str(ex["id"])
                for ex in examples
                if normalize_text(str(ex.get("doc_group") or ex.get("source_url") or "")) == doc_group
            ]
            findings.append(
                LeakageFinding(
                    kind="doc_group_leak",
                    severity="error",
                    ids=ids,
                    score=1.0,
                    detail=f"Document group '{doc_group}' spans multiple splits: {sorted(splits)}.",
                )
            )

    # Exact duplicate responses
    for items in seen_resp_hashes.values():
        if len(items) > 1:
            splits = {s for _, s in items}
            ids = [i for i, _ in items]
            findings.append(
                LeakageFinding(
                    kind="cross_split_dup" if len(splits) > 1 else "duplicate_response",
                    severity="error",
                    ids=ids,
                    score=1.0,
                    detail=f"Identical normalized responses across {ids} (splits={sorted(splits)}).",
                )
            )

    # Cross-split near-duplicate lexical shingle check
    n = len(examples)
    for i in range(n):
        ei = examples[i]
        si = str(ei.get("split", "unknown"))
        ri = str(ei.get("reference_response") or ei.get("response") or "")
        fi = " ".join(ei.get("facts") or []) if isinstance(ei.get("facts"), list) else str(ei.get("facts") or "")
        ti = f"{ei.get('task', '')} {fi}"
        for j in range(i + 1, n):
            ej = examples[j]
            sj = str(ej.get("split", "unknown"))
            if si == sj:
                continue
            rj = str(ej.get("reference_response") or ej.get("response") or "")
            fj = " ".join(ej.get("facts") or []) if isinstance(ej.get("facts"), list) else str(ej.get("facts") or "")
            tj = f"{ej.get('task', '')} {fj}"
            jac_r = jaccard_shingles(ri, rj, k=3, allowed_terms=allowed_terms)
            jac_t = jaccard_shingles(ti, tj, k=3, allowed_terms=allowed_terms)
            if jac_r >= max_cross_split_jaccard or jac_t >= 0.55:
                findings.append(
                    LeakageFinding(
                        kind="cross_split_dup",
                        severity="error",
                        ids=[str(ei["id"]), str(ej["id"])],
                        score=max(jac_r, jac_t),
                        detail=(
                            f"Cross-split lexical overlap between {ei['id']} ({si}) and "
                            f"{ej['id']} ({sj}): resp_3gram_jaccard={jac_r:.2f}, input_3gram_jaccard={jac_t:.2f}."
                        ),
                    )
                )

    semantic_checked = False
    if use_semantic and n >= 2:
        texts = [
            f"{e.get('task', '')} {' '.join(e.get('facts') or [])} "
            f"{e.get('reference_response') or e.get('response') or ''}"
            for e in examples
        ]
        embs = _try_embed(texts)
        if embs is not None:
            semantic_checked = True
            for i in range(n):
                si = str(examples[i].get("split", "unknown"))
                for j in range(i + 1, n):
                    sj = str(examples[j].get("split", "unknown"))
                    if si == sj:
                        continue
                    sim = float((embs[i] * embs[j]).sum())
                    if sim >= semantic_threshold:
                        findings.append(
                            LeakageFinding(
                                kind="semantic_near_dup",
                                severity="warning" if sim < 0.92 else "error",
                                ids=[str(examples[i]["id"]), str(examples[j]["id"])],
                                score=sim,
                                detail=(
                                    f"High cross-split embedding similarity ({sim:.3f}) "
                                    f"between {examples[i]['id']} ({si}) and {examples[j]['id']} ({sj})."
                                ),
                            )
                        )

    has_error = any(f.severity == "error" for f in findings)
    kind_counts = Counter(f.kind for f in findings)
    stats = {
        "split_counts": dict(Counter(str(e.get("split", "unknown")) for e in examples)),
        "mean_prompt_target_4gram": round(
            sum(prompt_target_scores) / max(len(prompt_target_scores), 1), 4
        ),
        "max_prompt_target_4gram": round(max(prompt_target_scores, default=0.0), 4),
        "semantic_check_ran": semantic_checked,
        "findings_by_kind": dict(kind_counts),
    }
    return LeakageReport(
        passed=not has_error,
        checked_examples=n,
        findings=findings,
        stats=stats,
    )
