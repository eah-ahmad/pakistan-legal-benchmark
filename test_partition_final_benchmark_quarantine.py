# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_partition_final_benchmark_quarantine.py

Focused unit and regression tests for the second reversible SFT quarantine partition:
1. Validates exact counts: 668 final clean records, 57 quarantined records (summing to 725).
2. Validates exact ID membership against the independent review recommendations.
3. Validates that clean and quarantined partitions are strictly disjoint (0 overlap).
4. Validates that no duplicate IDs exist within either partition.
5. Validates that the original 725-record file is preserved unchanged and can be reconstructed exactly.
6. Validates that the 2 identified false positives (sft_scenario_ppc_0039 and sft_scenario_ppc_0084) are preserved in the clean partition.
7. Validates that review status PENDING_LEGAL_REVIEW is preserved across all records.
8. Validates manifest schema and record counts.
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest


class TestPartitionFinalBenchmarkQuarantine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig_clean_path = Path("review/sft_candidates_provisional_clean.jsonl")
        cls.final_clean_path = Path("review/sft_candidates_final_provisional.jsonl")
        cls.quarantine_path = Path("review/sft_final_quarantined_57.jsonl")
        cls.manifest_path = Path("review/sft_final_quarantine_manifest.json")
        cls.review_path = Path("review/final_benchmark_leakage_independent_review.json")
        cls.first_quarantine_path = Path("review/sft_excluded_candidates.jsonl")

        with open(cls.orig_clean_path, "r", encoding="utf-8") as f:
            cls.orig_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.final_clean_path, "r", encoding="utf-8") as f:
            cls.clean_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.quarantine_path, "r", encoding="utf-8") as f:
            cls.quar_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.manifest_path, "r", encoding="utf-8") as f:
            cls.manifest = json.load(f)

        with open(cls.review_path, "r", encoding="utf-8") as f:
            cls.review = json.load(f)

    def test_partition_counts(self):
        self.assertEqual(len(self.orig_records), 725)
        self.assertEqual(len(self.clean_records), 668)
        self.assertEqual(len(self.quar_records), 57)
        self.assertEqual(len(self.clean_records) + len(self.quar_records), 725)

    def test_exact_id_membership_and_disjointness(self):
        clean_ids = [r["id"] for r in self.clean_records]
        quar_ids = [r["id"] for r in self.quar_records]

        # No internal duplicates
        self.assertEqual(len(clean_ids), len(set(clean_ids)))
        self.assertEqual(len(quar_ids), len(set(quar_ids)))

        clean_id_set = set(clean_ids)
        quar_id_set = set(quar_ids)

        # Disjoint
        self.assertEqual(len(clean_id_set & quar_id_set), 0)

        # Expected exclude IDs from review
        expected_exclude_ids = set(
            p["sft_id"] for p in self.review["reviewed_pairs"]
            if p["final_recommendation"] == "EXCLUDE_FROM_TRAINING"
        )
        self.assertEqual(quar_id_set, expected_exclude_ids)

    def test_false_positive_preservation(self):
        clean_id_set = set(r["id"] for r in self.clean_records)
        quar_id_set = set(r["id"] for r in self.quar_records)

        self.assertIn("sft_scenario_ppc_0039", clean_id_set)
        self.assertNotIn("sft_scenario_ppc_0039", quar_id_set)

        self.assertIn("sft_scenario_ppc_0084", clean_id_set)
        self.assertNotIn("sft_scenario_ppc_0084", quar_id_set)

    def test_first_quarantine_separation(self):
        with open(self.first_quarantine_path, "r", encoding="utf-8") as f:
            first_quar = [json.loads(line) for line in f if line.strip()]
        first_quar_ids = set(r["id"] for r in first_quar)
        self.assertEqual(len(first_quar_ids), 41)

        second_quar_ids = set(r["id"] for r in self.quar_records)
        self.assertEqual(len(second_quar_ids), 57)

        # First quarantine and second quarantine must be completely disjoint
        self.assertEqual(len(first_quar_ids & second_quar_ids), 0)

    def test_exact_reconstruction(self):
        clean_map = {r["id"]: r for r in self.clean_records}
        quar_map = {r["id"]: r for r in self.quar_records}

        reconstructed = []
        for r in self.orig_records:
            r_id = r["id"]
            if r_id in clean_map:
                reconstructed.append(clean_map[r_id])
            else:
                reconstructed.append(quar_map[r_id])

        self.assertEqual(reconstructed, self.orig_records)

    def test_review_status_preservation(self):
        for r in self.clean_records:
            vs = r.get("verification_status", {})
            self.assertEqual(vs.get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(vs.get("verified_by_legal_expert"))

        for r in self.quar_records:
            vs = r.get("verification_status", {})
            self.assertEqual(vs.get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(vs.get("verified_by_legal_expert"))

    def test_manifest_integrity(self):
        self.assertEqual(self.manifest["source_total_count"], 725)
        self.assertEqual(self.manifest["output_clean_count"], 668)
        self.assertEqual(self.manifest["output_quarantined_count"], 57)
        self.assertEqual(len(self.manifest["quarantined_records"]), 57)
        self.assertEqual(self.manifest["historical_quarantine_status"]["total_quarantined_across_phases"], 98)
        self.assertEqual(self.manifest["historical_quarantine_status"]["final_clean_remaining_from_original_766"], 668)


if __name__ == "__main__":
    unittest.main()
