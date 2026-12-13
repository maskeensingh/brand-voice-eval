# Codex Prompt: Scrape Fly.io Blog & Populate Golden Set

Copy this entire prompt and give it to Codex (or any coding agent with web access).

---

## Task

Scrape **https://fly.io/blog** and populate `/Users/maskeensingh/brand-voice-eval/eval/golden_set.jsonl` with **real Fly.io blog content** (replacing the placeholder `[PASTE ACTUAL...]` lines).

---

## Requirements

### 1. Scrape 20 Fly.io Blog Posts
- Target: `https://fly.io/blog` (and pagination if needed)
- Extract: **title, URL, full article text** (markdown or clean text)
- Prioritize variety: product announcements, technical deep-dives, opinion pieces, case studies, tutorials
- Save raw files to `eval/fly_raw/blog-01.md` through `blog-20.md`

### 2. Select 3 "Perfect" Examples
From the 20, pick 3 that **best embody Fly.io's voice**:
- Concise, dense, zero filler
- Contrarian opinion ("X is overrated", "You don't need Y")
- Technical specificity (syscalls, protocols, numbers, hardware)
- Zero marketing fluff ("seamless", "unlock", "leverage", "journey")
- Save as `eval/fly_raw/perfect-01.md`, `perfect-02.md`, `perfect-03.md`

### 3. Populate `eval/golden_set.jsonl`
For each of the 20 cases in the existing JSONL:
- Keep the `id`, `input`, `metadata` fields **exactly as-is**
- Replace `expected_output` with the **actual Fly.io article text** (full post)
- For the 3 perfect examples, also copy their content to the `perfect-XX.md` files

### 4. Extract Terminology List
From all 20 posts, extract Fly.io-specific terminology:
- Product names: Fly Machines, Fly Postgres, Fly GPU, Fly WireGuard, etc.
- Technical terms: anycast, BPF, Firecracker, micro-VM, etc.
- Regions: ord, lax, syd, hkg, fra, etc.
- Save to `eval/fly_raw/terminology.txt` (one per line, deduplicated)

---

## Technical Approach

```python
# Suggested libraries (all standard)
import requests
from bs4 import BeautifulSoup
import json
import re
from pathlib import Path
import time

# Fly.io blog is static HTML - straightforward to scrape
# Article content is in <article> or <main> with class containing "prose" or "content"
# Pagination: https://fly.io/blog/page/2/, /page/3/, etc.
```

### Selectors to Try
```python
# Main article content
soup.select_one('article') or soup.select_one('main article') or soup.select_one('[class*="prose"]')

# Title
soup.select_one('h1')

# Links on listing page
soup.select('a[href^="/blog/"]')
```

---

## Output Files

| File | Description |
|------|-------------|
| `eval/fly_raw/blog-01.md` ... `blog-20.md` | Full article text (markdown preferred) |
| `eval/fly_raw/perfect-01.md` ... `perfect-03.md` | 3 best voice examples |
| `eval/fly_raw/terminology.txt` | Deduplicated Fly.io terminology |
| `eval/golden_set.jsonl` | **Updated in-place** with real expected_output |

---

## Golden Set Mapping (Current IDs → Fly.io Topics)

| ID | Current Placeholder Topic | Find Fly.io Post About |
|----|---------------------------|------------------------|
| fly-01 | Introducing Fly Machines | "Fly Machines" / "VMs that start in milliseconds" |
| fly-02 | Why We Run Our Own Hardware | "hardware" / "anycast" / "BPF" / "our own hardware" |
| fly-03 | You Don't Need Kubernetes | "Kubernetes" / "complex" / "don't need" |
| fly-04 | GPUs on Fly | "GPU" / "A100" / "H100" / "per-second billing" |
| fly-05 | Postgres on Fly | "Postgres" / "distributed" / "read replicas" |
| fly-06 | Networking on Fly | "anycast" / "WireGuard" / "private IPv6" |
| fly-07 | New Region Launch | "new region" / "Johannesburg" / "Sydney" / "São Paulo" |
| fly-08 | Pricing / No Egress Fees | "pricing" / "egress" / "per-second" |
| fly-09 | Customer Migration Case Study | "migrated" / "case study" / customer name |
| fly-10 | Deploy Internals | "deploy" / "Dockerfile" / "buildpacks" / "remote builders" |
| fly-11 | Secrets/Volumes/Autoscaling | "secrets" / "volumes" / "autoscaling" |
| fly-12 | Serverless Critique | "serverless" / "Lambda" / "wrong abstraction" |
| fly-13 | DDoS Protection | "DDoS" / "anycast absorption" / "BPF filtering" |
| fly-14 | Rails/Django/Node Tutorial | "Rails on Fly" / "Django on Fly" / "Node on Fly" |
| fly-15 | Terraform/API/CLI | "Terraform" / "API" / "CLI" / "provider" |
| fly-16 | Security Model | "Firecracker" / "micro-VM" / "isolation" / "security" |
| fly-17 | Retrospective / Mistakes | "wrong" / "mistakes" / "learned" / "retrospective" |
| fly-18 | Observability | "observability" / "metrics" / "logs" / "eBPF" |
| fly-19 | Fly vs Vercel/Netlify | "Vercel" / "Netlify" / "full-stack" / "comparison" |
| fly-20 | Hiring / Milestone | "hiring" / "series" / "team" / "engineers" |

---

## Acceptance Criteria

- [ ] 20 blog posts scraped and saved to `eval/fly_raw/blog-XX.md`
- [ ] 3 perfect examples saved to `eval/fly_raw/perfect-XX.md`
- [ ] `eval/fly_raw/terminology.txt` created (50+ terms)
- [ ] `eval/golden_set.jsonl` updated: all 20 `expected_output` fields contain real Fly.io article text
- [ ] No placeholder text remains in golden_set.jsonl
- [ ] JSONL is valid (one JSON object per line)

---

## Run Command

After Codex completes, I'll run:

```bash
cd /Users/maskeensingh/brand-voice-eval
python -m json.tool eval/golden_set.jsonl > /dev/null && echo "JSONL valid"
head -3 eval/golden_set.jsonl
wc -l eval/fly_raw/*.md
```

---

## Notes

- **Rate limit**: Add `time.sleep(1)` between requests
- **User-Agent**: Set a reasonable one (`Mozilla/5.0...`)
- **Error handling**: Skip failed posts, log errors, continue
- **Content cleaning**: Remove nav, footer, ads, "Share this" buttons - keep only article body
- **Code blocks**: Preserve markdown code fences in extracted text

---

**Start scraping from https://fly.io/blog and work through pagination until you have 20 quality posts.**