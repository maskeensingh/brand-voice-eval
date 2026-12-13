#!/usr/bin/env python3
"""
Brand Voice Evaluation Harness - Heuristic Version
Scores model outputs against Fly.io rubric using deterministic heuristics.
No LLM judge needed - runs completely offline on Mac M3 Pro.
"""

import json
import yaml
import sys
import argparse
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

console = Console()

@dataclass
class RubricCriterion:
    id: str
    name: str
    weight: float
    description: str
    levels: Dict[int, str]

@dataclass
class EvalCase:
    id: str
    input: str
    expected_output: str
    metadata: Dict[str, Any]

@dataclass
class ScoreResult:
    case_id: str
    criterion_scores: Dict[str, int]
    weighted_score: float
    judge_reasoning: Dict[str, str]

# Fly.io terminology (from golden set metadata)
FLY_TERMINOLOGY = {
    "flyctl", "fly.toml", "fly.io", "machines", "apps", "volumes",
    "secrets", "regions", "scale", "deploy", "logs", "ssh", "console",
    "dockerfile", "buildpacks", "nomad", "wireguard", "private network",
    "anycast", "edge", "global", "clone", "fork", "scale-to-zero",
    "autostart", "autostop", "restart", "rolling", "blue-green",
    "canary", "health check", "tcp", "http", "tls", "certificate",
    "hostname", "custom domain", "cert", "ipv6", "ipv4", "anycast ip",
    "internal", "public", "service", "process", "vm", "cpu", "memory",
    "disk", "gpu", "nvidia", "a100", "h100", "l40s", "t4", "v100",
    "spot", "preemptible", "interruptible", "reserved", "on-demand",
    "pricing", "billing", "usage", "metrics", "monitoring", "alerting",
    "prometheus", "grafana", "loki", "tempo", "pyroscope", "vector",
    "api", "graphql", "rest", "cli", "dashboard", "organization",
    "team", "member", "role", "permission", "token", "auth", "sso",
    "saml", "oidc", "github", "gitlab", "bitbucket", "ci", "cd",
    "github actions", "gitlab ci", "circleci", "build", "pipeline",
    "artifact", "registry", "image", "layer", "cache", "buildkit",
    "multi-arch", "arm64", "amd64", "platform", "architecture"
}

FLUFF_PATTERNS = [
    r"\b(in today's world|in the modern era|nowadays|currently)\b",
    r"\b(crucial|critical|essential|vital|imperative|paramount)\b",
    r"\b(seamless|effortless|frictionless|smooth|streamlined)\b",
    r"\b(leverage|utilize|harness|unlock|unleash|empower|enable)\b",
    r"\b(landscape|ecosystem|paradigm|revolutionary|game-changing)\b",
    r"\b(delve|deep dive|dive deep|explore|uncover|discover)\b",
    r"\b(comprehensive|holistic|end-to-end|full-stack|all-encompassing)\b",
    r"\b(robust|scalable|reliable|performant|high-performance)\b",
    r"\b(best practice|industry standard|state-of-the-art|cutting-edge)\b",
    r"\b(supercharge|turbocharge|accelerate|optimize|maximize)\b",
]

OPINION_MARKERS = [
    r"\b(should|shouldn't|must|mustn't|avoid|don't|never|always)\b",
    r"\b(overrated|underrated|pointless|useless|waste|bad|wrong)\b",
    r"\b(prefer|recommend|suggest|advise|opinion|think|believe)\b",
    r"\b(better|worse|superior|inferior|best|worst)\b",
]

TECH_SPECIFIC_PATTERNS = [
    r"\b\d+(\.\d+)?\s*(ms|s|gb|mb|kb|tb|ghz|mhz|cpu|ram|vram)\b",
    r"\b(v?\d+\.\d+\.\d+)\b",  # version numbers
    r"\b(x86_64|arm64|aarch64|amd64)\b",
    r"\b(tcp|udp|http|https|grpc|grpcs|tls|ssl)\b",
    r"\b(kubernetes|k8s|docker|containerd|cri-o)\b",
    r"\b(aws|gcp|azure|digitalocean|linode|vultr|hetzner)\b",
    r"\b(linux|ubuntu|debian|alpine|nixos|fedora)\b",
    r"\b(postgres|mysql|redis|mongodb|sqlite|etcd|consul)\b",
    r"\b(nginx|traefik|caddy|envoy|haproxy)\b",
    r"\b(terraform|ansible|packer|vagrant)\b",
]

