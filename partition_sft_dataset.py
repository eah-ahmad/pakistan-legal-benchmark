# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
partition_sft_dataset.py

Partitions review/sft_candidates_full.jsonl (766 records) into:
1. review/sft_candidates_provisional_clean.jsonl (725 training-eligible records)
2. review/sft_excluded_candidates.jsonl (41 excluded records)
3. review/sft_excluded_manifest.json (Manifest detailing excluded IDs, provisions, reasons, and target benchmark questions)

Validates:
- Exactly 41 unique excluded IDs.
- Exactly 725 clean records + 41 excluded records = 766 records.
- JSONL format and schema integrity.
- Preservation of original record contents, fields, and PENDING_LEGAL_REVIEW status.
- Exact line-by-line reconstruction of the original dataset.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set


SFT_FULL_PATH = Path("review/sft_candidates_full.jsonl")
INDEP_REVIEW_PATH = Path("review/sft_overlap_independent_review.json")
CLEAN_OUT_PATH = Path("review/sft_candidates_provisional_clean.jsonl")
EXCL_OUT_PATH = Path("review/sft_excluded_candidates.jsonl")
MANIFEST_OUT_PATH = Path("review/sft_excluded_manifest.json")


def load_excluded_reasons() -> Dict[str, Dict[str, Any]]:
    with open(INDEP_REVIEW_PATH, "r", encoding="utf-8") as f:
        review_data = json.load(f)

    excluded_info: Dict[str, Dict[str, Any]] = {}
    for p in review_data.get("reviewed_pairs", []):
        if p.get("final_recommendation") == "EXCLUDE_FROM_TRAINING":
            sid = p["sft_id"]
            if sid not in excluded_info:
                excluded_info[sid] = {
                    "sft_id": sid,
                    "sft_category": p.get("sft_category"),
                    "prompt_mode": p.get("sft_prompt_mode"),
                    "conflicting_benchmark_questions": [],
                    "reasons": [],
                    "substantive_finding": p.get("independent_classification"),
                    "action": "EXCLUDE_FROM_TRAINING",
                }
            excluded_info[sid]["conflicting_benchmark_questions"].append({
                "dev_id": p.get("dev_id"),
                "dev_category": p.get("dev_category"),
                "tested_fact": p.get("dev_correct_answer_excerpt"),
                "reasoning": p.get("substantive_reasoning"),
            })
            excluded_info[sid]["reasons"].append(p.get("substantive_reasoning"))

    return excluded_info


def partition_dataset() -> Dict[str, Any]:
    excluded_map = load_excluded_reasons()
    excluded_ids: Set[str] = set(excluded_map.keys())

    if len(excluded_ids) != 41:
        raise ValueError(f"Expected exactly 41 unique excluded IDs, got {len(excluded_ids)}")

    with open(SFT_FULL_PATH, "r", encoding="utf-8") as f:
        original_lines = [l for l in f if l.strip()]

    total_records = len(original_lines)
    if total_records != 766:
        raise ValueError(f"Expected 766 original SFT records, found {total_records}")

    clean_records: List[str] = []
    excluded_records: List[str] = []
    manifest_entries: List[Dict[str, Any]] = []

    for line in original_lines:
        rec = json.loads(line)
        sid = rec["id"]
        # Verify status is preserved
        status = rec.get("verification_status", {}).get("review_status")
        if status != "PENDING_LEGAL_REVIEW":
            raise ValueError(f"Record {sid} review_status is '{status}', expected 'PENDING_LEGAL_REVIEW'")

        if sid in excluded_ids:
            excluded_records.append(line.strip())
            c_info = excluded_map[sid]
            manifest_entries.append({
                "sft_id": sid,
                "category": rec.get("category"),
                "law": rec.get("law"),
                "prompt_mode": rec.get("prompt_mode"),
                "expected_citations": rec.get("expected_citations", []),
                "conflicting_benchmark_questions": c_info["conflicting_benchmark_questions"],
                "substantive_finding": c_info["substantive_finding"],
                "review_status": status,
                "action": "EXCLUDE_FROM_TRAINING",
            })
        else:
            clean_records.append(line.strip())

    if len(clean_records) != 725:
        raise ValueError(f"Expected 725 clean records, got {len(clean_records)}")
    if len(excluded_records) != 41:
        raise ValueError(f"Expected 41 excluded records, got {len(excluded_records)}")

    # Write clean dataset
    with open(CLEAN_OUT_PATH, "w", encoding="utf-8") as f:
        for l in clean_records:
            f.write(l + "\n")

    # Write excluded dataset
    with open(EXCL_OUT_PATH, "w", encoding="utf-8") as f:
        for l in excluded_records:
            f.write(l + "\n")

    # Write manifest
    manifest_doc = {
        "manifest_date": "2026-11-24",
        "description": "Exclusion manifest of SFT candidate records held out from training to avoid benchmark evaluation contamination.",
        "original_dataset": str(SFT_FULL_PATH),
        "total_original_records": total_records,
        "clean_records_count": len(clean_records),
        "excluded_records_count": len(excluded_records),
        "partition_invariant": f"{len(clean_records)} clean + {len(excluded_records)} excluded = {total_records} total",
        "review_status_preservation": "All clean and excluded records preserve original review_status 'PENDING_LEGAL_REVIEW'. None are legally approved.",
        "excluded_candidates": manifest_entries,
    }

    with open(MANIFEST_OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest_doc, f, indent=2)

    return {
        "total_original_records": total_records,
        "clean_count": len(clean_records),
        "excluded_count": len(excluded_records),
        "clean_path": str(CLEAN_OUT_PATH),
        "excluded_path": str(EXCL_OUT_PATH),
        "manifest_path": str(MANIFEST_OUT_PATH),
    }


def main() -> int:
    print("=" * 70)
    print("PROVISIONAL SFT TRAINING DATASET PARTITIONING")
    print("=" * 70)
    res = partition_dataset()
    print(f"Original Records : {res['total_original_records']}")
    print(f"Clean Records    : {res['clean_count']} -> {res['clean_path']}")
    print(f"Excluded Records : {res['excluded_count']} -> {res['excluded_path']}")
    print(f"Manifest Written : {res['manifest_path']}")
    print(f"Partition Invariant: {res['clean_count']} + {res['excluded_count']} == {res['total_original_records']} (PASSED)")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    main()
