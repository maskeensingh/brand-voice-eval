"""Phase 3 tests: negation guard, copying penalty, multi-reviewer calibration,
safe document upload API, blinded review pack privacy, and stress-test suite.
"""

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from voiceqa.api import create_app
from voiceqa.config import load_brand
from voiceqa.evaluator import evaluate_draft
from voiceqa.factuality import assess_factuality
from voiceqa.judge import analyze_multi_reviewer_calibration, build_judge_prompt
from voiceqa.qa_eval import run_qa_stress_test


class Phase3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.brand = load_brand("meridian-cloud")
        self.tmp = tempfile.TemporaryDirectory()
        self.client = TestClient(create_app(db_path=Path(self.tmp.name) / "p3.db"))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_negation_guard_avoids_false_contradiction(self):
        facts = ["Pro plans cap active series at 50,000 per metric name."]
        draft = "Even on Pro plans, Meridian does not offer unlimited metrics; prune ephemeral labels."
        rep = assess_factuality(draft, facts, forbidden_claims=["unlimited metrics"])
        self.assertEqual(rep.contradicted_count, 0)

    def test_severe_fact_copying_penalizes_voice_score(self):
        facts = [
            "On December 2, a VPC peering change routed collector lookups to the public DNS zone instead of the private zone for 9 minutes.",
            "Agents failed TLS hostname verification because internal certificates did not cover the public alias.",
            "Restoring the VPC resolver association ended errors immediately; adding synthetic resolver checks catches future drift earlier.",
        ]
        copied = " ".join(facts)
        res = evaluate_draft(self.brand, copied, facts=facts, include_rewrite=False)
        self.assertLessEqual(res["criterion_scores"]["voice_consistency"], 3.0)
        self.assertTrue(any(v["rule_id"] == "excessive_fact_copying" for v in res["violations"]))

    def test_judge_prompt_has_no_numeric_anchor_in_schema(self):
        p = build_judge_prompt("sample draft", "write note", ["fact 1"], self.brand.rubric)
        self.assertIn('"<integer 1..5>"', p)
        self.assertNotIn('"factual_grounding": 4', p)

    def test_multi_reviewer_calibration_and_disagreements(self):
        ratings = [
            {"case_id": f"c{i}", "candidate_label": "A", "rater_id": "alice", "score": s, "criterion_scores": {"voice_consistency": s}}
            for i, s in enumerate([1, 2, 3, 4, 5, 2, 3, 4, 5, 1])
        ] + [
            {"case_id": f"c{i}", "candidate_label": "A", "rater_id": "bob", "score": s, "criterion_scores": {"voice_consistency": s}}
            for i, s in enumerate([1, 2, 3, 4, 5, 4, 3, 4, 5, 1])  # c5 has spread=2!
        ]
        judge_map = {
            (f"c{i}", "A"): {"overall": s, "voice_consistency": s}
            for i, s in enumerate([1, 2, 3, 4, 5, 3, 3, 4, 5, 1])
        }
        rep = analyze_multi_reviewer_calibration(ratings, judge_by_item=judge_map, threshold=0.70)
        self.assertEqual(rep["unique_reviewers"], 2)
        self.assertEqual(rep["disagreement_count"], 1)
        self.assertEqual(rep["disagreements"][0]["case_id"], "c5")
        self.assertTrue(rep["calibration_passed"])
        self.assertIn("voice_consistency", rep["per_criterion"])
        self.assertIsNotNone(rep["inter_rater"][0]["qwk_ci95"])

    def test_upload_api_validation_and_safety(self):
        # Reject executable extension & path traversal
        bad_ext = self.client.post(
            "/api/lint/upload",
            json={"brand": "meridian-cloud", "filename": "script.py", "content": "print('hi')"},
        )
        self.assertEqual(bad_ext.status_code, 422)

        ok = self.client.post(
            "/api/lint/upload",
            json={
                "brand": "meridian-cloud",
                "filename": "../../docs/release.md",
                "content": "# Release\n\nMeridian Collector caps its ring buffer at 64 MB per pod. Old spans drop when full, trading completeness for stability.",
                "facts": ["Meridian Collector caps its ring buffer at 64 MB per pod."],
            },
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["filename"], "release.md")
        self.assertEqual(ok.json()["sections_checked"], 1)

    def test_review_pack_withholds_answer_key(self):
        resp = self.client.get("/api/review-pack/meridian-cloud-v1")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertIn("instructions", body)
        self.assertNotIn("answer_key", body)
        self.assertNotIn("lora_tuned", str(body["packets"]))
        self.assertNotIn("base_prompted", str(body["packets"]))

        bad = self.client.get("/api/review-pack/..%2F..%2Fetc")
        self.assertIn(bad.status_code, (400, 404))

    def test_stress_test_overall_precision_and_recall(self):
        rep = run_qa_stress_test(output_dir=None)
        self.assertEqual(rep["n"], 36)
        self.assertGreaterEqual(rep["metrics"]["prohibited_term"]["f1"], 0.95)
        self.assertGreaterEqual(rep["metrics"]["overall_flag_fail"]["precision"], 0.95)
        self.assertGreaterEqual(rep["metrics"]["overall_flag_fail"]["recall"], 0.90)


if __name__ == "__main__":
    unittest.main()
