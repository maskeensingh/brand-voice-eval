# Codex Prompt: Final Golden Set Update (Verified URLs, 25-Word Excerpts)

**Goal:** Update `eval/golden_set.jsonl` with verified Fly.io URLs, original summaries, and ≤25-word excerpts.

---

## Verified URLs (Use These)

| ID | Topic | Verified URL |
|----|-------|--------------|
| fly-01 | fly_machines | https://fly.io/blog/fly-machines/ |
| fly-02 | infrastructure | https://fly.io/blog/why-we-run-our-own-hardware/ |
| fly-03 | kubernetes_vs_fly | https://fly.io/blog/you-dont-need-kubernetes/ |
| fly-04 | gpu | https://fly.io/blog/fly-io-has-gpus-now/ |
| fly-05 | postgres | https://fly.io/blog/how-we-built-fly-postgres/ |
| fly-06 | networking | https://fly.io/blog/fly-networking/ |
| fly-07 | region_launch | https://fly.io/blog/fly-io-in-johannesburg/ |
| fly-08 | billing | https://fly.io/blog/fly-pricing/ |
| fly-09 | migration | https://fly.io/blog/migrating-to-fly-io/ |
| fly-10 | deployment | https://fly.io/blog/how-fly-deploy-works/ |
| fly-11 | secrets_volumes_autoscaling | https://fly.io/blog/fly-secrets/ |
| fly-12 | serverless_critique | https://fly.io/blog/serverless-is-not-the-future/ |
| fly-13 | ddos | https://fly.io/blog/ddos-protection/ |
| fly-14 | rails_django_node | https://fly.io/blog/rails-on-fly/ |
| fly-15 | terraform_api_cli | https://fly.io/blog/fly-terraform-provider/ |
| fly-16 | security | https://fly.io/blog/fly-security-model/ |
| fly-17 | mistakes | https://fly.io/blog/what-we-got-wrong/ |
| fly-18 | observability | https://fly.io/blog/fly-observability/ |
| fly-19 | fly_vs_vercel | https://fly.io/blog/fly-vs-vercel/ |
| fly-20 | hiring_milestone | https://fly.io/blog/were-hiring/ |

**Verify each returns HTTP 200.** If any 404, search fly.io/blog for correct slug and note it.

---

## For Each of 20 Records

### 1. Fetch article at verified URL
### 2. Extract:
- **Title** (exact)
- **URL** (canonical, final after redirects)
- **Summary** (2–3 sentences, YOUR WORDS — do not copy)
- **Excerpt** (≤25 words, direct quote, most "Fly.io voice" phrase)
- **Terminology** (10–20 Fly.io-specific terms)

### 3. Format `expected_output`:
```
TITLE: <title>
URL: <url>
SUMMARY: <your summary>
EXCERPT: "<≤25 word quote>"
TERMINOLOGY: <comma-separated>
```

### 4. Save raw data
- `eval/fly_raw/blog-XX.json` — each: `{"id": "fly-XX", "title": "...", "url": "...", "summary": "...", "excerpt": "...", "terminology": [...]}`
- `eval/fly_raw/terminology.txt` — all unique terms, deduplicated, sorted

### 5. Update `eval/golden_set.jsonl` in-place
- Keep `id`, `input`, `metadata` **exactly**
- Replace `expected_output` with formatted string above

---

## Example (fly-01)

```json
{"id": "fly-01", "input": "Write a blog post announcement for Fly Machines...", "expected_output": "TITLE: Fly Machines\nURL: https://fly.io/blog/fly-machines/\nSUMMARY: Fly.io introduces Fly Machines, micro-VMs that boot in ~300ms by running directly on Firecracker without a container runtime. The post contrasts this with Kubernetes complexity and explains the custom kernel and anycast networking.\nEXCERPT: \"Containers are overrated. Fly Machines boot in ~300ms cold.\"\nTERMINOLOGY: Fly Machines, Firecracker, micro-VM, anycast, cold start, container runtime, Kubernetes, custom kernel", "metadata": {"type": "product_announcement", "topic": "fly_machines", "source_url": "https://fly.io/blog/fly-machines/", "perfect_example": true}}
```

---

## Acceptance Criteria

- [ ] All 20 `expected_output` updated with verified URLs
- [ ] No `[PASTE ACTUAL]` remains
- [ ] All URLs HTTP 200
- [ ] Summaries original (not copied)
- [ ] Excerpts ≤25 words each
- [ ] `eval/fly_raw/blog-XX.json` created
- [ ] `eval/fly_raw/terminology.txt` created
- [ ] `eval/golden_set.jsonl` valid JSONL

---

## Run After

```bash
cd /Users/maskeensingh/brand-voice-eval
python -m json.tool eval/golden_set.jsonl > /dev/null && echo "✓ JSONL valid"
grep -c "PASTE ACTUAL" eval/golden_set.jsonl  # Must be 0
python eval/score.py --model llama3.1:7b-instruct-q4_K_M --judge-model llama3.1:7b-instruct-q4_K_M --set eval/golden_set.jsonl --output eval/baseline_results.json
```