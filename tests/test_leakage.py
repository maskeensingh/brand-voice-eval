"""Regression tests for leakage, copying, and cross-split near-duplicate detection."""

import unittest

from voiceqa.leakage import audit_dataset_leakage, check_within_example_leakage


class LeakageTests(unittest.TestCase):
    def test_catches_exact_prompt_target_copy_like_dec16(self):
        resp = (
            "Protocols like TCP and UDP include checksums to detect corruption on the way "
            "across the internet. Calculating one means reading the whole message."
        )
        prompt = f"Write a concise paragraph.\nSource notes: {resp}"
        findings = check_within_example_leakage("ex-1", prompt, resp)
        self.assertTrue(any(f.kind == "exact_copy" and f.severity == "error" for f in findings))

    def test_allows_shared_technical_terminology(self):
        terms = ["Meridian Collector", "OTLP", "ClickHouse", "p99", "Postgres", "TLS 1.3"]
        prompt = (
            "Write a paragraph explaining how Meridian Collector writes OTLP spans to ClickHouse "
            "without slowing Postgres or TLS 1.3 handshakes. Mention p99 impact."
        )
        resp = (
            "Regional ingest buffers shield downstream ClickHouse clusters when bursty services emit "
            "heavy OTLP traffic through Meridian Collector. Separating telemetry from Postgres protects "
            "transactional p99 latency, though TLS 1.3 handshakes still demand predictable CPU headroom."
        )
        findings = check_within_example_leakage("ex-2", prompt, resp, allowed_terms=terms)
        self.assertEqual([f for f in findings if f.severity == "error"], [])

    def test_catches_cross_split_doc_group_leak(self):
        examples = [
            {
                "id": "a",
                "split": "train",
                "doc_group": "same-article",
                "task": "Explain feature X.",
                "facts": ["Fact one alpha.", "Fact two beta."],
                "reference_response": "Completely distinct prose written for the first split about alpha and beta.",
            },
            {
                "id": "b",
                "split": "heldout",
                "doc_group": "same-article",
                "task": "Summarize feature Y.",
                "facts": ["Fact three gamma.", "Fact four delta."],
                "reference_response": "Another unrelated paragraph discussing gamma and delta constraints.",
            },
        ]
        report = audit_dataset_leakage(examples)
        self.assertFalse(report.passed)
        self.assertTrue(any(f.kind == "doc_group_leak" for f in report.findings))

    def test_catches_cross_split_near_duplicate(self):
        examples = [
            {
                "id": "a",
                "split": "train",
                "doc_group": "doc-1",
                "task": "Explain queue flushing.",
                "facts": ["Buffers flush every 10 seconds.", "Old spans drop when full."],
                "reference_response": "Collectors flush buffered telemetry every ten seconds and drop older spans when memory runs tight during bursts.",
            },
            {
                "id": "b",
                "split": "heldout",
                "doc_group": "doc-2",
                "task": "Explain buffer flushing.",
                "facts": ["Queues flush every 10 seconds.", "Oldest items drop under pressure."],
                "reference_response": "Collectors flush buffered telemetry every ten seconds and drop older spans when memory runs tight during spikes.",
            },
        ]
        report = audit_dataset_leakage(examples)
        self.assertFalse(report.passed)
        self.assertTrue(any(f.kind == "cross_split_dup" for f in report.findings))


if __name__ == "__main__":
    unittest.main()
