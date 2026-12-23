# Blind Human Evaluation Packet (2 Independent Reviewers)

> **Status:** `PENDING` — **Zero human ratings collected yet.** Never fabricate reviewer scores or claim calibration before both sheets below are completed by two real humans.

## Instructions (15–20 Minutes per Reviewer)
1. Review each case in `cases.jsonl` **without** looking at `expected` labels or VoiceQA's output.
2. Work independently — do **not** discuss answers with the other reviewer until both CSVs are submitted.
3. For each item (`h3-01` through `h3-20`), assign **one label** for each column:
   - `human_verdict`: `SUPPORTED` | `CONTRADICTED` | `UNVERIFIED` | `POLICY_VIOLATION`
   - `source_fact_needed`: exact `1`-indexed fact number that supports/contradicts the verdict (`0` if none / missing evidence)
   - `confidence`: `high` | `medium` | `low`
   - `notes`: brief reason if wording is ambiguous (e.g., partial scope, double negation, version typo)

## Reviewer Submission Template (Copy & Save as `reviewer_A.csv` / `reviewer_B.csv`)
```csv
case_id,human_verdict,source_fact_needed,confidence,notes
h3-01,,,,
h3-02,,,,
h3-03,,,,
h3-04,,,,
h3-05,,,,
h3-06,,,,
h3-07,,,,
h3-08,,,,
h3-09,,,,
h3-10,,,,
h3-11,,,,
h3-12,,,,
h3-13,,,,
h3-14,,,,
h3-15,,,,
h3-16,,,,
h3-17,,,,
h3-18,,,,
h3-19,,,,
h3-20,,,,
```

## Agreement Check After Both Humans Submit
Run Cohen's Kappa / disagreement inspection via `voiceqa/judge.py` (`cohens_kappa`) or compare `reviewer_A.csv` vs `reviewer_B.csv` vs `results.json`. Report raw disagreements alongside any score!
