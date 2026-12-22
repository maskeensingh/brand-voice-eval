"""Tests for dataset schema, quality gates, provenance, and Meridian Cloud dataset."""

import unittest

from voiceqa.config import load_brand
from voiceqa.dataset import validate_dataset


class DatasetTests(unittest.TestCase):
    def test_meridian_dataset_passes_all_gates(self):
        brand = load_brand("meridian-cloud")
        report = validate_dataset(
            brand.brand_dir / brand.config.dataset_file,
            allowed_terms=brand.config.approved_terms,
            prohibited_terms=brand.config.prohibited_terms,
            use_semantic=False,
        )
        self.assertTrue(report["passed"], msg=str(report))
        self.assertEqual(report["schema_errors"], [])
        self.assertEqual(report["quality_issues"], [])
        self.assertEqual(report["leakage"]["error_count"], 0)
        self.assertLess(report["leakage"]["stats"]["mean_prompt_target_4gram"], 0.15)
        self.assertEqual(report["license_counts"], {"original_synthetic_demo": 48})


if __name__ == "__main__":
    unittest.main()