def load_rubric(path: Path) -> List[RubricCriterion]:
    with open(path) as f:
        data = yaml.safe_load(f)
    criteria = []
    for c in data["criteria"]:
        criteria.append(RubricCriterion(
            id=c["id"],
            name=c["name"],
            weight=c["weight"],
            description=c["description"],
            levels=c["levels"]
        ))
    return criteria

def load_golden_set(path: Path) -> List[EvalCase]:
    cases = []
    with open(path) as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                cases.append(EvalCase(
                    id=d["id"],
                    input=d["input"],
                    expected_output=d["expected_output"],
                    metadata=d.get("metadata", {})
                ))
    return cases

def count_terminology(text: str) -> int:
    text_lower = text.lower()
    count = 0
    for term in FLY_TERMINOLOGY:
        if term.lower() in text_lower:
            count += 1
    return count

def count_fluff(text: str) -> int:
    count = 0
    for pattern in FLUFF_PATTERNS:
        count += len(re.findall(pattern, text, re.IGNORECASE))
    return count

def count_opinion_markers(text: str) -> int:
    count = 0
    for pattern in OPINION_MARKERS:
        count += len(re.findall(pattern, text, re.IGNORECASE))
    return count

def count_tech_specific(text: str) -> int:
    count = 0
    for pattern in TECH_SPECIFIC_PATTERNS:
        count += len(re.findall(pattern, text, re.IGNORECASE))
    return count

def word_count(text: str) -> int:
    return len(text.split())

def score_concision(model_output: str, expected_output: str) -> tuple[int, str]:
    """Score based on conciseness - Fly.io is terse."""
    model_words = word_count(model_output)
    expected_words = word_count(expected_output)
    
    if model_words == 0:
        return 1, "Empty output"
    
    ratio = model_words / max(expected_words, 1)
    
    if ratio <= 0.8:
        return 5, f"Concise: {model_words} words vs expected ~{expected_words} (ratio: {ratio:.2f})"
    elif ratio <= 1.2:
        return 4, f"Good length: {model_words} words (ratio: {ratio:.2f})"
    elif ratio <= 1.8:
        return 3, f"Verbose: {model_words} words (ratio: {ratio:.2f})"
    elif ratio <= 2.5:
        return 2, f"Too wordy: {model_words} words (ratio: {ratio:.2f})"
    else:
        return 1, f"Excessive: {model_words} words (ratio: {ratio:.2f})"

def score_product_opinion(model_output: str, expected_output: str) -> tuple[int, str]:
    """Score based on having a clear product opinion."""
    opinion_count = count_opinion_markers(model_output)
    expected_opinion = count_opinion_markers(expected_output)
    
    if opinion_count == 0:
        return 1, "No opinion markers found - reads like neutral documentation"
    elif opinion_count <= 1:
        return 2, f"Minimal opinion ({opinion_count} markers)"
    elif opinion_count <= 2:
        return 3, f"Some opinion ({opinion_count} markers)"
    elif opinion_count <= 4:
        return 4, f"Clear opinion ({opinion_count} markers)"
    else:
        return 5, f"Strong opinionated voice ({opinion_count} markers)"

def score_technical_specificity(model_output: str, expected_output: str) -> tuple[int, str]:
    """Score based on technical specificity."""
    tech_count = count_tech_specific(model_output)
    term_count = count_terminology(model_output)
    total_specific = tech_count + term_count
    
    if total_specific == 0:
        return 1, "No technical terms or Fly.io terminology"
    elif total_specific <= 2:
        return 2, f"Low specificity ({total_specific} technical terms)"
    elif total_specific <= 5:
        return 3, f"Moderate specificity ({total_specific} technical terms)"
    elif total_specific <= 8:
        return 4, f"High specificity ({total_specific} technical terms)"
    else:
        return 5, f"Very specific ({total_specific} technical terms)"

def score_anti_fluff(model_output: str, expected_output: str) -> tuple[int, str]:
    """Score based on absence of marketing fluff."""
    fluff_count = count_fluff(model_output)
    
    if fluff_count == 0:
        return 5, "Zero fluff detected"
    elif fluff_count == 1:
        return 4, f"Minimal fluff ({fluff_count} instance)"
    elif fluff_count <= 2:
        return 3, f"Some fluff ({fluff_count} instances)"
    elif fluff_count <= 4:
        return 2, f"Noticeable fluff ({fluff_count} instances)"
    else:
        return 1, f"Heavy fluff ({fluff_count} instances)"

SCORING_FUNCTIONS = {
    "concision": score_concision,
    "product_opinion": score_product_opinion,
    "technical_specificity": score_technical_specificity,
    "anti_fluff": score_anti_fluff,
}

