"""Tests for factuality grounding, Brand Voice Linter, and judge calibration."""

import unittest

from voiceqa.config import load_brand
from voiceqa.evaluator import evaluate_draft
from voiceqa.factuality import assess_factuality
from voiceqa.judge import (
    cohens_kappa,
    create_blind_eval_pack,
    measure_judge_calibration,
    parse_judge_json,
)


class EvaluatorAndJudgeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.brand = load_brand("meridian-cloud")

    def test_distinguishes_contradicted_vs_unverifiable_vs_supported(self):
        facts = [
            "Meridian Collector caps its ring buffer at 64 MB.",
            "When full, oldest low-priority spans drop to protect ingestion.",
        ]
        draft = (
            "Meridian Collector uses a 64 MB ring buffer with zero data loss "
            "and is HIPAA certified out of the box, cutting latency by 40%."
        )
        rep = assess_factuality(draft, facts, forbidden_claims=["zero data loss"])
        statuses = {f.claim.lower(): f.status for f in rep.findings}
        self.assertEqual(statuses["64 mb"], "supported")
        self.assertEqual(statuses["zero data loss"], "contradicted")
        self.assertTrue(any("hipaa" in k and v == "unverifiable" for k, v in statuses.items()))
        self.assertTrue(any("40%" in k and v == "unverifiable" for k, v in statuses.items()))

    def test_clean_draft_passes_linter(self):
        facts = [
            "mctl v2.6.0 adds --dry-run to mctl deploy, printing the resource diff without mutating cluster state.",
            "Dry runs still call the read-only control plane API, so valid credentials and network access are required.",
            "The diff cannot predict runtime crashes caused by missing environment secrets inside container startup scripts.",
        ]
        draft = (
            "mctl v2.6.0 introduces --dry-run for deploy commands, displaying planned resource diffs "
            "without mutating cluster state. Because dry runs still query the read-only control plane API, "
            "jobs need valid credentials and outbound connectivity. A clean diff validates state only—it "
            "cannot detect container startup crashes from missing runtime secrets."
        )
        res = evaluate_draft(self.brand, draft, facts=facts, include_rewrite=False)
        self.assertTrue(res["passed"], msg=str(res["violations"]))
        self.assertEqual(res["prohibited_hits"], [])
        self.assertEqual(res["factuality"]["contradicted_count"], 0)
        self.assertEqual(res["factuality"]["unverifiable_count"], 0)

    def test_hype_draft_blocked_with_rewrite(self):
        facts = ["mctl v2.6.0 adds --dry-run and requires valid credentials."]
        draft = (
            "In today's cloud landscape, we are thrilled to announce that mctl v2.6.0 "
            "seamlessly unlocks effortless deploys with zero downsides!"
        )
        res = evaluate_draft(self.brand, draft, facts=facts, include_rewrite=True)
        self.assertFalse(res["passed"])
        self.assertTrue(res["blocking_failure"])
        self.assertIsNotNone(res["suggested_rewrite"])
        self.assertNotIn("!", res["suggested_rewrite"]["text"])

    def test_judge_json_strict_parsing(self):
        raw = """```json
        {"scores":{"factual_grounding":5,"voice_consistency":4,"instruction_adherence":5,"concision":4,"anti_fluff":5},"claims":[{"claim":"64 MB","status":"supported","reason":"Matches facts."}],"summary":"Solid draft."}
        ```"""
        parsed = parse_judge_json(raw, self.brand.rubric)
        self.assertAlmostEqual(parsed["weighted_score"], 4.6)
        self.assertEqual(parsed["claims"][0]["status"], "supported")
        # String digits "1".."5" accepted strictly; invalid values rejected
        raw_str = '{"scores":{"factual_grounding":"4","voice_consistency":"5","instruction_adherence":4,"concision":4,"anti_fluff":5}}'
        self.assertEqual(parse_judge_json(raw_str, self.brand.rubric)["scores"]["factual_grounding"], 4)
        with self.assertRaises(ValueError):
            parse_judge_json('{"scores":{"factual_grounding":9}}', self.brand.rubric)
        with self.assertRaises(ValueError):
            parse_judge_json('{"scores":{"factual_grounding":"high"}}', self.brand.rubric)

    def test_calibration_and_blind_pack(self):
        human = [1, 2, 3, 4, 5, 2, 3, 4, 5, 1, 4, 3]
        judge = [1, 2, 3, 4, 5, 2, 3, 4, 4, 1, 4, 3]
        self.assertGreater(cohens_kappa(human, judge, weighted=True), 0.9)
        cal = measure_judge_calibration(human, judge, threshold=0.70)
        self.assertTrue(cal["calibration_passed"])
        # Too few samples cannot claim calibration
        small = measure_judge_calibration([5, 5, 5], [5, 5, 5], threshold=0.70)
        self.assertFalse(small["calibration_passed"])

        cases = [{"id": "c1", "task": "t", "facts": ["f1"]}]
        outputs = {"base": {"c1": "out base"}, "lora": {"c1": "out lora"}}
        packets, key = create_blind_eval_pack(cases, outputs, seed=7)
        self.assertEqual(set(packets[0]["candidates"].keys()), {"A", "B"})
        self.assertEqual(set(key["c1"].values()), {"base", "lora"})


if __name__ == "__main__":
    unittest.main()
