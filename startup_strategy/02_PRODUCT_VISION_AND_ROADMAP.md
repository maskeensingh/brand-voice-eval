# 02 — Product Vision, Ownership Model & Architecture Roadmap

## Positioning Statements
- **One-liner:** Evidence-grounded QA and intelligence ownership for B2B SaaS AI workflows — starting with docs, changelogs, and technical content PRs.
- **30-second elevator pitch:** *Every technical team is letting Claude, Cursor, and agents draft docs, release notes, and customer-facing copy. The result? Generic AI hype and quiet factual errors against product specs — fixed manually by senior engineers every single week. VoiceQA turns your approved specs, brand rules, and human edits into an automated GitHub PR check, a versioned evaluation suite, and — when prompting hits a ceiling — portable fine-tuned model assets your company actually owns.*
- **2-minute founder pitch:** Start with the problem (editors rewriting AI drafts, stale specs shipping in changelogs, prompt drift when models change). Explain what we proved locally (our own fair benchmark showed prompted 7B **tied** a tiny LoRA on quality — proving evaluation & enforcement matter *before* fine-tuning). Walk through the 3 stages: (A) PR linter + factuality checks today, (B) continuous feedback + eval dataset SaaS next, (C) full customer-owned specialized intelligence infrastructure long term. Close with the `$249` founding pilot offer.
- **Technical explanation:** Deterministic YAML policy + regex/unit-normalized numerical & feature-polarity contradiction engine + prompt-injection defense + leakage-gated JSONL eval/training pipeline + pluggable LLM judge (calibrated via multi-reviewer QWK) + optional MLX/CUDA QLoRA adapters + SQLite/Postgres audit store.
- **Non-technical customer explanation:** *"Think of it as spellcheck for brand voice and product accuracy — it reads your draft next to your release notes, catches hype words and wrong numbers before you publish, quotes the exact source, and saves your team's edits so your AI keeps getting sharper."*
- **Long-term vision:** The system of record where every company captures, evaluates, improves, versions, and owns its specialized operational intelligence — independent of any single AI lab.

---

## Critical Evaluation of the Proposed Lifecycle
Proposed loop: `Company knowledge → Eval dataset → Baseline → Human feedback → Training dataset → Specialized model → Deployment → Production feedback → Continuous improvement`.

- **Verdict: Structurally right, operationally backwards if sold all at once.**
- Small/mid-market teams will **not** buy a 9-step ML lifecycle on day one. They will buy **Steps 1–4** (*"stop bad drafts from merging in PRs and save editor hours"*). Steps 5–9 are earned **after** you accumulate hundreds of real human-corrected pairs!

---

## Three Product Stages & What Customers Actually Own

| Stage | Product | Target Buyer | What Customer **Actually Owns** | What Customer Does **NOT** Own |
|---|---|---|---|---|
| **Stage A (NOW)** | **VoiceQA PR Linter & Audit** (local CLI / private GitHub Action + FastAPI MVP) | Docs Lead / DevRel / Technical Content Lead | Their brand config (`brand.yaml`), rubric (`rubric.yaml`), approved reference docs, golden eval JSONL, exported `.md/.json` audit reports | Underlying base LLM weights (OpenAI/Anthropic/Qwen license governs base weights) |
| **Stage B (Months 3–9)** | **Continuous Voice & Factuality SaaS** (PR bot + team dashboard + feedback→eval flywheel) | Head of Content / Head of DX / Support Ops | All above + versioned human-feedback preference logs, regression history, custom prompt packs, org-specific evaluation benchmarks | VoiceQA platform source code; base foundation model weights |
| **Stage C (Months 9–24+)** | **Own Your Intelligence Infrastructure** (multi-workflow eval + approved training sets + portable adapters + upgrade migration) | CTO / Head of AI Platform | Approved training datasets, **LoRA adapter weights** (subject to base-model license terms like Apache 2.0 for Qwen2.5!), evaluation suites, deployment manifests (Ollama/vLLM/VPC) | Base foundation model pretraining IP (must respect Apache 2.0 / Llama Community / etc. licenses!) |

---

## Architecture Diagram

```mermaid
flowchart LR
  subgraph Sources["Customer-Controlled Inputs"]
    A["Approved Specs & Release Notes"]
    B["brand.yaml + rubric.yaml"]
    C["Draft PR / Doc / Changelog"]
  end
  subgraph Core["VoiceQA Core (Built Today)"]
    D["Security & Prompt-Injection Guard"]
    E["Factuality Engine (Quotes + Numerical/Feature Conflicts)"]
    F["Deterministic Policy & Voice Linter"]
    G["Leakage Gate + Fair 3-Way Benchmark"]
    H["Blind Human Review + QWK Calibration"]
  end
  subgraph Outputs["Outputs & Future Ownership Flywheel"]
    I["GitHub PR Check (Block Hard Errors Only)"]
    J["Exportable .md/.json Audit Report"]
    K["Versioned Eval & Preference Dataset (Stage B)"]
    L["Optional Portable LoRA Adapter + Model Migration (Stage C)"]
  end
  A --> E
  B --> F
  C --> D --> E & F
  E & F --> I & J
  J --> H --> K --> G --> L
```

## MVP Scope & Explicit Non-Goals
- **In scope now:** Local CLI, GitHub Actions workflow, FastAPI + SQLite local dashboard, brand config onboarding, evidence-grounded factuality checks, report exports, blind review UI.
- **Explicit non-goals (do NOT build before 5 paying customers):**
  - Generic AI blog/copy *generator* (crowded race to zero).
  - Full enterprise SSO/SOC 2/Kubernetes control plane before demand exists.
  - Mandatory LoRA fine-tuning (recommend prompting when prompting wins!).
  - Unconsented web scraping of third-party sites.
  - Paid GPU cluster hosting or mobile apps.
