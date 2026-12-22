"""Integration tests for FastAPI backend and CLI / GitHub Actions PR gate."""

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from voiceqa.api import create_app
from voiceqa.cli import lint_markdown_files, main as cli_main


class ApiAndCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test_voiceqa.db"
        self.client = TestClient(create_app(db_path=self.db_path))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_health_brands_and_dashboard(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        brands = self.client.get("/api/brands").json()["brands"]
        self.assertTrue(any(b["slug"] == "meridian-cloud" for b in brands))
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("VoiceQA", home.text)

    def test_lint_persists_history(self):
        resp = self.client.post(
            "/api/lint",
            json={
                "brand": "meridian-cloud",
                "draft": "mctl v2.6.0 seamlessly unlocks effortless rollouts with zero downsides!",
                "facts": ["mctl v2.6.0 adds --dry-run and requires valid credentials."],
                "include_rewrite": True,
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["passed"])
        self.assertIsNotNone(data["run_id"])
        hist = self.client.get("/api/history?brand=meridian-cloud").json()["runs"]
        self.assertEqual(len(hist), 1)
        self.assertEqual(hist[0]["id"], data["run_id"])

    def test_calibration_endpoint(self):
        resp = self.client.post(
            "/api/calibrate",
            json={
                "human_scores": [1, 2, 3, 4, 5, 1, 2, 3, 4, 5],
                "judge_scores": [1, 2, 3, 4, 5, 1, 2, 3, 4, 5],
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["calibration_passed"])

    def test_cli_flags_bad_changelog_and_allows_clean_doc(self):
        bad_doc = Path("brands/meridian-cloud/docs/CHANGELOG.md")
        rep_bad = lint_markdown_files("meridian-cloud", [bad_doc])
        self.assertFalse(rep_bad["passed"])
        self.assertGreater(rep_bad["blocking_errors"], 0)
        self.assertEqual(cli_main(["lint", "--brand", "meridian-cloud", str(bad_doc)]), 1)

        clean_path = Path(self.tmp.name) / "clean.md"
        clean_path.write_text(
            "# Release Note\n\n"
            "Meridian Collector caps its in-memory ring buffer at 64 MB per pod. "
            "When full, it drops oldest low-priority spans and increments spans_dropped_total. "
            "Disk-backed queueing avoids brief drops, though write latency rises under bursts.\n",
            encoding="utf-8",
        )
        rep_clean = lint_markdown_files("meridian-cloud", [clean_path])
        self.assertTrue(rep_clean["passed"], msg=str(rep_clean))
        self.assertEqual(cli_main(["lint", "--brand", "meridian-cloud", str(clean_path)]), 0)


if __name__ == "__main__":
    unittest.main()
