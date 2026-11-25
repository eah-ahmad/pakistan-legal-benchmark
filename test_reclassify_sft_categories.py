# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_reclassify_sft_categories.py

Focused unit and regression tests for reclassify_sft_categories.py:
1. Verifies exact record counts (668 base and 668 derived).
2. Verifies that exactly 108 records had their category changed from factual_scenario to statutory_rule.
3. Verifies that the 14 genuine situational scenarios remain categorized as factual_scenario.
4. Verifies field-level immutability across all other fields (id, prompt, output, citations, etc.).
5. Verifies review status PENDING_LEGAL_REVIEW preservation.
6. Verifies report schema and integrity.
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest


class TestReclassifySFTCategories(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_path = Path("review/sft_candidates_final_provisional.jsonl")
        cls.derived_path = Path("review/sft_candidates_668_reclassified.jsonl")
        cls.json_report_path = Path("review/sft_category_reclassification.json")
        cls.md_report_path = Path("review/sft_category_reclassification.md")

        with open(cls.base_path, "r", encoding="utf-8") as f:
            cls.base_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.derived_path, "r", encoding="utf-8") as f:
            cls.derived_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.json_report_path, "r", encoding="utf-8") as f:
            cls.report = json.load(f)

    def test_record_counts(self):
        self.assertEqual(len(self.base_records), 668)
        self.assertEqual(len(self.derived_records), 668)
        self.assertEqual(self.report["total_records"], 668)
        self.assertEqual(self.report["total_reclassified_records"], 108)

    def test_id_uniqueness_and_alignment(self):
        base_ids = [r["id"] for r in self.base_records]
        derived_ids = [r["id"] for r in self.derived_records]

        self.assertEqual(len(base_ids), len(set(base_ids)))
        self.assertEqual(len(derived_ids), len(set(derived_ids)))
        self.assertEqual(base_ids, derived_ids)

    def test_category_distributions(self):
        orig_dist = self.report["original_category_distribution"]
        rev_dist = self.report["revised_category_distribution"]

        self.assertEqual(orig_dist["factual_scenario"], 122)
        self.assertEqual(orig_dist["statutory_rule"], 175)

        self.assertEqual(rev_dist["factual_scenario"], 14)
        self.assertEqual(rev_dist["statutory_rule"], 283)

        # Unaffected categories
        for cat in ["multi_hop", "out_of_corpus", "grounded_qa", "grounded_refusal"]:
            self.assertEqual(orig_dist[cat], rev_dist[cat])

    def test_field_level_immutability(self):
        changed_count = 0
        for b, d in zip(self.base_records, self.derived_records):
            self.assertEqual(b["id"], d["id"])
            for key in b.keys():
                if key == "category":
                    if b[key] != d[key]:
                        self.assertEqual(b[key], "factual_scenario")
                        self.assertEqual(d[key], "statutory_rule")
                        changed_count += 1
                else:
                    self.assertEqual(b[key], d[key], f"Field '{key}' mutated in {b['id']}")

        self.assertEqual(changed_count, 108)

    def test_retained_scenarios_are_genuine(self):
        retained_scenarios = [r for r in self.derived_records if r["category"] == "factual_scenario"]
        self.assertEqual(len(retained_scenarios), 14)
        for s in retained_scenarios:
            self.assertTrue(s["input"].startswith("A situation arises in which:"))

    def test_review_status_preservation(self):
        for r in self.derived_records:
            vs = r.get("verification_status", {})
            self.assertEqual(vs.get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(vs.get("verified_by_legal_expert"))

    def test_reports_exist(self):
        self.assertTrue(self.json_report_path.exists())
        self.assertTrue(self.md_report_path.exists())


if __name__ == "__main__":
    unittest.main()
