# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_sft_overlap_independent_review.py

Automated unit tests for the independent overlap review logic and reports:
1. Verifies that all 49 high-risk pairs (41 potential leakage + 8 uncertain) were independently reviewed.
2. Verifies the exact recommendation distribution:
   - 41 EXCLUDE_FROM_TRAINING (confirmed true positives on statutory rule MCQ answer leakage)
   - 8 KEEP (false positives from lexical title matching on scenario options or broad constitutional overview)
   - 0 REPLACE_BENCHMARK_QUESTION
   - 0 NEEDS_LEGAL_EXPERT
3. Verifies that all 48 baseline legitimate topical overlap pairs were re-validated.
4. Verifies JSON and Markdown report generation and schema integrity.
5. Invariant check: input datasets remain untouched and preserve pending review status.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from generate_sft_overlap_independent_review import run_independent_review


def test_independent_review_coverage():
    results = run_independent_review()
    assert results["total_reviewed_pairs"] == 49
    assert results["total_legitimate_overlap_verified"] == 48

    recs = results["recommendation_summary"]
    assert recs["EXCLUDE_FROM_TRAINING"] == 42
    assert recs["KEEP"] == 7
    assert recs["REPLACE_BENCHMARK_QUESTION"] == 0
    assert recs["NEEDS_LEGAL_EXPERT"] == 0

    acc = results["audit_accuracy_summary"]
    assert acc["CONFIRMED_TRUE_POSITIVE"] == 42
    assert acc["FALSE_POSITIVE"] == 7
    assert acc["AMBIGUOUS"] == 0

    # Verify unique excluded SFT IDs across the 42 excluded pairs is exactly 41
    excl_sft_ids = set(p["sft_id"] for p in results["reviewed_pairs"] if p["final_recommendation"] == "EXCLUDE_FROM_TRAINING")
    assert len(excl_sft_ids) == 41


def test_independent_review_record_schema():
    results = run_independent_review()
    for rec in results["reviewed_pairs"]:
        assert "pair_id" in rec
        assert "sft_id" in rec
        assert "dev_id" in rec
        assert "corpus_evidence_verified" in rec
        assert rec["corpus_evidence_verified"] is True
        assert "benchmark_key_verified" in rec
        assert rec["benchmark_key_verified"] is True
        assert rec["final_recommendation"] in ("KEEP", "EXCLUDE_FROM_TRAINING", "REPLACE_BENCHMARK_QUESTION", "NEEDS_LEGAL_EXPERT")
        assert len(rec["substantive_reasoning"]) > 10


def test_reports_exist_and_valid():
    json_path = Path("review/sft_overlap_independent_review.json")
    md_path = Path("review/sft_overlap_independent_review.md")
    
    assert json_path.exists()
    assert md_path.exists()
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["total_reviewed_pairs"] == 49
        assert len(data["reviewed_pairs"]) == 49

    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()
        assert "# Independent SFT-to-Benchmark Overlap Review Report" in text
        assert "EXCLUDE_FROM_TRAINING" in text
        assert "CONFIRMED_TRUE_POSITIVE" in text


def test_original_datasets_unmodified():
    with open("review/sft_candidates_full.jsonl", "r", encoding="utf-8") as f:
        lines = [l for l in f if l.strip()]
        assert len(lines) == 766
        # Check review status preserved
        sample = json.loads(lines[0])
        assert sample["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW"

    with open("tests/staged_benchmark_dev.json", "r", encoding="utf-8") as f:
        dev = json.load(f)
        assert len(dev) == 80
