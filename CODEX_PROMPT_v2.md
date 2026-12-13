# Codex Prompt: Legal Golden Set for Fly.io Voice Evaluation

**Goal:** Replace placeholder `expected_output` in `eval/golden_set.jsonl` with **legal, non-copyright-infringing** content: title, URL, summary, short excerpt (fair use), and terminology.

---

## Current State

- `eval/golden_set.jsonl` has 20 records with `id`, `input`, `metadata` — keep these **exactly**.
- `expected_output` currently says `[PASTE ACTUAL FLY.IO POST...]` — replace all 20.
- Codex already found real URLs for fly-18, fly-19, fly-20. Find URLs for the other 17.

---

## Task

### 1. For Each of the 20 Records in `golden_set.jsonl`:

**a) Find the real Fly.io blog URL** matching the topic in `metadata.topic` and `metadata.source_url` (fix guessed slugs).

**b) Fetch the article** and extract:
- **Title** (exact)
- **URL** (canonical)
- **Summary** (2–3 sentences, YOUR WORDS — not copied)
- **Excerpt** (50–100 words MAX, direct quote from article — fair use for commentary)
- **Terminology** (10–20 Fly.io-specific terms: product names, technical terms, regions, acronyms)

**c) Format `expected_output` as a structured string:**

```
TITLE: <exact article title>
URL: <canonical URL>
SUMMARY: <your 2-3 sentence summary>
EXCERPT: "<50-100 word direct quote>"
TERMINOLOGY: <comma-separated list>
```

### 2. Save Raw Data (for reference)

Create `eval/fly_raw/` and save:
- `blog-01.json` ... `blog-20.json` — each: `{"id": "fly-XX", "title": "...", "url": "...", "summary": "...", "excerpt": "...", "terminology": [...]}`
- `terminology.txt` — all unique terms across 20 posts, one per line, sorted

### 3. Update `eval/golden_set.jsonl` In-Place

- Keep `id`, `input`, `metadata` **unchanged**
- Replace `expected_output` with the formatted string above
- Ensure valid JSONL (one line per record)

---

## URLs to Start From (Codex Found)

| ID | Topic | Likely URL |
|----|-------|------------|
| fly-01 | fly_machines | https://fly.io/blog/introducing-fly-machines/ |
| fly-02 | infrastructure | https://fly.io/blog/why-we-run-our-own-hardware/ |
| fly-03 | kubernetes_vs_fly | https://fly.io/blog/you-dont-need-kubernetes/ |
| fly-04 | gpu | https://fly.io/blog/gpus-on-fly/ |
| fly-05 | postgres | https://fly.io/blog/postgres-on-fly/ |
| fly-06 | networking | https://fly.io/blog/networking-on-fly/ |
| fly-07 | region_launch | https://fly.io/blog/new-region-johannesburg/ (or similar) |
| fly-08 | billing | https://fly.io/blog/pricing/ |
| fly-09 | migration | https://fly.io/blog/how-[company]-migrated-to-fly/ (find real one) |
| fly-10 | deployment | https://fly.io/blog/how-fly-deploy-works/ |
| fly-11 | secrets_volumes_autoscaling | https://fly.io/blog/introducing-fly-secrets/ (or volumes/autoscaling) |
| fly-12 | serverless_critique | https://fly.io/blog/why-serverless-is-wrong/ |
| fly-13 | ddos | https://fly.io/blog/ddos-protection/ |
| fly-14 | rails_django_node | https://fly.io/blog/rails-on-fly/ (or django/node) |
| fly-15 | terraform_api_cli | https://fly.io/blog/terraform-provider/ |
| fly-16 | security | https://fly.io/blog/security-model/ |
| fly-17 | mistakes | https://fly.io/blog/what-we-got-wrong/ |
| fly-18 | observability | https://fly.io/blog/observability/ |
| fly-19 | fly_vs_vercel | https://fly.io/blog/fly-vs-vercel/ |
| fly-20 | hiring_milestone | https://fly.io/blog/were-hiring/ |

**Verify each URL exists** (HTTP 200). If 404, search fly.io/blog for the correct slug.

---

## Extraction Guidelines

### Summary (YOUR WORDS)
- 2–3 sentences
- What problem does the post address? What's the solution? What's the key technical insight?
- **Do not copy sentences from the article.**

### Excerpt (FAIR USE)
- 50–100 words MAX (≈3–5 sentences)
- Choose the most "Fly.io voice" passage: contrarian, technical, specific, anti-fluff
- Wrap in double quotes in the output

### Terminology
Extract Fly.io-specific terms:
- Product names: Fly Machines, Fly Postgres, Fly GPU, Fly WireGuard, Fly Autoscaler
- Technical: Firecracker, micro-VM, anycast, BPF/eBPF, WireGuard, anycast IPs
- Regions: ord, lax, syd, hkg, fra, ams, cdg, dfw, sea, ewr, iad, mia, lhr, nrt, gru, joh
- Concepts: cold start, container runtime, distributed postgres, read replica, per-second billing
- Tools: flyctl, fly deploy, fly.toml, remote builder, buildpack

---

## Example Output for One Record

**Before:**
```json
{"id": "fly-01", "input": "Write a blog post announcement for Fly Machines...", "expected_output": "[PASTE ACTUAL FLY.IO BLOG POST...]", "metadata": {...}}
```

**After:**
```json
{"id": "fly-01", "input": "Write a blog post announcement for Fly Machines...", "expected_output": "TITLE: Introducing Fly Machines\nURL: https://fly.io/blog/introducing-fly-machines/\nSUMMARY: Fly.io launches Fly Machines, micro-VMs that boot in ~300ms by running directly on Firecracker without a container runtime. The post contrasts this with Kubernetes complexity and explains the custom kernel and anycast networking that make it possible.\nEXCERPT: \"Containers are overrated. Fly Machines boot in ~300ms cold because we skip the container runtime entirely: your code runs in a Firecracker micro-VM on our hardware, scheduled by our own kernel. No Docker daemon, no containerd, no Kubernetes. Push code. It runs.\"\nTERMINOLOGY: Fly Machines, Firecracker, micro-VM, anycast, cold start, container runtime, Kubernetes, custom kernel", "metadata": {...}}
```

---

## Acceptance Criteria

- [ ] All 20 `expected_output` fields replaced with structured format above
- [ ] No placeholder text remains
- [ ] All URLs return HTTP 200
- [ ] Summaries are original (not copied)
- [ ] Excerpts ≤100 words each
- [ ] `eval/fly_raw/blog-XX.json` files created
- [ ] `eval/fly_raw/terminology.txt` created (deduplicated, sorted)
- [ ] `eval/golden_set.jsonl` is valid JSONL (`python -m json.tool eval/golden_set.jsonl > /dev/null`)

---

## Run This After Completion

```bash
cd /Users/maskeensingh/brand-voice-eval
python -m json.tool eval/golden_set.jsonl > /dev/null && echo "✓ JSONL valid"
grep -c "PASTE ACTUAL" eval/golden_set.jsonl  # Must be 0
wc -l eval/fly_raw/terminology.txt
head -1 eval/golden_set.jsonl | python -m json.tool
```

---

**Start with fly-01 through fly-20. Use the URL table above, verify each, extract, format, write.**