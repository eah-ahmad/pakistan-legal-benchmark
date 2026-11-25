# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_audit_sft_668_quality.py

Focused unit and regression tests for audit_sft_668_quality.py:
1. Verifies that all 668 final provisional SFT candidates are audited.
2. Verifies the audit classification breakdown (560 QUALITY_REVIEW_PASS, 108 NEEDS_LEGAL_REVIEW).
3. Verifies that 0 records have unresolvable QUALITY_DEFECT or missing corpus citations.
4. Verifies the integrity of generated reports:
   - review/sft_668_quality_audit.json
   - review/sft_668_quality_audit.md
   - review/sft_668_quality_issues.csv
5. Verifies dataset invariants:
   - Zero records modified or approved.
   - All records remain in PENDING_LEGAL_REVIEW.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import unittest

from audit_sft_668_quality import SFTQualityAuditor


class TestSFT668QualityAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auditor = SFTQualityAuditor()
        cls.results = cls.auditor.audit_all()
        cls.json_path = Path("review/sft_668_quality_audit.json")
        cls.md_path = Path("review/sft_668_quality_audit.md")
        cls.csv_path = Path("review/sft_668_quality_issues.csv")

    def test_audit_total_count(self):
        self.assertEqual(len(self.results), 668)

    def test_classification_distribution(self):
        cls_counts = {}
        for r in self.results:
            cls_counts[r.classification] = cls_counts.get(r.classification, 0) + 1

        self.assertEqual(cls_counts.get("QUALITY_REVIEW_PASS"), 560)
        self.assertEqual(cls_counts.get("NEEDS_LEGAL_REVIEW"), 108)
        self.assertEqual(cls_counts.get("QUALITY_DEFECT", 0), 0)
        self.assertEqual(cls_counts.get("DUPLICATE_OR_REDUNDANT", 0), 0)
        self.assertEqual(cls_counts.get("INSUFFICIENT_EVIDENCE", 0), 0)

    def test_citation_accuracy(self):
        for r in self.results:
            self.assertEqual(r.citation_accuracy_flag, "VERIFIED")
            for cid in r.cited_chunk_ids:
                self.assertIn(cid, self.auditor.corpus_map)

    def test_question_quality_and_completeness(self):
        for r in self.results:
            self.assertEqual(r.question_quality_flag, "VALID")
            self.assertEqual(r.completeness_flag, "COMPLETE")

    def test_category_misalignment_detection(self):
        flagged = [r for r in self.results if r.classification == "NEEDS_LEGAL_REVIEW"]
        self.assertEqual(len(flagged), 108)
        for f in flagged:
            self.assertEqual(f.category, "factual_scenario")
            self.assertEqual(f.defect_type, "CATEGORY_MISALIGNMENT")
            self.assertIn("What rule or requirement does", f.input_excerpt)

    def test_generated_reports_exist_and_valid(self):
        self.assertTrue(self.json_path.exists())
        self.assertTrue(self.md_path.exists())
        self.assertTrue(self.csv_path.exists())

        with open(self.json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.assertEqual(data["summary"]["total_candidates_audited"], 668)
            self.assertEqual(data["summary"]["flagged_issues_count"], 108)

        with open(self.csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 108)

    def test_dataset_preservation(self):
        for r in self.auditor.records:
            vs = r.get("verification_status", {})
            self.assertEqual(vs.get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(vs.get("verified_by_legal_expert"))


if __name__ == "__main__":
    unittest.main()
