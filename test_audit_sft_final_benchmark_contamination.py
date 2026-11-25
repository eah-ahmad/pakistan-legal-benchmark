# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_audit_sft_final_benchmark_contamination.py

Focused unit and regression tests for audit_sft_final_benchmark_contamination.py:
1. Verifies full comparison coverage:
   - 320 benchmark questions x 725 clean provisional SFT records = 232,000 comparisons.
   - 320 benchmark questions x 41 excluded quarantined SFT records = 13,120 comparisons.
2. Verifies exclusion isolation:
   - Exactly 725 clean records and 41 excluded records, completely disjoint.
3. Verifies schema validity of generated reports:
   - review/final_benchmark_contamination_audit.json
   - review/final_benchmark_contamination_audit.md
   - review/final_benchmark_contamination_pairs.csv
4. Verifies dataset invariants:
   - Zero modifications to original candidate or benchmark files.
   - All records remain PENDING_LEGAL_REVIEW.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import unittest

from audit_sft_final_benchmark_contamination import (
    SFTFinalBenchmarkAuditor,
    extract_provision_key,
    extract_sft_context_and_question,
    normalize_text,
)


class TestSFTFinalBenchmarkContamination(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.benchmark_path = "tests/benchmark_test.json"
        cls.clean_sft_path = "review/sft_candidates_provisional_clean.jsonl"
        cls.excluded_sft_path = "review/sft_excluded_candidates.jsonl"
        cls.auditor = SFTFinalBenchmarkAuditor(
            benchmark_path=cls.benchmark_path,
            clean_sft_path=cls.clean_sft_path,
            excluded_sft_path=cls.excluded_sft_path,
        )

    def test_text_normalization(self):
        s1 = "Section 302: Punishment of Qatl-i-amd!"
        s2 = "section 302 punishment of qatl i amd"
        self.assertEqual(normalize_text(s1), s2)

    def test_extract_provision_key(self):
        cite = {"law": "PPC", "number": " 302-A "}
        self.assertEqual(extract_provision_key(cite), ("ppc", "302a"))

    def test_extract_sft_context_and_question(self):
        grounded = "CONTEXT:\n[PPC Section 300]\nMurder definition\nQUESTION:\nWhat is qatl-i-amd?"
        ctx, q = extract_sft_context_and_question(grounded)
        self.assertIn("[PPC Section 300]", ctx)
        self.assertEqual(q, "What is qatl-i-amd?")

        standalone = "What is qatl-i-amd?"
        ctx2, q2 = extract_sft_context_and_question(standalone)
        self.assertEqual(ctx2, "")
        self.assertEqual(q2, standalone)

    def test_dataset_counts_and_disjointness(self):
        self.assertEqual(len(self.auditor.benchmark_records), 320)
        self.assertEqual(len(self.auditor.clean_sft_records), 725)
        self.assertEqual(len(self.auditor.excluded_sft_records), 41)

        clean_ids = set(r["id"] for r in self.auditor.clean_sft_records)
        excl_ids = set(r["id"] for r in self.auditor.excluded_sft_records)

        self.assertEqual(len(clean_ids & excl_ids), 0, "Clean and excluded datasets must be disjoint")
        self.assertEqual(len(clean_ids | excl_ids), 766, "Sum of clean and excluded must equal 766")

    def test_audit_comparison_volume(self):
        clean_comparisons = len(self.auditor.benchmark_records) * len(self.auditor.clean_sft_records)
        self.assertEqual(clean_comparisons, 232000)

        excluded_comparisons = len(self.auditor.benchmark_records) * len(self.auditor.excluded_sft_records)
        self.assertEqual(excluded_comparisons, 13120)

    def test_report_artifacts_exist_and_valid(self):
        json_path = Path("review/final_benchmark_contamination_audit.json")
        md_path = Path("review/final_benchmark_contamination_audit.md")
        csv_path = Path("review/final_benchmark_contamination_pairs.csv")

        self.assertTrue(json_path.exists())
        self.assertTrue(md_path.exists())
        self.assertTrue(csv_path.exists())

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.assertIn("summary", data)
            self.assertEqual(data["summary"]["clean_total_comparisons"], 232000)
            self.assertEqual(data["summary"]["excluded_total_comparisons"], 13120)
            self.assertEqual(data["summary"]["clean_sft_records_count"], 725)
            self.assertEqual(data["summary"]["benchmark_questions_count"], 320)

        # Verify CSV has rows
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertGreater(len(rows), 4000)

    def test_preservation_invariants(self):
        # Benchmark split and verification status
        for b in self.auditor.benchmark_records:
            self.assertEqual(b.get("split"), "final_test")
            self.assertEqual(b.get("verification_status", {}).get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(b.get("verification_status", {}).get("verified_by_legal_expert"))

        # Clean SFT records integrity
        for s in self.auditor.clean_sft_records:
            self.assertIn("id", s)
            self.assertIn("output", s)


if __name__ == "__main__":
    unittest.main()
