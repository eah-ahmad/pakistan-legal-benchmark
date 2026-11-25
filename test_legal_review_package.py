"""
Tests for Stage 3.2: Legal Review Package Validation
Author: Muhammad Ahmad, CMS 542432, BSCS-15-D
"""

import json
import csv
from pathlib import Path
import pytest

PACKAGE_DIR = Path("review/legal_review_package")
JSON_PATH = PACKAGE_DIR / "sft_review_records_668.json"
CSV_PATH = PACKAGE_DIR / "sft_review_records_668.csv"
MAP_PATH = PACKAGE_DIR / "sft_review_id_map.json"
SUMMARY_PATH = PACKAGE_DIR / "sft_review_summary.json"
ORIGINAL_JSONL = Path("review/sft_candidates_668_reclassified.jsonl")
SIDECAR_JSONL = Path("review/sft_qwen_metadata_sidecar_668.jsonl")
AMEND_CATALOG = Path("review/amendment_sensitive_catalog_full.json")

def test_files_exist():
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}"
    assert CSV_PATH.exists(), f"Missing {CSV_PATH}"
    assert MAP_PATH.exists(), f"Missing {MAP_PATH}"
    assert SUMMARY_PATH.exists(), f"Missing {SUMMARY_PATH}"

def test_record_counts():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    assert data["total_records"] == 668
    assert len(data["records"]) == 668

    with open(CSV_PATH, encoding="utf-8") as f:
        reader = list(csv.reader(f))
        # Header + 668 records = 669 lines
        assert len(reader) == 669

def test_unique_record_ids():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    ids = [r["record_id"] for r in data["records"]]
    assert len(ids) == len(set(ids)) == 668

def test_round_trip_id_traceability():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    mapping = json.load(open(MAP_PATH, encoding="utf-8"))["mapping"]

    orig_records = [json.loads(line) for line in open(ORIGINAL_JSONL, encoding="utf-8") if line.strip()]
    orig_by_id = {r["id"]: r for r in orig_records}

    sidecar_records = [json.loads(line) for line in open(SIDECAR_JSONL, encoding="utf-8") if line.strip()]
    sidecar_by_id = {r["id"]: r for r in sidecar_records}

    for r in data["records"]:
        rid = r["record_id"]
        assert rid in mapping, f"Missing mapping for {rid}"
        assert rid in orig_by_id, f"Missing in original JSONL: {rid}"
        assert rid in sidecar_by_id, f"Missing in sidecar JSONL: {rid}"

        # Verify Question and Answer preservation
        assert r["question"] == orig_by_id[rid]["input"]
        assert r["proposed_answer"] == orig_by_id[rid]["output"]

def test_amendment_sensitive_prioritization():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    amend_data = json.load(open(AMEND_CATALOG, encoding="utf-8"))
    amend_ids = {r["id"] for r in amend_data["records"]}
    assert len(amend_ids) == 74

    records = data["records"]
    # The first 74 records must all be Tier 1 amendment sensitive
    top_74 = records[:74]
    for r in top_74:
        assert r["priority"] == 1
        assert r["priority_label"] == "HIGH_PRIORITY_AMENDMENT_SENSITIVE"
        assert r["is_amendment_sensitive"] is True
        assert r["record_id"] in amend_ids

    # None outside top 74 should be Tier 1
    for r in records[74:]:
        assert r["priority"] > 1
        assert r["is_amendment_sensitive"] is False

def test_citation_preservation():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    orig_records = {json.loads(line)["id"]: json.loads(line) for line in open(ORIGINAL_JSONL, encoding="utf-8") if line.strip()}

    for r in data["records"]:
        rid = r["record_id"]
        orig_cites = orig_records[rid].get("expected_citations", [])
        review_cites = r["expected_citations"]
        assert len(review_cites) == len(orig_cites)

def test_rubric_schema_completeness():
    data = json.load(open(JSON_PATH, encoding="utf-8"))
    required_rubric_keys = {
        "legal_correctness",
        "citation_accuracy",
        "provision_supports_answer",
        "amendment_current_law_accuracy",
        "missing_qualifications_exceptions",
        "recommendation",
        "corrected_answer",
        "reviewer_comments",
        "reviewer_name",
        "review_date"
    }

    for r in data["records"]:
        rubric = r["review_rubric"]
        assert set(rubric.keys()) == required_rubric_keys
        # All records start pending
        assert r["current_status"] == "PENDING_LEGAL_REVIEW"
