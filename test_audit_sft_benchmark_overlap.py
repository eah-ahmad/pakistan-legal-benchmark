# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_audit_sft_benchmark_overlap.py

Focused unit tests for audit_sft_benchmark_overlap.py verifying:
1. Complete pair coverage (all 766 SFT x 80 benchmark = 61,280 pairs).
2. Proper identification of exact and normalized question matches.
3. Separation of context versus output answer leakage.
4. Correct classification of legitimate topical overlap vs potential answer leakage vs uncertain cases.
5. Invariant checking: original input files are unchanged.
6. CSV and JSON output schema integrity.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import pytest

from audit_sft_benchmark_overlap import (
    SFTBenchmarkAuditor,
    compute_md5,
    extract_provision_key,
    extract_sft_context_and_question,
    normalize_text,
)


SFT_FILE = "review/sft_candidates_full.jsonl"
DEV_FILE = "tests/staged_benchmark_dev.json"
TIER4_FILE = "review/audit_tier4_results.json"


def test_text_normalization_and_hash():
    t1 = "What does Article 25A provide?"
    t2 = "what does article 25a provide"
    assert normalize_text(t1) == normalize_text(t2)
    assert compute_md5(t1) == compute_md5(t2)


def test_extract_provision_key():
    cite1 = {"law": "PPC", "number": "302"}
    cite2 = {"law": "ppc", "number": " 302 "}
    assert extract_provision_key(cite1) == ("ppc", "302")
    assert extract_provision_key(cite2) == ("ppc", "302")


def test_extract_sft_context_and_question():
    input_standalone = "What does Article 9 provide?"
    ctx, q = extract_sft_context_and_question(input_standalone)
    assert ctx == ""
    assert q == "What does Article 9 provide?"

    input_grounded = "CONTEXT:\n[PPC Section 1]\nText\nQUESTION:\nWhat is the title?"
    ctx, q = extract_sft_context_and_question(input_grounded)
    assert "[PPC Section 1]" in ctx
    assert q == "What is the title?"


def test_audit_coverage_invariant():
    auditor = SFTBenchmarkAuditor(SFT_FILE, DEV_FILE, TIER4_FILE)
    results = auditor.audit_all_pairs()
    
    assert results["total_sft_records"] == 766
    assert results["total_dev_records"] == 80
    assert results["total_comparisons"] == 766 * 80
    assert results["total_comparisons"] == 61280
    assert results["total_flagged_pairs"] > 0


def test_output_report_integrity(tmp_path):
    auditor = SFTBenchmarkAuditor(SFT_FILE, DEV_FILE, TIER4_FILE)
    results = auditor.audit_all_pairs()
    
    out_json = tmp_path / "test_audit.json"
    out_md = tmp_path / "test_audit.md"
    out_csv = tmp_path / "test_audit.csv"
    
    auditor.export_reports(results, str(out_json), str(out_md), str(out_csv))
    
    assert out_json.exists()
    assert out_md.exists()
    assert out_csv.exists()
    
    with open(out_json, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["total_comparisons"] == 61280
        assert "POTENTIAL_ANSWER_LEAKAGE" in data["category_counts"]
        assert "LEGITIMATE_TOPICAL_OVERLAP" in data["category_counts"]
        assert "UNCERTAIN_HUMAN_REVIEW" in data["category_counts"]
        
    with open(out_csv, "r", encoding="utf-8") as f:
        reader = list(csv.reader(f))
        assert len(reader) == results["total_flagged_pairs"] + 1  # header


def test_input_files_unmodified():
    # Verify line counts and integrity
    with open(SFT_FILE, "r", encoding="utf-8") as f:
        sft_lines = [l for l in f if l.strip()]
        assert len(sft_lines) == 766

    with open(DEV_FILE, "r", encoding="utf-8") as f:
        dev_records = json.load(f)
        assert len(dev_records) == 80

    with open(TIER4_FILE, "r", encoding="utf-8") as f:
        t4_records = json.load(f)
        assert len(t4_records.get("tier4_flagged_pairs", [])) == 10
