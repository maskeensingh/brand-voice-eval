#!/usr/bin/env python3
"""
Brand Voice Evaluation Harness - MLX Version
Scores model outputs against Fly.io rubric using MLX models (no Ollama needed).
Runs on Mac M3 Pro 18GB via MLX.
"""

import json
import yaml
import sys
import argparse
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
import mlx.core as mx
from mlx_lm import load, generate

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

def generate_mlx(model, tokenizer, prompt: str, max_tokens: int = 512, temp: float = 0.3) -> str:
    """Generate using MLX model."""
    response = generate(model, tokenizer, prompt=prompt, max_tokens=max_tokens, temp=temp, verbose=False)
    return response.strip()

def extract_json(text: str) -> Dict:
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return json.loads(text.strip())

def score_case(case: EvalCase, model_output: str, criteria: List[RubricCriterion], judge_model, judge_tokenizer) -> ScoreResult:
    criterion_scores = {}
    judge_reasoning = {}
    
    for criterion in criteria:
        prompt = build_judge_prompt(criterion, case.input, model_output, case.expected_output)
        response = generate_mlx(judge_model, judge_tokenizer, prompt, max_tokens=256, temp=0.1)
        parsed = extract_json(response)
        criterion_scores[criterion.id] = parsed["score"]
        judge_reasoning[criterion.id] = parsed["reasoning"]
    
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

def run_evaluation(model_path: str, golden_set: List[EvalCase], criteria: List[RubricCriterion], judge_model_path: str, output_path: Path):
    # Load models
    console.print(f"[bold]Loading evaluation model: {model_path}[/bold]")
    model, tokenizer = load(model_path)
    
    console.print(f"[bold]Loading judge model: {judge_model_path}[/bold]")
    judge_model, judge_tokenizer = load(judge_model_path)
    
    results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Evaluating {model_path} on {len(golden_set)} cases...", total=len(golden_set))
        
        for case in golden_set:
            progress.update(task, description=f"Scoring {case.id}...")
            
            # Generate model output
            model_output = generate_mlx(model, tokenizer, case.input, max_tokens=512, temp=0.3)
            
            # Score it
            result = score_case(case, model_output, criteria, judge_model, judge_tokenizer)
            results.append(result)
            
            progress.advance(task)
    
    # Save results
    output_data = {
        "model": model_path,
        "judge_model": judge_model_path,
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
    from rich.table import Table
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
    parser = argparse.ArgumentParser(description="Brand voice evaluation harness (MLX)")
    parser.add_argument("--model", required=True, help="MLX model path (e.g., mlx-community/Llama-3.1-7B-Instruct-4bit)")
    parser.add_argument("--judge-model", default="mlx-community/Llama-3.1-7B-Instruct-4bit", help="MLX judge model path")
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