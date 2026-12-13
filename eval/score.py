#!/usr/bin/env python3
"""
Brand Voice Evaluation Harness
Scores model outputs against Fly.io rubric using LLM-as-judge (calibrated via Ollama).
Runs on Mac M3 Pro 18GB via local Ollama.
"""

import json
import yaml
import subprocess
import sys
import argparse
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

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
    criterion_scores: Dict[str, int]  # criterion_id -> 1-5
    weighted_score: float
    judge_reasoning: Dict[str, str]  # criterion_id -> reasoning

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

def build_judge_prompt(criterion: RubricCriterion, input_text: str, model_output: str, expected_output: str) -> str:
    levels_desc = "\n".join([f"  {k}: {v}" for k, v in sorted(criterion.levels.items())])
    return f"""You are an expert evaluator for Fly.io's brand voice. Score the model output on ONE criterion.

CRITERION: {criterion.name} (weight: {criterion.weight})
DEFINITION: {criterion.description}

SCORING LEVELS:
{levels_desc}

INPUT PROMPT:
{input_text}

EXPECTED OUTPUT (Fly.io gold standard):
{expected_output}

MODEL OUTPUT TO SCORE:
{model_output}

TASK: Score the MODEL OUTPUT on this criterion ONLY (1-5). Output JSON:
{{
  "score": <1-5>,
  "reasoning": "<2-3 sentences explaining why, referencing specific phrases>"
}}"""

def call_ollama(model: str, prompt: str, temperature: float = 0.1) -> str:
    """Call local Ollama model. Assumes model is pulled."""
    result = subprocess.run(
        ["ollama", "run", model, prompt],
        capture_output=True,
        text=True,
        timeout=120
    )
    if result.returncode != 0:
        raise RuntimeError(f"Ollama error: {result.stderr}")
    return result.stdout.strip()

def extract_json(text: str) -> Dict:
    """Extract JSON from model output (handles markdown code blocks)."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return json.loads(text.strip())

def score_case(case: EvalCase, model_output: str, criteria: List[RubricCriterion], judge_model: str) -> ScoreResult:
    criterion_scores = {}
    judge_reasoning = {}
    
    for criterion in criteria:
        prompt = build_judge_prompt(criterion, case.input, model_output, case.expected_output)
        response = call_ollama(judge_model, prompt)
        parsed = extract_json(response)
        criterion_scores[criterion.id] = parsed["score"]
        judge_reasoning[criterion.id] = parsed["reasoning"]
    
    # Weighted average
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

def generate_model_output(model: str, prompt: str) -> str:
    """Generate output from the model being evaluated."""
    return call_ollama(model, prompt)

def run_evaluation(model: str, golden_set: List[EvalCase], criteria: List[RubricCriterion], judge_model: str, output_path: Path):
    results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Evaluating {model} on {len(golden_set)} cases...", total=len(golden_set))
        
        for case in golden_set:
            progress.update(task, description=f"Scoring {case.id}...")
            
            # Generate model output
            model_output = generate_model_output(model, case.input)
            
            # Score it
            result = score_case(case, model_output, criteria, judge_model)
            results.append(result)
            
            progress.advance(task)
    
    # Save results
    output_data = {
        "model": model,
        "judge_model": judge_model,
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
    
    # Per-criterion breakdown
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
    parser = argparse.ArgumentParser(description="Brand voice evaluation harness")
    parser.add_argument("--model", required=True, help="Ollama model to evaluate (e.g., llama3.1:7b-instruct-q4_K_M)")
    parser.add_argument("--judge-model", default="llama3.1:7b-instruct-q4_K_M", help="Ollama model for LLM-as-judge")
    parser.add_argument("--set", default="eval/golden_set.jsonl", help="Path to golden set JSONL")
    parser.add_argument("--rubric", default="eval/rubric.yaml", help="Path to rubric YAML")
    parser.add_argument("--output", default="eval/results.json", help="Output path for results")
    args = parser.parse_args()
    
    console.print(f"[bold]Loading rubric from {args.rubric}...[/bold]")
    criteria = load_rubric(Path(args.rubric))
    
    console.print(f"[bold]Loading golden set from {args.set}...[/bold]")
    golden_set = load_golden_set(Path(args.set))
    
    console.print(f"[bold]Evaluating {args.model} with judge {args.judge_model}[/bold]")
    results = run_evaluation(args.model, golden_set, criteria, args.judge_model, Path(args.output))
    
    print_summary(results)
    console.print(f"[green]Results saved to {args.output}[/green]")

if __name__ == "__main__":
    main()