def score_case(case: EvalCase, model_output: str, criteria: List[RubricCriterion]) -> ScoreResult:
    criterion_scores = {}
    judge_reasoning = {}
    
    for criterion in criteria:
        if criterion.id in SCORING_FUNCTIONS:
            score, reasoning = SCORING_FUNCTIONS[criterion.id](model_output, case.expected_output)
        else:
            score, reasoning = 3, "No scorer available"
        criterion_scores[criterion.id] = score
        judge_reasoning[criterion.id] = reasoning
    
    weighted = sum(
        criterion_scores[c.id] * c.weight 
        for c in criteria
    )
    
    return ScoreResult(
        case_id=case.id,
        criterion_scores=criterion_scores,
        weighted_score=round(weighted, 2),
        judge_reasoning=judge_reasoning
    )

def run_evaluation(model_outputs: Dict[str, str], golden_set: List[EvalCase], criteria: List[RubricCriterion], output_path: Path):
    results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Evaluating on {len(golden_set)} cases...", total=len(golden_set))
        
        for case in golden_set:
            progress.update(task, description=f"Scoring {case.id}...")
            
            model_output = model_outputs.get(case.id, "")
            if not model_output:
                # Generate placeholder if no output
                model_output = f"[NO OUTPUT FOR {case.id}]"
            
            result = score_case(case, model_output, criteria)
            results.append(result)
            
            progress.advance(task)
    
    # Save results
    output_data = {
        "model": "heuristic_baseline",
        "judge_model": "heuristic",
        "results": [
            {
                "case_id": r.case_id,
                "criterion_scores": r.criterion_scores,
                "weighted_score": r.weighted_score,
                "judge_reasoning": r.judge_reasoning
            }
            for r in results
        ],
        "summary": {
            "mean_score": round(sum(r.weighted_score for r in results) / len(results), 2),
            "min_score": round(min(r.weighted_score for r in results), 2),
            "max_score": round(max(r.weighted_score for r in results), 2),
            "pass_rate": round(sum(1 for r in results if r.weighted_score >= 3.5) / len(results) * 100, 1)
        }
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_data

def print_summary(data: Dict):
    table = Table(title=f"Evaluation Summary: {data['model']}")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    s = data["summary"]
    table.add_row("Mean Score", f"{s['mean_score']}/5.0")
    table.add_row("Min Score", f"{s['min_score']}/5.0")
    table.add_row("Max Score", f"{s['max_score']}/5.0")
    table.add_row("Pass Rate (≥3.5)", f"{s['pass_rate']}%")
    
    console.print(table)
    
    criterion_sums = {}
    criterion_counts = {}
    for r in data["results"]:
        for cid, score in r["criterion_scores"].items():
            criterion_sums[cid] = criterion_sums.get(cid, 0) + score
            criterion_counts[cid] = criterion_counts.get(cid, 0) + 1
    
    crit_table = Table(title="Per-Criterion Averages")
    crit_table.add_column("Criterion", style="cyan")
    crit_table.add_column("Avg Score", style="green")
    for cid in criterion_sums:
        avg = criterion_sums[cid] / criterion_counts[cid]
        crit_table.add_row(cid, f"{avg:.2f}/5.0")
    console.print(crit_table)

def main():
    parser = argparse.ArgumentParser(description="Brand voice evaluation harness (heuristic)")
    parser.add_argument("--outputs", required=True, help="JSON file with model outputs per case_id")
    parser.add_argument("--set", default="eval/golden_set.jsonl", help="Path to golden set JSONL")
    parser.add_argument("--rubric", default="eval/rubric.yaml", help="Path to rubric YAML")
    parser.add_argument("--output", default="eval/results.json", help="Output path for results")
    args = parser.parse_args()
    
    console.print(f"[bold]Loading rubric from {args.rubric}...[/bold]")
    criteria = load_rubric(Path(args.rubric))
    
    console.print(f"[bold]Loading golden set from {args.set}...[/bold]")
    golden_set = load_golden_set(Path(args.set))
    
    console.print(f"[bold]Loading model outputs from {args.outputs}...[/bold]")
    with open(args.outputs) as f:
        model_outputs = json.load(f)
    
    console.print(f"[bold]Evaluating with heuristic judge[/bold]")
    results = run_evaluation(model_outputs, golden_set, criteria, Path(args.output))
    
    print_summary(results)
    console.print(f"[green]Results saved to {args.output}[/green]")

if __name__ == "__main__":
    main()