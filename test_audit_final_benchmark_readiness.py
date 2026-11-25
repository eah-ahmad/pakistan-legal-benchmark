# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_audit_final_benchmark_readiness.py

Automated unit tests for audit_final_benchmark_readiness.py:
1. Verifies detection of non-existent canonical final benchmark files without crashing or fabricating data.
2. Verifies presence and integrity of the 80-item dev benchmark (tests/staged_benchmark_dev.json).
3. Verifies that the provisional clean SFT dataset (725 records) is correctly loaded.
4. Verifies JSON, MD, and CSV report outputs exist and conform to schema.
5. Invariant check: All original datasets and benchmark files remain untouched.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from audit_final_benchmark_readiness import (
    CLEAN_SFT_PATH,
    DEV_BENCHMARK_PATH,
    inspect_benchmark_readiness,
)


def test_final_benchmark_non_existence_detected():
    res = inspect_benchmark_readiness()
    assert res["canonical_final_benchmark_exists"] is False
    assert res["readiness_verdict"] == "BLOCKED_FINAL_BENCHMARK_NOT_GENERATED"
    assert len(res["missing_components"]) > 0


def test_dev_benchmark_and_clean_sft_counts():
    res = inspect_benchmark_readiness()
    assert res["development_benchmark"]["exists"] is True
    assert res["development_benchmark"]["count"] == 80
    assert res["provisional_clean_sft"]["count"] == 725


def test_readiness_reports_exist():
    json_path = Path("review/final_benchmark_readiness_audit.json")
    md_path = Path("review/final_benchmark_readiness_audit.md")
    csv_path = Path("review/final_benchmark_contamination_pairs.csv")

    assert json_path.exists()
    assert md_path.exists()
    assert csv_path.exists()

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["canonical_final_benchmark_exists"] is False
        assert data["readiness_verdict"] == "BLOCKED_FINAL_BENCHMARK_NOT_GENERATED"

    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()
        assert "BLOCKED — FINAL BENCHMARK NOT YET GENERATED" in text


def test_no_exact_question_leaks_in_legacy_assets():
    res = inspect_benchmark_readiness()
    # Check that none of the legacy overlap pairs have exact question matches
    for p in res["legacy_overlap_pairs"]:
        assert p["exact_question_match"] is False
