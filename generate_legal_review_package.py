"""
Stage 3.2: SFT Dataset Legal Review Package Generator
Author: Muhammad Ahmad, CMS 542432, BSCS-15-D

Generates a structured review package for qualified Pakistani legal reviewers from:
- review/sft_candidates_668_reclassified.jsonl
- review/sft_qwen_metadata_sidecar_668.jsonl
- review/amendment_sensitive_catalog_full.json

Outputs:
- review/legal_review_package/sft_review_records_668.json
- review/legal_review_package/sft_review_records_668.csv
- review/legal_review_package/sft_review_summary.json
- review/legal_review_package/sft_review_id_map.json
"""

import json
import csv
import os
from pathlib import Path
from typing import Dict, Any, List

def generate_legal_review_package():
    base_dir = Path("review/legal_review_package")
    base_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load inputs
    with open("review/sft_candidates_668_reclassified.jsonl", "r", encoding="utf-8") as f:
        sft_records = [json.loads(line) for line in f if line.strip()]

    with open("review/sft_qwen_metadata_sidecar_668.jsonl", "r", encoding="utf-8") as f:
        sidecar_records = {json.loads(line)["id"]: json.loads(line) for line in f if line.strip()}

    with open("review/amendment_sensitive_catalog_full.json", "r", encoding="utf-8") as f:
        amend_catalog = json.load(f)["records"]
        amend_ids = {r["id"]: r for r in amend_catalog}

    assert len(sft_records) == 668, f"Expected 668 SFT records, found {len(sft_records)}"
    assert len(sidecar_records) == 668, f"Expected 668 sidecar records, found {len(sidecar_records)}"

    # 2. Build review records with prioritized sorting & structured rubric
    # Priority tiers:
    # 1: Amendment-sensitive (74 records)
    # 2: Multi-hop reasoning (56 records)
    # 3: Factual scenario application (14 records)
    # 4: Grounded Refusal & Out-of-Corpus (80 + 10 = 90 records)
    # 5: Ordinary statutory rule / grounded QA (remaining 434 records)

    review_records: List[Dict[str, Any]] = []
    id_mapping: Dict[str, Dict[str, Any]] = {}

    for idx, r in enumerate(sft_records):
        rid = r["id"]
        sidecar = sidecar_records[rid]
        is_amendment = rid in amend_ids
        amend_info = amend_ids.get(rid, {})

        cat = r["category"]
        if is_amendment:
            priority = 1
            priority_label = "HIGH_PRIORITY_AMENDMENT_SENSITIVE"
        elif cat == "multi_hop":
            priority = 2
            priority_label = "PRIORITY_MULTI_HOP_REASONING"
        elif cat == "factual_scenario":
            priority = 3
            priority_label = "PRIORITY_FACTUAL_SCENARIO"
        elif cat in ("grounded_refusal", "out_of_corpus"):
            priority = 4
            priority_label = "SPECIAL_REFUSAL_OR_OUT_OF_CORPUS"
        else:
            priority = 5
            priority_label = "ORDINARY_STATUTORY_RULE_OR_QA"

        # Build clean citation summaries
        expected_citations = r.get("expected_citations", [])
        citation_summaries = []
        for c in expected_citations:
            citation_summaries.append({
                "law": c.get("law_name", c.get("law", "")),
                "provision": f"{c.get('provision_type', 'Section')} {c.get('number', '')}",
                "title": c.get("title", ""),
                "chunk_id": c.get("chunk_id", "")
            })

        # Review sheet structure
        review_entry = {
            "record_id": rid,
            "priority": priority,
            "priority_label": priority_label,
            "category": cat,
            "law": r.get("law", ""),
            "prompt_mode": r.get("prompt_mode", ""),
            "is_amendment_sensitive": is_amendment,
            "amendment_scope": amend_info.get("amendment_scope", []),
            "question": r.get("input", ""),
            "instruction": r.get("instruction", ""),
            "proposed_answer": r.get("output", ""),
            "expected_citations": citation_summaries,
            "source_document": r.get("source_document", {}),
            "source_chunks": r.get("metadata", {}).get("source_chunk_ids", []),
            "current_status": r.get("verification_status", {}).get("review_status", "PENDING_LEGAL_REVIEW"),
            "automated_audit_disclaimer": "Automated pipeline and heuristic screening do NOT constitute Pakistani legal approval. All fields below must be adjudicated by a qualified legal expert.",
            # Evaluation Rubric Fields for Legal Reviewer:
            "review_rubric": {
                "legal_correctness": None,           # Options: "CORRECT", "PARTIALLY_CORRECT", "INCORRECT"
                "citation_accuracy": None,           # Options: "ACCURATE", "INACCURATE", "MISSING_PROVISION"
                "provision_supports_answer": None,   # Options: "FULLY_SUPPORTS", "PARTIALLY_SUPPORTS", "DOES_NOT_SUPPORT"
                "amendment_current_law_accuracy": None, # Options: "CURRENT_LAW", "OUTDATED_LAW", "NOT_APPLICABLE"
                "missing_qualifications_exceptions": None, # Options: "NONE", "MINOR_MISSING", "SUBSTANTIAL_EXCEPTION_OMITTED"
                "recommendation": None,              # Options: "ACCEPT", "NEEDS_CORRECTION", "REJECT"
                "corrected_answer": "",              # Text: If correction required
                "reviewer_comments": "",             # Free text notes
                "reviewer_name": "",                 # Name of licensed advocate / legal expert
                "review_date": ""                    # YYYY-MM-DD
            }
        }
        review_records.append(review_entry)

        id_mapping[rid] = {
            "source_jsonl_line": idx + 1,
            "source_file": "review/sft_candidates_668_reclassified.jsonl",
            "sidecar_file": "review/sft_qwen_metadata_sidecar_668.jsonl",
            "priority_tier": priority,
            "category": cat,
            "law": r.get("law", "")
        }

    # Sort review records strictly by priority ascending, then category, then record_id
    review_records.sort(key=lambda x: (x["priority"], x["category"], x["record_id"]))

    # 3. Write structured JSON review package
    json_path = base_dir / "sft_review_records_668.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_records": len(review_records),
            "pipeline_stage": "Stage 3.2 Legal Review Package",
            "statutory_jurisdiction": "Islamic Republic of Pakistan",
            "disclaimer": "Automated checks do NOT constitute legal approval. Review must be executed by qualified Pakistani legal experts.",
            "records": review_records
        }, f, indent=2, ensure_ascii=False)

    # 4. Write CSV sheet for reviewers preferring tabular spreadsheet workflows
    csv_path = base_dir / "sft_review_records_668.csv"
    csv_headers = [
        "record_id",
        "priority",
        "priority_label",
        "category",
        "law",
        "is_amendment_sensitive",
        "amendment_scope",
        "question",
        "proposed_answer",
        "expected_citations",
        "source_chunks",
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
    ]

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(csv_headers)
        for rec in review_records:
            cites_str = " | ".join(f"{c['law']} {c['provision']}: {c['title']}" for c in rec["expected_citations"])
            chunks_str = ", ".join(rec["source_chunks"])
            scopes_str = ", ".join(rec["amendment_scope"])
            writer.writerow([
                rec["record_id"],
                rec["priority"],
                rec["priority_label"],
                rec["category"],
                rec["law"],
                "YES" if rec["is_amendment_sensitive"] else "NO",
                scopes_str,
                rec["question"],
                rec["proposed_answer"],
                cites_str,
                chunks_str,
                "", # legal_correctness
                "", # citation_accuracy
                "", # provision_supports_answer
                "", # amendment_current_law_accuracy
                "", # missing_qualifications_exceptions
                "", # recommendation
                "", # corrected_answer
                "", # reviewer_comments
                "", # reviewer_name
                ""  # review_date
            ])

    # 5. Write ID Mapping
    mapping_path = base_dir / "sft_review_id_map.json"
    with open(mapping_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_records": len(id_mapping),
            "mapping": id_mapping
        }, f, indent=2)

    # 6. Write Review Summary & Tracking Manifest
    from collections import Counter
    priority_counts = Counter(r["priority_label"] for r in review_records)
    cat_counts = Counter(r["category"] for r in review_records)
    law_counts = Counter(r["law"] for r in review_records)

    summary = {
        "total_records_to_review": len(review_records),
        "review_status": "PENDING_LEGAL_REVIEW",
        "verified_by_legal_expert": False,
        "priority_tier_breakdown": dict(priority_counts),
        "category_breakdown": dict(cat_counts),
        "statutory_code_breakdown": dict(law_counts),
        "amendment_sensitive_records_count": sum(1 for r in review_records if r["is_amendment_sensitive"]),
        "progress_tracking": {
            "total": len(review_records),
            "reviewed": 0,
            "pending": len(review_records),
            "accepted": 0,
            "needs_correction": 0,
            "rejected": 0
        },
        "critical_unresolved_statutory_issues": [
            "Federal Constitutional Court powers vs Supreme Court appellate jurisdiction under 27th Amendment (Act XXXII of 2025)",
            "Social Media Protection and Regulatory Authority powers under PECA (Act II of 2025)",
            "Omission of capital punishment under Section 354A PPC via Criminal Laws (Amdt) Act 2025 (Act XXVII of 2025)",
            "Consequential CrPC Schedule II bailability/jurisdiction changes (procedural context)"
        ],
        "compliance_statement": "Automated verification establishes data pipeline integrity only. No record is certified for legal accuracy without review by an advocate qualified to practice in Pakistan."
    }

    summary_path = base_dir / "sft_review_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Generated legal review package in {base_dir}:")
    print(f"  - {json_path.name} ({len(review_records)} records)")
    print(f"  - {csv_path.name} (Tabular spreadsheet view)")
    print(f"  - {mapping_path.name} (Round-trip ID traceability)")
    print(f"  - {summary_path.name} (Progress tracking & metrics)")

if __name__ == "__main__":
    generate_legal_review_package()
