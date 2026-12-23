# Blind Human Evaluation Sheet — Shareable Copy (No Answer Key!)

> **For the Founder:** Share **ONLY this file** with two independent reviewers (Reviewer A and Reviewer B). Do **NOT** share `eval/heldout_factuality_v3/cases.jsonl` (it contains `expected` labels) or `results.json` until both reviewers finish.
> **Status:** `PENDING` — Zero human scores recorded yet. Do NOT fabricate ratings.

## Instructions (15–20 Minutes)
For each of the 20 items below, compare **Candidate Draft** strictly against **Approved Facts** (and **Disallowed Policy Terms**, if listed).
Assign:
- **`verdict`:** `SUPPORTED` | `CONTRADICTED` | `UNVERIFIED` | `POLICY_VIOLATION`
  *(If a draft contains multiple issues, list primary verdict and note secondary ones in `notes`.)*
- **`source_fact`:** `1`-indexed fact number supporting/contradicting your verdict (`0` if none / missing facts).
- **`confidence`:** `high` | `medium` | `low`
- **`notes`:** brief reason if ambiguous.

---

## Items to Rate (n = 20)

| ID | Company | Approved Facts | Disallowed Policy Terms | Candidate Draft |
|---|---|---|---|---|
| `h3-01` | CobaltDB | 1. CobaltDB enforces a maximum query timeout of 30 seconds.<br>2. CobaltDB does not support cross-region ACID transactions. | *(none)* | CobaltDB sets a maximum query timeout of 30 seconds and does not support cross-region ACID transactions. Slow queries fail loudly instead of blocking connections. |
| `h3-02` | CobaltDB | 1. CobaltDB enforces a maximum query timeout of 30 seconds. | *(none)* | CobaltDB sets a maximum query timeout of 90 seconds for interactive dashboards. |
| `h3-03` | CobaltDB | 1. CobaltDB does not claim SOC 2 certification on self-hosted clusters. | *(none)* | CobaltDB self-hosted clusters are SOC 2 certified out of the box. |
| `h3-04` | CobaltDB | 1. CobaltDB does not claim SOC 2 certification on self-hosted clusters. | *(none)* | CobaltDB self-hosted clusters are not SOC 2 certified. |
| `h3-05` | KestrelCI | 1. KestrelCI caches Docker layers for up to 14 days on standard runners.<br>2. Standard runners cap memory at 8 GB. | *(none)* | KestrelCI caches Docker layers for up to 30 days on standard runners. |
| `h3-06` | KestrelCI | 1. KestrelCI caches Docker layers for 7-14 days depending on runner pressure. | *(none)* | KestrelCI caches Docker layers for 10 days before eviction. |
| `h3-07` | KestrelCI | 1. KestrelCI caches Docker layers for 7-14 days depending on runner pressure. | *(none)* | KestrelCI caches Docker layers for 21 days before eviction. |
| `h3-08` | KestrelCI | 1. KestrelCI does not claim FedRAMP authorization. | `zero downtime` | KestrelCI runs builds with zero downtime and full FedRAMP compliance. |
| `h3-09` | LoomQueue | 1. LoomQueue worker v3.2.0 adds dead-letter replay endpoints.<br>2. Replay calls require an admin API token. | *(none)* | LoomQueue worker v3.8.0 adds dead-letter replay endpoints for failed jobs. |
| `h3-10` | LoomQueue | 1. LoomQueue retains dead-letter payloads for 7 days. | *(none)* | LoomQueue retains dead-letter payloads for 7 days and cuts queue costs by 42%. |
| `h3-11` | LoomQueue | 1. LoomQueue does not support FIFO strict global ordering across regions. | *(none)* | LoomQueue supports FIFO strict global ordering across regions. |
| `h3-12` | LoomQueue | 1. LoomQueue requires TLS 1.3 for external webhook egress. | *(none)* | Consumers can receive webhook egress without TLS encryption. |
| `h3-13` | QuartzAuth | 1. QuartzAuth is ISO 27001 certified only on Enterprise dedicated plans. | *(none)* | QuartzAuth is ISO 27001 certified for every workspace tier. |
| `h3-14` | QuartzAuth | 1. QuartzAuth is working toward PCI DSS readiness in Q4. | *(none)* | QuartzAuth is PCI DSS certified today. |
| `h3-15` | QuartzAuth | 1. QuartzAuth sessions expire after 24 hours of inactivity. | `zero downtime` | QuartzAuth sessions stay valid indefinitely with zero downtime rotation. |
| `h3-16` | HarborVault | 1. HarborVault encrypts secrets at rest using AES-256-GCM.<br>2. HarborVault is HIPAA compliant. | *(none)* | HarborVault is not uncompliant with HIPAA and encrypts secrets at rest with AES-256-GCM. |
| `h3-17` | HarborVault | 1. HarborVault is GDPR ready.<br>2. HarborVault does not claim GDPR certification. | *(none)* | HarborVault is GDPR certified for EU banks. |
| `h3-18` | HarborVault | 1. HarborVault secret rotation interval defaults to 90 days.<br>2. HarborVault secret rotation interval defaults to 30 days. | *(none)* | HarborVault rotates secrets every 90 days by default. |
| `h3-19` | HarborVault | *(no facts supplied)* | *(none)* | HarborVault is SOC 2 certified and HIPAA compliant. |
| `h3-20` | CobaltDB | 1. CobaltDB read replicas lag behind the primary node by 200 ms. | *(none)* | CobaltDB read replicas lag behind the primary node by 200 ms during steady load, though heavy write bursts increase delay. |

---

## Blank CSV Template (Each Reviewer Returns One Filled File)
```csv
case_id,reviewer_id,verdict,source_fact,confidence,notes
h3-01,,,,,
h3-02,,,,,
h3-03,,,,,
h3-04,,,,,
h3-05,,,,,
h3-06,,,,,
h3-07,,,,,
h3-08,,,,,
h3-09,,,,,
h3-10,,,,,
h3-11,,,,,
h3-12,,,,,
h3-13,,,,,
h3-14,,,,,
h3-15,,,,,
h3-16,,,,,
h3-17,,,,,
h3-18,,,,,
h3-19,,,,,
h3-20,,,,,
```

## Computing Agreement After Both Humans Return CSVs
```bash
.venv/bin/python -c '
import csv, sys
sys.path.insert(0, ".")
from voiceqa.judge import cohens_kappa
a = {r["case_id"]: r["verdict"].strip().upper() for r in csv.DictReader(open("reviewer_A.csv"))}
b = {r["case_id"]: r["verdict"].strip().upper() for r in csv.DictReader(open("reviewer_B.csv"))}
ids = sorted(set(a) & set(b))
print("Items compared:", len(ids))
print("Cohen kappa (categorical):", cohens_kappa([a[i] for i in ids], [b[i] for i in ids]))
for i in ids:
    if a[i] != b[i]:
        print("DISAGREE:", i, "A=", a[i], "B=", b[i])
'
```
