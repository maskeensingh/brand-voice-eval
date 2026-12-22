"""Phase 6 regression tests: duplicate-warning fixes, non-suppression of distinct
claims, factual-section noise filtering, optional bearer auth, rate limiting,
and pre-parse request body cap.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from voiceqa.api import create_app
from voiceqa.cli import lint_markdown_files
from voiceqa.config import load_brand
from voiceqa.evaluator import evaluate_draft


class Phase6Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.brand = load_brand("meridian-cloud")
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "p6.db"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_overlapping_prohibited_terms_not_double_counted(self):
        # 'seamless' + 'seamlessly' both appear in brand.yaml; word must count ONCE
        draft = "Meridian Collector seamlessly unlocks tracing with zero downsides."
        res = evaluate_draft(self.brand, draft, facts=["Meridian Collector buffers OTLP spans."])
        self.assertEqual([h.lower() for h in res["prohibited_hits"]].count("seamlessly"), 1)

    def test_unverified_numeric_and_sentence_not_duplicated(self):
        draft = (
            "Meridian Collector improves alert latency by 60% and is HIPAA certified. "
            "It buffers spans in memory."
        )
        facts = ["Meridian Collector defaults to a 64 MB in-memory ring buffer."]
        res = evaluate_draft(self.brand, draft, facts=facts)
        unver_claims = [f["claim"].lower() for f in res["factuality"]["findings"] if f["status"] == "unverifiable"]
        # Should NOT emit both '60%' AND 'improves alert latency by 60%' AND full sentence duplicate
        self.assertEqual(sum("60%" in c for c in unver_claims), 1)
        self.assertFalse(any(len(c) > 60 for c in unver_claims))

    def test_feature_contradiction_does_not_swallow_zero_downtime(self):
        brand_ns = load_brand("northstar-api")
        draft = (
            "Dedicated EU routing also supports automatic multi-region failover across US and EU zones "
            "and delivers a seamless migration path with zero downtime!"
        )
        facts = ["Dedicated EU routing does not support automatic multi-region failover across US and EU zones."]
        res = evaluate_draft(brand_ns, draft, facts=facts)
        claims_low = [f["claim"].lower() for f in res["factuality"]["findings"]]
        self.assertTrue(any(f["category"] == "feature_contradiction" for f in res["factuality"]["findings"]))
        self.assertTrue(any("zero downtime" in c for c in claims_low))

    def test_cli_skips_missing_tradeoff_on_factual_reference_sections(self):
        p = Path("eval/validation_unseen/01_api_docs_webhooks.md")
        rep = lint_markdown_files("northstar-api", [p], facts=["Northstar signs webhooks with HMAC-SHA256."])
        for sec in rep["files"][0]["sections"]:
            if sec["heading"] in {"Webhook Delivery Guide", "Dead-Letter Queue"}:
                self.assertFalse(any(w["rule_id"] == "missing_tradeoff" for w in sec["warnings"]))

    def test_optional_bearer_auth_and_rate_limit(self):
        client = TestClient(create_app(db_path=self.db_path, api_key="test-secret-key", rate_limit_per_min=3))
        # /api/health stays open and accurately reports auth_enabled=True
        h = client.get("/api/health")
        self.assertEqual(h.status_code, 200)
        self.assertTrue(h.json()["auth_enabled"])

        # Missing or wrong token -> 401
        self.assertEqual(client.get("/api/brands").status_code, 401)
        self.assertEqual(client.get("/api/brands", headers={"Authorization": "Bearer wrong"}).status_code, 401)

        # Correct token succeeds, then rate limit trips 429
        self.assertEqual(
            client.get("/api/brands", headers={"Authorization": "Bearer test-secret-key"}).status_code,
            200,
        )
        # 4th API request within window hits 429
        r4 = client.get("/api/brands", headers={"Authorization": "Bearer test-secret-key"})
        self.assertEqual(r4.status_code, 429)
        self.assertIn("Retry-After", r4.headers)

    def test_pre_parse_body_size_cap_returns_413(self):
        client = TestClient(create_app(db_path=self.db_path, rate_limit_per_min=100))
        oversized = "x" * (1024 * 1024 + 50)
        resp = client.post(
            "/api/lint",
            content=oversized,
            headers={"Content-Type": "application/json", "Content-Length": str(len(oversized))},
        )
        self.assertEqual(resp.status_code, 413)


if __name__ == "__main__":
    unittest.main()
