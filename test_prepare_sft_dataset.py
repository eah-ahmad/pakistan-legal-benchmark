# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_prepare_sft_dataset.py

Automated unit and integration tests for prepare_sft_dataset.py:
1. Verifies conversion of all 668 records into valid Qwen2.5 ChatML format.
2. Verifies that every record has exactly three messages: [system, user, assistant].
3. Verifies that all assistant text and bracketed citations are 100% preserved.
4. Verifies 1-to-1 provenance metadata sidecar mapping and preservation of expected citations.
5. Verifies quarantine handling for malformed or missing-field records without silent discard.
6. Verifies full round-trip integrity against the original source dataset.
7. Verifies preservation of PENDING_LEGAL_REVIEW review status.
"""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from prepare_sft_dataset import (
    convert_dataset,
    convert_record_to_chatml,
    validate_source_record,
)


class TestPrepareSFTDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_path = Path("review/sft_candidates_668_reclassified.jsonl")
        cls.chatml_path = Path("review/sft_qwen_chatml_668.jsonl")
        cls.sidecar_path = Path("review/sft_qwen_metadata_sidecar_668.jsonl")
        cls.quarantine_path = Path("review/sft_qwen_quarantine_malformed.jsonl")
        cls.report_path = Path("review/sft_conversion_report.json")

        with open(cls.source_path, "r", encoding="utf-8") as f:
            cls.source_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.chatml_path, "r", encoding="utf-8") as f:
            cls.chatml_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.sidecar_path, "r", encoding="utf-8") as f:
            cls.sidecar_records = [json.loads(line) for line in f if line.strip()]

        with open(cls.report_path, "r", encoding="utf-8") as f:
            cls.report = json.load(f)

    def test_record_counts(self):
        self.assertEqual(len(self.source_records), 668)
        self.assertEqual(len(self.chatml_records), 668)
        self.assertEqual(len(self.sidecar_records), 668)
        self.assertEqual(self.report["total_source_records_read"], 668)
        self.assertEqual(self.report["valid_chatml_records"], 668)
        self.assertEqual(self.report["quarantined_malformed_records"], 0)

    def test_chatml_structure_and_roles(self):
        for cr in self.chatml_records:
            self.assertIn("id", cr)
            self.assertIn("messages", cr)
            msgs = cr["messages"]
            self.assertEqual(len(msgs), 3, f"Record {cr['id']} does not have exactly 3 messages")
            self.assertEqual(msgs[0]["role"], "system")
            self.assertEqual(msgs[1]["role"], "user")
            self.assertEqual(msgs[2]["role"], "assistant")
            self.assertTrue(len(msgs[0]["content"].strip()) > 0)
            self.assertTrue(len(msgs[1]["content"].strip()) > 0)
            self.assertTrue(len(msgs[2]["content"].strip()) > 0)

    def test_citation_and_output_preservation(self):
        src_map = {r["id"]: r for r in self.source_records}
        for cr in self.chatml_records:
            r_id = cr["id"]
            orig = src_map[r_id]

            # System prompt matches instruction
            self.assertEqual(cr["messages"][0]["content"], orig["instruction"].strip())
            # User prompt matches input
            self.assertEqual(cr["messages"][1]["content"], orig["input"].strip())
            # Assistant completion matches output exactly
            self.assertEqual(cr["messages"][2]["content"], orig["output"].strip())

    def test_metadata_sidecar_mapping(self):
        sidecar_map = {r["id"]: r for r in self.sidecar_records}
        self.assertEqual(len(sidecar_map), 668)

        for orig in self.source_records:
            r_id = orig["id"]
            self.assertIn(r_id, sidecar_map)
            sc = sidecar_map[r_id]

            self.assertEqual(sc["category"], orig["category"])
            self.assertEqual(sc["law"], orig["law"])
            self.assertEqual(sc["prompt_mode"], orig["prompt_mode"])
            self.assertEqual(sc["expected_citations"], orig["expected_citations"])
            self.assertEqual(sc["is_answerable"], orig.get("is_answerable", True))
            self.assertEqual(sc["verification_status"], orig["verification_status"])

    def test_review_status_preservation(self):
        for sc in self.sidecar_records:
            vs = sc.get("verification_status", {})
            self.assertEqual(vs.get("review_status"), "PENDING_LEGAL_REVIEW")
            self.assertFalse(vs.get("verified_by_legal_expert"))

    def test_quarantine_handling_for_malformed_records(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_src = Path(tmpdir) / "test_malformed.jsonl"
            tmp_chatml = Path(tmpdir) / "test_chatml.jsonl"
            tmp_sidecar = Path(tmpdir) / "test_sidecar.jsonl"
            tmp_quar = Path(tmpdir) / "test_quar.jsonl"
            tmp_rep = Path(tmpdir) / "test_rep.json"

            # 1 valid record + 1 missing input + 1 missing output + 1 invalid JSON
            valid_rec = dict(self.source_records[0])
            bad_input = dict(self.source_records[1])
            bad_input["input"] = ""
            bad_output = dict(self.source_records[2])
            bad_output["output"] = "   "

            with open(tmp_src, "w", encoding="utf-8") as f:
                f.write(json.dumps(valid_rec) + "\n")
                f.write(json.dumps(bad_input) + "\n")
                f.write(json.dumps(bad_output) + "\n")
                f.write("{invalid_json_line\n")

            rep = convert_dataset(
                source_path=str(tmp_src),
                output_chatml_path=str(tmp_chatml),
                output_sidecar_path=str(tmp_sidecar),
                output_quarantine_path=str(tmp_quar),
                output_report_path=str(tmp_rep),
            )

            self.assertEqual(rep["valid_chatml_records"], 1)
            self.assertEqual(rep["valid_metadata_sidecar_records"], 1)
            self.assertEqual(rep["quarantined_malformed_records"], 3)


if __name__ == "__main__":
    unittest.main()
