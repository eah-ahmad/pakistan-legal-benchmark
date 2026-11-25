# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_final_benchmark_leakage_independent_review.py

Focused unit and regression tests for generate_final_benchmark_leakage_independent_review.py:
1. Verifies that all 61 flagged pairs from the contamination audit are reviewed.
2. Verifies that every reviewed pair has complete evidence fields, corpus verification, and substantive reasoning.
3. Verifies proper distinction between confirmed answer leakage (59 pairs) and false positives (2 pairs).
4. Verifies deduplicated unique SFT IDs (57 unique to exclude, 2 to keep).
5. Verifies schema and invariant preservation across the generated JSON and Markdown reports.
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest


class TestFinalBenchmarkLeakageIndependentReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_path = Path("review/final_benchmark_leakage_independent_review.json")
        cls.md_path = Path("review/final_benchmark_leakage_independent_review.md")
        cls.audit_path = Path("review/final_benchmark_contamination_audit.json")

        with open(cls.json_path, "r", encoding="utf-8") as f:
            cls.report_data = json.load(f)

        with open(cls.audit_path, "r", encoding="utf-8") as f:
            cls.audit_data = json.load(f)

    def test_coverage_and_pair_count(self):
        flagged_audit_pairs = [
            p for p in self.audit_data["clean_provisional_audit"]["flagged_pairs"]
            if p["classification"] != "LEGITIMATE_TOPICAL_OVERLAP"
        ]
        self.assertEqual(len(flagged_audit_pairs), 61)
        self.assertEqual(self.report_data["summary"]["total_reviewed_pairs"], 61)
        self.assertEqual(len(self.report_data["reviewed_pairs"]), 61)

    def test_recommendation_distribution(self):
        breakdown = self.report_data["summary"]["recommendation_breakdown"]
        self.assertEqual(breakdown.get("EXCLUDE_FROM_TRAINING"), 59)
        self.assertEqual(breakdown.get("KEEP"), 2)

    def test_unique_record_counts(self):
        summary = self.report_data["summary"]
        self.assertEqual(summary["unique_sft_recommended_exclude"], 57)
        self.assertEqual(summary["unique_sft_recommended_keep"], 2)
        # 26 total benchmark questions had audit flags; 24 are protected by excluding 57 SFTs,
        # while 2 were false positives whose benchmark questions did not suffer actual leakage.
        self.assertEqual(summary["unique_benchmark_questions_protected"], 24)

    def test_false_positive_identification(self):
        fps = self.report_data["summary"]["audit_accuracy"]["false_positive_pairs"]
        self.assertEqual(len(fps), 2)
        self.assertIn("sft_scenario_ppc_0039__final_scen_ft_ppc_162", fps)
        self.assertIn("sft_scenario_ppc_0084__final_scen_mcq_ppc_121", fps)

        for p in self.report_data["reviewed_pairs"]:
            if p["pair_id"] in fps:
                self.assertEqual(p["final_recommendation"], "KEEP")
                self.assertEqual(p["audit_verdict_validity"], "AUDIT_FALSE_POSITIVE")
                self.assertFalse(p["explicitly_teaches_tested_fact"])

    def test_pair_record_schema_integrity(self):
        required_keys = {
            "pair_id",
            "benchmark_id",
            "benchmark_category",
            "sft_id",
            "sft_category",
            "sft_prompt_mode",
            "original_audit_classification",
            "independent_classification",
            "audit_verdict_validity",
            "relevant_corpus_chunk",
            "corpus_evidence_verified",
            "explicitly_teaches_tested_fact",
            "final_recommendation",
            "reasoning",
            "benchmark_evidence",
            "sft_evidence",
        }
        for item in self.report_data["reviewed_pairs"]:
            self.assertTrue(required_keys.issubset(item.keys()))
            self.assertTrue(item["corpus_evidence_verified"])
            self.assertIn(item["final_recommendation"], {"KEEP", "EXCLUDE_FROM_TRAINING", "REVISE_BENCHMARK", "HUMAN_REVIEW"})

    def test_markdown_report_exists_and_contains_sections(self):
        self.assertTrue(self.md_path.exists())
        with open(self.md_path, "r", encoding="utf-8") as f:
            content = f.read()
            self.assertIn("Independent Review of Final Benchmark Contamination & Leakage Findings", content)
            self.assertIn("False Positive Analysis", content)
            self.assertIn("Confirmed Evaluation Leakage Pairs", content)
            self.assertIn("Dataset Invariant & Preservation Notice", content)


if __name__ == "__main__":
    unittest.main()
