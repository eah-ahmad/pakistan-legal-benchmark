# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
partition_final_benchmark_quarantine.py

Implements the second reversible SFT quarantine partition:
Inputs:
- review/sft_candidates_provisional_clean.jsonl (725 records)
- review/final_benchmark_leakage_independent_review.json
- review/final_benchmark_contamination_audit.json

Outputs:
1. review/sft_candidates_final_provisional.jsonl (668 records)
2. review/sft_final_quarantined_57.jsonl (57 records)
3. review/sft_final_quarantine_manifest.json (detailed manifest)

Safeguards & Guarantees:
- Original 725-record file is preserved unchanged.
- Exactly 57 unique SFT IDs excluded.
- The 2 verified false positive scenario records (sft_scenario_ppc_0039 and sft_scenario_ppc_0084) are kept.
- Partition 1 (668) and Partition 2 (57) are strictly disjoint.
- Reconstruction invariant: partition1 + partition2 in original sequence reconstructs the original 725 records exactly.
- Review status invariant: all records retain PENDING_LEGAL_REVIEW (verified_by_legal_expert: false).
- Separate from the previous 41-record quarantine (review/sft_excluded_candidates.jsonl).
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set


def create_final_quarantine():
    input_sft_path = Path("review/sft_candidates_provisional_clean.jsonl")
    review_path = Path("review/final_benchmark_leakage_independent_review.json")
    audit_path = Path("review/final_benchmark_contamination_audit.json")

    output_clean_path = Path("review/sft_candidates_final_provisional.jsonl")
    output_quarantine_path = Path("review/sft_final_quarantined_57.jsonl")
    output_manifest_path = Path("review/sft_final_quarantine_manifest.json")

    # 1. Load independent review and extract the 57 unique IDs
    with open(review_path, "r", encoding="utf-8") as f:
        review_data = json.load(f)

    pairs = review_data["reviewed_pairs"]
    exclude_pairs = [p for p in pairs if p["final_recommendation"] == "EXCLUDE_FROM_TRAINING"]
    keep_pairs = [p for p in pairs if p["final_recommendation"] == "KEEP"]

    # Map SFT ID to leakage details
    sft_to_leakage_info = defaultdict(list)
    for p in exclude_pairs:
        sft_to_leakage_info[p["sft_id"]].append({
            "pair_id": p["pair_id"],
            "benchmark_id": p["benchmark_id"],
            "relevant_corpus_chunk": p.get("relevant_corpus_chunk", ""),
            "original_audit_classification": p.get("original_audit_classification", ""),
            "independent_classification": p.get("independent_classification", ""),
            "tested_benchmark_answer": p.get("benchmark_evidence", {}).get("correct_answer_text", ""),
            "reasoning": p.get("reasoning", ""),
        })

    exclude_id_set: Set[str] = set(sft_to_leakage_info.keys())
    assert len(exclude_id_set) == 57, f"Expected 57 unique exclude IDs, found {len(exclude_id_set)}"

    keep_id_set: Set[str] = set(p["sft_id"] for p in keep_pairs)
    assert len(keep_id_set) == 2, f"Expected 2 keep IDs, found {len(keep_id_set)}"
    assert "sft_scenario_ppc_0039" in keep_id_set
    assert "sft_scenario_ppc_0084" in keep_id_set
    assert len(exclude_id_set & keep_id_set) == 0, "Exclude and keep sets must be disjoint"

    # 2. Read original 725 clean provisional SFT records
    with open(input_sft_path, "r", encoding="utf-8") as f:
        original_records = [json.loads(line) for line in f if line.strip()]

    assert len(original_records) == 725, f"Expected 725 original clean records, found {len(original_records)}"

    # Check that all 57 IDs exist in the 725 records
    orig_id_set = set(r["id"] for r in original_records)
    missing_ids = exclude_id_set - orig_id_set
    assert len(missing_ids) == 0, f"Missing exclude IDs from original 725 dataset: {missing_ids}"

    # 3. Partition records
    final_provisional_clean: List[Dict[str, Any]] = []
    quarantined_57: List[Dict[str, Any]] = []

    for rec in original_records:
        rec_id = rec["id"]
        if rec_id in exclude_id_set:
            quarantined_57.append(rec)
        else:
            final_provisional_clean.append(rec)

    assert len(final_provisional_clean) == 668, f"Expected 668 clean records, got {len(final_provisional_clean)}"
    assert len(quarantined_57) == 57, f"Expected 57 quarantined records, got {len(quarantined_57)}"

    # Disjointness check
    clean_ids = set(r["id"] for r in final_provisional_clean)
    quar_ids = set(r["id"] for r in quarantined_57)
    assert len(clean_ids & quar_ids) == 0, "Partitions must be completely disjoint"
    assert clean_ids | quar_ids == orig_id_set, "Partitions union must equal original 725 set"

    # Write partition 1: review/sft_candidates_final_provisional.jsonl
    with open(output_clean_path, "w", encoding="utf-8") as f:
        for rec in final_provisional_clean:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Write partition 2: review/sft_final_quarantined_57.jsonl
    with open(output_quarantine_path, "w", encoding="utf-8") as f:
        for rec in quarantined_57:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 4. Generate Quarantine Manifest
    manifest_items = []
    for rec in quarantined_57:
        r_id = rec["id"]
        leak_info = sft_to_leakage_info[r_id]
        manifest_items.append({
            "sft_id": r_id,
            "category": rec.get("category", ""),
            "law": rec.get("law", ""),
            "prompt_mode": rec.get("prompt_mode", ""),
            "review_status": rec.get("verification_status", {}).get("review_status", "PENDING_LEGAL_REVIEW"),
            "adjudication_status": rec.get("verification_status", {}).get("adjudication_status", "uncontested"),
            "leakage_pairs_count": len(leak_info),
            "affected_benchmark_questions": sorted(list(set(x["benchmark_id"] for x in leak_info))),
            "relevant_corpus_chunks": sorted(list(set(x["relevant_corpus_chunk"] for x in leak_info))),
            "leakage_details": leak_info,
        })

    manifest_data = {
        "manifest_date": "2026-11-24",
        "quarantine_phase": "FINAL_BENCHMARK_ANSWER_LEAKAGE_QUARANTINE",
        "source_dataset": str(input_sft_path),
        "source_total_count": len(original_records),
        "output_clean_dataset": str(output_clean_path),
        "output_clean_count": len(final_provisional_clean),
        "output_quarantined_dataset": str(output_quarantine_path),
        "output_quarantined_count": len(quarantined_57),
        "audit_sources": {
            "contamination_audit": str(audit_path),
            "independent_review": str(review_path),
        },
        "preserved_false_positives": [
            {
                "sft_id": "sft_scenario_ppc_0039",
                "reason": "Topical statutory overlap with final_scen_ft_ppc_162; candidate contains no scenario facts or burglary characters.",
                "retained_in_partition": str(output_clean_path),
            },
            {
                "sft_id": "sft_scenario_ppc_0084",
                "reason": "Topical statutory overlap with final_scen_mcq_ppc_121; candidate contains no commercial plaza eviction facts.",
                "retained_in_partition": str(output_clean_path),
            },
        ],
        "historical_quarantine_status": {
            "first_quarantine_file": "review/sft_excluded_candidates.jsonl",
            "first_quarantine_count": 41,
            "second_quarantine_file": str(output_quarantine_path),
            "second_quarantine_count": 57,
            "total_quarantined_across_phases": 41 + 57,  # 98
            "final_clean_remaining_from_original_766": 766 - (41 + 57),  # 668
        },
        "quarantined_records": manifest_items,
    }

    with open(output_manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    print("Partition complete:")
    print(f"- Clean final provisional SFT : {len(final_provisional_clean)} -> {output_clean_path}")
    print(f"- Quarantined SFT (57)        : {len(quarantined_57)} -> {output_quarantine_path}")
    print(f"- Quarantine Manifest         : {output_manifest_path}")


if __name__ == "__main__":
    create_final_quarantine()
