"""Targeted regression tests for generalizable factuality & evidence-citation fixes."""

import unittest

from voiceqa.config import load_brand
from voiceqa.evaluator import evaluate_draft
from voiceqa.factuality import assess_factuality


class FactualityRegressionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.northstar = load_brand("northstar-api")

    def test_negative_hipaa_fact_contradicts_positive_draft_claim(self):
        facts = [
            "Northstar enforces a maximum webhook payload size of 64 MB per HTTP POST request.",
            "Northstar does not claim HIPAA certification on the standard self-serve tier.",
        ]
        draft = "Northstar is HIPAA certified for healthcare teams."
        rep = assess_factuality(draft, facts)
        hipaa = [f for f in rep.findings if "hipaa" in f.claim.lower()]
        self.assertEqual(len(hipaa), 1)
        self.assertEqual(hipaa[0].status, "contradicted")
        self.assertEqual(hipaa[0].display_label, "Contradicted")
        self.assertEqual(hipaa[0].source_index, 2)
        self.assertIn("does not claim HIPAA", hipaa[0].source_quote)

    def test_accurate_negative_claim_is_supported(self):
        facts = ["Northstar does not claim HIPAA certification on the standard self-serve tier."]
        draft = "Northstar is not HIPAA certified on the standard self-serve tier."
        rep = assess_factuality(draft, facts)
        hipaa = [f for f in rep.findings if "hipaa" in f.claim.lower()]
        self.assertEqual(len(hipaa), 1)
        self.assertEqual(hipaa[0].status, "supported")
        self.assertEqual(hipaa[0].source_index, 1)

    def test_double_negation_resolves_affirmative_against_negative_fact(self):
        facts = ["Acme Cloud is not SOC 2 certified."]
        draft = "Acme Cloud is not uncertified for SOC 2."
        rep = assess_factuality(draft, facts)
        soc = [f for f in rep.findings if "soc" in f.claim.lower()]
        self.assertEqual(len(soc), 1)
        self.assertEqual(soc[0].status, "contradicted")

    def test_forbidden_claim_never_cites_unrelated_hipaa_fact(self):
        facts = [
            "Northstar enforces a maximum webhook payload size of 64 MB per HTTP POST request.",
            "Northstar does not claim HIPAA certification on the standard self-serve tier.",
        ]
        draft = "Northstar delivers webhooks up to 128 MB with zero downtime and HIPAA certification."
        res = evaluate_draft(
            self.northstar,
            draft,
            facts=facts,
            forbidden_claims=["zero downtime"],
            include_rewrite=False,
        )
        findings = res["factuality"]["findings"]
        zd = [f for f in findings if f["claim"].lower() == "zero downtime"]
        self.assertEqual(len(zd), 1)
        self.assertEqual(zd[0]["display_label"], "Policy Violation")
        self.assertIsNone(zd[0]["source_index"])
        self.assertNotIn("HIPAA", zd[0]["source_quote"])
        # Evaluator emits distinct policy_violation rule_id
        self.assertTrue(any(v["rule_id"] == "policy_violation" for v in res["violations"]))

    def test_ready_status_does_not_support_certified_claim(self):
        facts = ["Platform is SOC 2 ready and working toward formal attestation."]
        draft = "Platform is SOC 2 certified for enterprise buyers."
        rep = assess_factuality(draft, facts)
        soc = [f for f in rep.findings if "soc" in f.claim.lower()]
        self.assertEqual(len(soc), 1)
        self.assertEqual(soc[0].status, "unverifiable")

    def test_unsupported_certification_has_no_source_quote(self):
        facts = ["Webhook payloads cap at 64 MB."]
        draft = "Service is ISO 27001 certified."
        rep = assess_factuality(draft, facts)
        iso = [f for f in rep.findings if "iso" in f.claim.lower()]
        self.assertEqual(len(iso), 1)
        self.assertEqual(iso[0].status, "unverifiable")
        self.assertIsNone(iso[0].source_index)

    def test_numerical_contradiction_with_stemmed_plural_and_ranges(self):
        facts = [
            "Northstar enforces a maximum webhook payload size of 64 MB.",
            "Webhook retry backoff stays between 10-50 ms under normal load.",
        ]
        draft_bad = "Northstar delivers webhooks up to 128 MB with 120 ms retry backoff."
        rep_bad = assess_factuality(draft_bad, facts)
        by_claim = {f.claim.lower(): f for f in rep_bad.findings}
        self.assertEqual(by_claim["128 mb"].status, "contradicted")
        self.assertEqual(by_claim["128 mb"].source_index, 1)
        self.assertEqual(by_claim["120 ms"].status, "contradicted")
        self.assertEqual(by_claim["120 ms"].source_index, 2)

        draft_ok = "Northstar delivers webhooks up to 64 MB with 30 ms retry backoff."
        rep_ok = assess_factuality(draft_ok, facts)
        self.assertEqual(rep_ok.contradicted_count, 0)
        self.assertEqual(rep_ok.unverifiable_count, 0)
        self.assertTrue(all(f.status == "supported" for f in rep_ok.findings))

    def test_product_version_mismatch_flags_unverified_with_citation(self):
        facts = ["Agent v2.4.0 introduces Ed25519 signed manifest verification."]
        draft = "Agent v2.9.0 adds Ed25519 signed manifest verification."
        rep = assess_factuality(draft, facts)
        v = [f for f in rep.findings if f.claim == "v2.9.0"]
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0].status, "unverifiable")
        self.assertEqual(v[0].category, "version_mismatch")
        self.assertEqual(v[0].source_index, 1)
        self.assertIn("v2.4.0", v[0].source_quote)

    def test_partial_conditional_compliance_not_marked_supported(self):
        facts = ["HIPAA compliance is available only on Enterprise plans."]
        draft = "Our platform is HIPAA compliant for all users."
        rep = assess_factuality(draft, facts)
        h = [f for f in rep.findings if "hipaa" in f.claim.lower()]
        self.assertEqual(len(h), 1)
        self.assertEqual(h[0].status, "unverifiable")
        self.assertEqual(h[0].category, "compliance_partial")

    def test_conflicting_compliance_and_numeric_reference_facts(self):
        facts = [
            "CobaltDB is SOC 2 certified.",
            "CobaltDB is not SOC 2 certified in EU regions.",
            "Default API rate limit is 100 req/s per key.",
            "Default API rate limit is 500 req/s per key.",
        ]
        draft = "CobaltDB is SOC 2 certified with a default API rate limit of 100 req/s."
        rep = assess_factuality(draft, facts)
        soc = [f for f in rep.findings if "soc" in f.claim.lower()]
        rate = [f for f in rep.findings if "100" in f.claim]
        self.assertEqual(soc[0].status, "unverifiable")
        self.assertEqual(soc[0].category, "compliance_conflict")
        self.assertEqual(rate[0].status, "unverifiable")
        self.assertEqual(rate[0].category, "conflicting_facts")

    def test_missing_evidence_never_returns_supported(self):
        rep = assess_factuality("Our API is SOC 2 certified and HIPAA compliant.", facts=())
        self.assertEqual(rep.supported_count, 0)
        self.assertEqual(rep.contradicted_count, 0)
        self.assertEqual(rep.unverifiable_count, 2)

    def test_clean_correct_claims_not_blocked(self):
        facts = [
            "Northstar signs webhooks with HMAC-SHA256.",
            "Maximum webhook payload size is 64 MB per HTTP POST request.",
            "Northstar does not support exactly-once delivery; consumers should deduplicate using idempotency key.",
        ]
        draft = (
            "Northstar signs each webhook using HMAC-SHA256 with a 64 MB payload limit per HTTP POST request. "
            "Because delivery is at-least-once rather than exactly-once, deduplicate events via the idempotency key."
        )
        res = evaluate_draft(self.northstar, draft, facts=facts, include_rewrite=False)
        self.assertTrue(res["passed"], msg=str(res["violations"]))
        self.assertEqual(res["factuality"]["contradicted_count"], 0)
        self.assertEqual(res["factuality"]["unverifiable_count"], 0)


if __name__ == "__main__":
    unittest.main()
