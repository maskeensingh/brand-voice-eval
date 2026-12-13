# Brand voice pilot — execution blocked by model download

No measured baseline-versus-tuned comparison is available yet.

| Stage | Observed result |
|---|---|
| Source references | 20 distinct Fly.io blog URLs returned HTTP 200; excerpts and terms verified |
| Quotation limit | Every excerpt is 12 words or fewer |
| Terminology | 179 unique terms |
| Local tests | 5 passed, including nonzero adapter fusion during streaming export |
| Tokenizer compatibility | Checked; explicit token-ID return fixes Transformers 5 mapping defaults |
| Model download | Failed on DNS/request timeouts from Hugging Face CAS/CDN; alternate route also timed out |
| Baseline generation | Not run |
| Three-epoch training | Not run |
| Tuned generation and scoring | Not run |
| GGUF conversion tooling | Built, but no trained model available to export |
| Paid API / cloud resources | None used |

**Recommendation: Do not deploy.** There are no measured model results to support deployment. The saved sources and passing unit checks establish only the data and implementation checks listed above.

The failed download stopped the local pipeline. No training is running in the background. Old unverified results were backed up locally and removed from the published comparison.

When the model host is reachable, run `./run_demo.sh` from the repository root. It downloads the pinned public 4-bit Qwen2.5 7B model, generates a real baseline, trains on 14 original examples with two validation cases, evaluates four held-out cases, and replaces this document with measured results. Use `EXPORT_GGUF=1 ./run_demo.sh` to include the optional export after installing its documented prerequisites.

The eventual report will include all 20 case scores, held-out aggregates, actual token counts and timings, and measured training allocation. No score improvement, 10× cost reduction, or memory figure has been assumed.
