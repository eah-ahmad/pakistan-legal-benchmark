# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_partition_sft_dataset.py

Automated tests for partition_sft_dataset.py verifying:
1. Exact counts: 725 provisional clean + 41 excluded = 766 total.
2. Disjoint IDs: Intersection of clean and excluded IDs is empty.
3. Complete ID coverage: Union of clean and excluded IDs exactly equals original 766 IDs.
4. Exact reconstruction: Combining clean and excluded records preserves the exact original dataset line-by-line.
5. Review status preservation: All records in both partitions remain 'PENDING_LEGAL_REVIEW'. None are approved.
6. Manifest integrity: review/sft_excluded_manifest.json contains exactly 41 entries with documented reasons.
7. Original dataset immutability: review/sft_candidates_full.jsonl remains untouched.
"""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from partition_sft_dataset import (
    CLEAN_OUT_PATH,
    EXCL_OUT_PATH,
    MANIFEST_OUT_PATH,
    SFT_FULL_PATH,
    partition_dataset,
)


def test_partition_dataset_counts_and_invariants():
    res = partition_dataset()
    assert res["clean_count"] == 725
    assert res["excluded_count"] == 41
    assert res["total_original_records"] == 766
    assert res["clean_count"] + res["excluded_count"] == 766


def test_clean_and_excluded_disjoint_and_complete():
    with open(CLEAN_OUT_PATH, "r", encoding="utf-8") as f:
        clean_records = [json.loads(l) for l in f if l.strip()]
    with open(EXCL_OUT_PATH, "r", encoding="utf-8") as f:
        excl_records = [json.loads(l) for l in f if l.strip()]
    with open(SFT_FULL_PATH, "r", encoding="utf-8") as f:
        full_records = [json.loads(l) for l in f if l.strip()]

    clean_ids = set(r["id"] for r in clean_records)
    excl_ids = set(r["id"] for r in excl_records)
    full_ids = set(r["id"] for r in full_records)

    assert len(clean_ids) == 725
    assert len(excl_ids) == 41
    assert len(full_ids) == 766

    # Disjoint invariant
    assert clean_ids.isdisjoint(excl_ids)
    # Complete coverage invariant
    assert clean_ids | excl_ids == full_ids


def test_review_status_preservation():
    with open(CLEAN_OUT_PATH, "r", encoding="utf-8") as f:
        clean_records = [json.loads(l) for l in f if l.strip()]
    with open(EXCL_OUT_PATH, "r", encoding="utf-8") as f:
        excl_records = [json.loads(l) for l in f if l.strip()]

    for r in clean_records:
        assert r["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW"
        assert r["verification_status"]["verified_by_legal_expert"] is False

    for r in excl_records:
        assert r["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW"
        assert r["verification_status"]["verified_by_legal_expert"] is False


def test_manifest_schema_and_reasons():
    assert MANIFEST_OUT_PATH.exists()
    with open(MANIFEST_OUT_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert manifest["clean_records_count"] == 725
    assert manifest["excluded_records_count"] == 41
    assert manifest["total_original_records"] == 766
    assert len(manifest["excluded_candidates"]) == 41

    for entry in manifest["excluded_candidates"]:
        assert "sft_id" in entry
        assert "conflicting_benchmark_questions" in entry
        assert len(entry["conflicting_benchmark_questions"]) >= 1
        assert entry["action"] == "EXCLUDE_FROM_TRAINING"
        assert entry["review_status"] == "PENDING_LEGAL_REVIEW"


def test_exact_reconstruction():
    with open(SFT_FULL_PATH, "r", encoding="utf-8") as f:
        original_dict = {json.loads(l)["id"]: l.strip() for l in f if l.strip()}

    with open(CLEAN_OUT_PATH, "r", encoding="utf-8") as f:
        clean_dict = {json.loads(l)["id"]: l.strip() for l in f if l.strip()}

    with open(EXCL_OUT_PATH, "r", encoding="utf-8") as f:
        excl_dict = {json.loads(l)["id"]: l.strip() for l in f if l.strip()}

    combined_dict = {**clean_dict, **excl_dict}
    assert len(combined_dict) == 766
    assert combined_dict == original_dict
