"""Command-line interface for Brand Voice QA & Enforcement.

Designed for local engineering workflows and GitHub Actions PR gates.
By default, CI exits non-zero ONLY on high-confidence deterministic errors
(e.g., prohibited marketing terms, verified factual contradictions), never
on low-confidence subjective judge scores.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from .config import load_brand
from .dataset import load_examples_any, validate_dataset, write_manifest
from .evaluator import evaluate_draft
from .leakage import audit_dataset_leakage


def extract_markdown_sections(text: str) -> list[tuple[int, str, str]]:
    """Split Markdown docs/changelogs into prose sections (skipping fenced code blocks)."""
    # Strip fenced code blocks while preserving line offsets
    lines = text.splitlines()
    sections: list[tuple[int, str, str]] = []
    heading = "Document"
    buf: list[str] = []
    start_line = 1
    in_code = False

    def flush() -> None:
        prose = "\n".join(buf).strip()
        # Keep only sections with substantive prose (ignore bare heading lists)
        prose_clean = re.sub(r"`[^`]+`", lambda m: m.group(0)[1:-1], prose)
        if len(prose_clean.split()) >= 15:
            sections.append((start_line, heading, prose_clean))

    for idx, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("#"):
            flush()
            buf = []
            heading = line.lstrip("#").strip() or "Section"
            start_line = idx
        elif line.strip().startswith(("-", "*")) and len(line.strip()) < 2:
            continue
        else:
            if not buf and line.strip():
                start_line = idx
            buf.append(line)
    flush()
    return sections


def lint_markdown_files(
    brand_slug: str,
    paths: list[Path],
    facts: list[str] | None = None,
    strict_warnings: bool = False,
) -> dict[str, Any]:
    brand = load_brand(brand_slug)
    facts_list = facts or []
    file_reports: list[dict[str, Any]] = []
    blocking_count = 0
    warning_count = 0

    for p in paths:
        content = p.read_text(encoding="utf-8")
        sections = extract_markdown_sections(content)
        sec_results: list[dict[str, Any]] = []
        for line_no, heading, prose in sections:
            res = evaluate_draft(
                brand=brand,
                draft=prose,
                facts=facts_list,
                include_rewrite=False,
            )
            high_errors = [
                v for v in res["violations"] if v["severity"] == "error" and v["confidence"] == "high"
            ]
            # Suppress low-confidence missing_tradeoff noise on short factual reference/changelog sections
            is_ref_section = bool(
                re.search(r"\b(?:changelog|changes|release|guide|queue|breaking|dead-letter|v\d+\.\d+)\b", heading, re.I)
            )
            low_or_warn = [
                v
                for v in res["violations"]
                if not (v["severity"] == "error" and v["confidence"] == "high")
                and not (v["rule_id"] == "missing_tradeoff" and is_ref_section)
            ]
            blocking_count += len(high_errors)
            warning_count += len(low_or_warn)
            sec_results.append(
                {
                    "line": line_no,
                    "heading": heading,
                    "overall_score": res["overall_score"],
                    "voice_score": res["voice_score"],
                    "factuality_score": res["factuality_score"],
                    "blocking_errors": high_errors,
                    "warnings": low_or_warn,
                }
            )
        file_reports.append({"file": str(p), "sections": sec_results})

    should_fail = blocking_count > 0 or (strict_warnings and warning_count > 0)
    return {
        "brand": brand.config.slug,
        "brand_version": brand.config.version,
        "files_checked": len(paths),
        "blocking_errors": blocking_count,
        "warnings": warning_count,
        "block_policy": (
            "strict (errors + warnings)"
            if strict_warnings
            else "high-confidence deterministic errors only (never low-confidence subjective judge)"
        ),
        "passed": not should_fail,
        "files": file_reports,
    }


def _emit_github_annotations(report: dict[str, Any]) -> None:
    for f in report["files"]:
        path = f["file"]
        for sec in f["sections"]:
            line = sec["line"]
            for err in sec["blocking_errors"]:
                print(f"::error file={path},line={line},title={err['rule_id']}::{err['message']}")
            for warn in sec["warnings"]:
                print(f"::warning file={path},line={line},title={warn['rule_id']}::{warn['message']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="voiceqa", description="Brand Voice QA & Enforcement CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_lint = sub.add_parser("lint", help="Lint Markdown docs or changelogs against a brand config.")
    p_lint.add_argument("files", nargs="+", help="Markdown files to check.")
    p_lint.add_argument("--brand", default="meridian-cloud")
    p_lint.add_argument("--facts-file", default=None, help="Optional text/markdown file of supporting facts.")
    p_lint.add_argument("--format", choices=["text", "json", "github"], default="text")
    p_lint.add_argument("--strict-warnings", action="store_true")

    p_ds = sub.add_parser("validate-dataset", help="Validate dataset schema, provenance, quality, and leakage.")
    p_ds.add_argument("--brand", default="meridian-cloud")
    p_ds.add_argument("--semantic", action="store_true")
    p_ds.add_argument("--write-manifest", action="store_true")

    p_leak = sub.add_parser("check-leakage", help="Run leakage audit on any JSON/JSONL dataset file.")
    p_leak.add_argument("path")
    p_leak.add_argument("--brand", default=None)
    p_leak.add_argument("--semantic", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Run fair 3-way MLX benchmark.")
    p_bench.add_argument("--brand", default="meridian-cloud")
    p_bench.add_argument("--adapter", default=None)
    p_bench.add_argument("--output-dir", default="eval/benchmarks/meridian-cloud-latest")
    p_bench.add_argument("--split", default="heldout")
    p_bench.add_argument("--max-tokens", type=int, default=200)
    p_bench.add_argument("--no-judge", action="store_true")

    p_serve = sub.add_parser("serve", help="Run local FastAPI backend + dashboard.")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)

    if args.command == "lint":
        paths = [Path(f) for f in args.files]
        missing = [str(p) for p in paths if not p.exists()]
        if missing:
            print(f"Missing files: {missing}", file=sys.stderr)
            return 2
        facts: list[str] = []
        if args.facts_file:
            raw = Path(args.facts_file).read_text(encoding="utf-8")
            facts = [ln.lstrip("-* ").strip() for ln in raw.splitlines() if ln.strip()]
        report = lint_markdown_files(
            brand_slug=args.brand,
            paths=paths,
            facts=facts,
            strict_warnings=args.strict_warnings,
        )
        if args.format == "json":
            print(json.dumps(report, indent=2))
        elif args.format == "github":
            _emit_github_annotations(report)
            print(
                f"Checked {report['files_checked']} file(s): "
                f"{report['blocking_errors']} blocking error(s), {report['warnings']} warning(s)."
            )
        else:
            print(
                f"Brand Voice QA ({report['brand']} v{report['brand_version']}) — "
                f"{report['files_checked']} file(s), "
                f"{report['blocking_errors']} error(s), {report['warnings']} warning(s)"
            )
            for f in report["files"]:
                print(f"\nFile: {f['file']}")
                for sec in f["sections"]:
                    print(
                        f"  [{sec['line']}] {sec['heading']} — "
                        f"overall={sec['overall_score']:.2f} fact={sec['factuality_score']:.2f}"
                    )
                    for e in sec["blocking_errors"]:
                        print(f"    ERROR [{e['rule_id']}] {e['message']}")
                    for w in sec["warnings"]:
                        print(f"    WARN  [{w['rule_id']}] ({w['confidence']} conf) {w['message']}")
        return 0 if report["passed"] else 1

    if args.command == "validate-dataset":
        brand = load_brand(args.brand)
        if not brand.config.dataset_file:
            print(f"Brand '{args.brand}' has no dataset configured.", file=sys.stderr)
            return 2
        ds_path = brand.brand_dir / brand.config.dataset_file
        report = validate_dataset(
            ds_path,
            allowed_terms=brand.config.approved_terms,
            prohibited_terms=brand.config.prohibited_terms,
            use_semantic=args.semantic,
        )
        if args.write_manifest:
            write_manifest(ds_path, report)
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1

    if args.command == "check-leakage":
        rows = load_examples_any(Path(args.path))
        terms = load_brand(args.brand).config.approved_terms if args.brand else []
        rep = audit_dataset_leakage(rows, allowed_terms=terms, use_semantic=args.semantic)
        print(json.dumps(rep.to_dict(), indent=2))
        return 0 if rep.passed else 1

    if args.command == "benchmark":
        from .benchmark import run_benchmark
        from .providers import MLXProvider

        brand = load_brand(args.brand)
        result = run_benchmark(
            brand=brand,
            provider_factory=lambda adp: MLXProvider(adapter_path=adp),
            output_dir=Path(args.output_dir),
            adapter_path=args.adapter,
            split=args.split,
            max_tokens=args.max_tokens,
            temperature=0.0,
            seed=42,
            run_judge=not args.no_judge,
        )
        print(json.dumps(result["summaries"], indent=2))
        return 0

    if args.command == "serve":
        import uvicorn

        uvicorn.run("voiceqa.api:app", host=args.host, port=args.port, reload=False)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
