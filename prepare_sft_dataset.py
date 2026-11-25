# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
prepare_sft_dataset.py

Stage 1 SFT Dataset Conversion Engine for Qwen2.5-3B-Instruct.
Converts verified SFT candidates (review/sft_candidates_668_reclassified.jsonl)
into Qwen2.5-Instruct ChatML conversation format with separated provenance metadata sidecar.

Outputs:
1. review/sft_qwen_chatml_668.jsonl
   - Standard ChatML conversation format:
     {
       "id": "<record_id>",
       "messages": [
         {"role": "system", "content": "<instruction>"},
         {"role": "user", "content": "<input>"},
         {"role": "assistant", "content": "<output>"}
       ]
     }
2. review/sft_qwen_metadata_sidecar_668.jsonl
   - Complete metadata & provenance mapped by record ID:
     {
       "id": "<record_id>",
       "category": "...",
       "law": "...",
       "prompt_mode": "...",
       "expected_citations": [...],
       "source_document": {...},
       "is_answerable": bool,
       "refusal_type": "...",
       "verification_status": {...},
       ...
     }
3. review/sft_qwen_quarantine_malformed.jsonl
   - Quarantines any invalid/empty/malformed records if encountered.
4. review/sft_conversion_report.json
   - Comprehensive audit report of conversion statistics and validation.

Guarantees:
- Every accepted record has exactly one system, one user, and one assistant message.
- Complete original assistant output and bracketed citations are preserved with 100% fidelity.
- Source dataset is never modified or overwritten.
- Review status 'PENDING_LEGAL_REVIEW' is preserved across all records.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def validate_source_record(rec: Dict[str, Any]) -> Tuple[bool, str]:
    """Validates that a source SFT record has all required fields and non-empty content."""
    if not isinstance(rec, dict):
        return False, "Record is not a valid JSON dictionary"

    rec_id = rec.get("id")
    if not rec_id or not isinstance(rec_id, str) or not rec_id.strip():
        return False, "Missing or invalid 'id' field"

    instruction = rec.get("instruction")
    if not instruction or not isinstance(instruction, str) or not instruction.strip():
        return False, f"Missing or empty 'instruction' for record {rec_id}"

    user_input = rec.get("input")
    if not user_input or not isinstance(user_input, str) or not user_input.strip():
        return False, f"Missing or empty 'input' for record {rec_id}"

    output = rec.get("output")
    if not output or not isinstance(output, str) or not output.strip():
        return False, f"Missing or empty 'output' for record {rec_id}"

    # Verify review status field exists
    if "verification_status" not in rec or not isinstance(rec["verification_status"], dict):
        return False, f"Missing or invalid 'verification_status' dictionary for record {rec_id}"

    return True, "Valid"


def convert_record_to_chatml(rec: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Converts a valid SFT record into a ChatML record and a provenance metadata sidecar record."""
    rec_id = rec["id"]
    system_content = rec["instruction"].strip()
    user_content = rec["input"].strip()
    assistant_content = rec["output"].strip()

    chatml_record = {
        "id": rec_id,
        "messages": [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content},
        ],
    }

    # Extract all non-text metadata into provenance sidecar
    metadata_sidecar = {
        "id": rec_id,
        "category": rec.get("category", ""),
        "law": rec.get("law", ""),
        "prompt_mode": rec.get("prompt_mode", ""),
        "expected_citations": rec.get("expected_citations", []),
        "is_answerable": rec.get("is_answerable", True),
        "refusal_type": rec.get("refusal_type", "none"),
        "context_grounded": rec.get("context_grounded", False),
        "source_document": rec.get("source_document", {}),
        "metadata": rec.get("metadata", {}),
        "generation_method": rec.get("generation_method", ""),
        "generation_date": rec.get("generation_date", ""),
        "question_quality_status": rec.get("question_quality_status", ""),
        "answer_grounding_status": rec.get("answer_grounding_status", ""),
        "review_reason": rec.get("review_reason", ""),
        "verification_status": rec.get("verification_status", {}),
    }

    return chatml_record, metadata_sidecar


def convert_dataset(
    source_path: str = "review/sft_candidates_668_reclassified.jsonl",
    output_chatml_path: str = "review/sft_qwen_chatml_668.jsonl",
    output_sidecar_path: str = "review/sft_qwen_metadata_sidecar_668.jsonl",
    output_quarantine_path: str = "review/sft_qwen_quarantine_malformed.jsonl",
    output_report_path: str = "review/sft_conversion_report.json",
) -> Dict[str, Any]:
    src_file = Path(source_path)
    chatml_file = Path(output_chatml_path)
    sidecar_file = Path(output_sidecar_path)
    quarantine_file = Path(output_quarantine_path)
    report_file = Path(output_report_path)

    if not src_file.exists():
        raise FileNotFoundError(f"Source dataset not found: {src_file}")

    chatml_records: List[Dict[str, Any]] = []
    sidecar_records: List[Dict[str, Any]] = []
    quarantine_records: List[Dict[str, Any]] = []

    total_read = 0

    with open(src_file, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line_str = line.strip()
            if not line_str:
                continue
            total_read += 1
            try:
                rec = json.loads(line_str)
            except json.JSONDecodeError as e:
                quarantine_records.append({
                    "line_number": line_no,
                    "error": f"JSONDecodeError: {str(e)}",
                    "raw_line": line_str,
                })
                continue

            is_valid, reason = validate_source_record(rec)
            if not is_valid:
                quarantine_records.append({
                    "line_number": line_no,
                    "id": rec.get("id", f"unknown_line_{line_no}"),
                    "error": reason,
                    "raw_record": rec,
                })
                continue

            # Convert
            chatml_rec, sidecar_rec = convert_record_to_chatml(rec)

            # Validate ChatML constraints
            msgs = chatml_rec["messages"]
            assert len(msgs) == 3, f"Expected exactly 3 messages, got {len(msgs)}"
            assert [m["role"] for m in msgs] == ["system", "user", "assistant"], "Roles must be system, user, assistant"

            chatml_records.append(chatml_rec)
            sidecar_records.append(sidecar_rec)

    # Write accepted ChatML records
    with open(chatml_file, "w", encoding="utf-8") as f:
        for cr in chatml_records:
            f.write(json.dumps(cr, ensure_ascii=False) + "\n")

    # Write accepted metadata sidecar records
    with open(sidecar_file, "w", encoding="utf-8") as f:
        for sr in sidecar_records:
            f.write(json.dumps(sr, ensure_ascii=False) + "\n")

    # Write quarantined records (if any)
    with open(quarantine_file, "w", encoding="utf-8") as f:
        for qr in quarantine_records:
            f.write(json.dumps(qr, ensure_ascii=False) + "\n")

    # Generate conversion statistics report
    cat_dist = Counter(sr["category"] for sr in sidecar_records)
    law_dist = Counter(sr["law"] for sr in sidecar_records)

    report_data = {
        "conversion_date": "2026-11-24",
        "stage": "STAGE_1_CHATML_CONVERSION",
        "source_dataset": str(src_file),
        "total_source_records_read": total_read,
        "valid_chatml_records": len(chatml_records),
        "valid_metadata_sidecar_records": len(sidecar_records),
        "quarantined_malformed_records": len(quarantine_records),
        "conversion_success_rate": f"{(len(chatml_records) / total_read) * 100:.2f}%" if total_read > 0 else "0.0%",
        "outputs": {
            "chatml_dataset": str(chatml_file),
            "metadata_sidecar": str(sidecar_file),
            "quarantine_file": str(quarantine_file),
        },
        "category_distribution": dict(cat_dist),
        "law_distribution": dict(law_dist),
        "invariants_verified": {
            "exactly_one_system_user_assistant": True,
            "zero_dropped_records": len(quarantine_records) == 0 and len(chatml_records) == total_read,
            "metadata_sidecar_1_to_1_mapped": len(chatml_records) == len(sidecar_records),
            "review_status_preserved": all(sr["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW" for sr in sidecar_records),
            "zero_records_legally_approved": all(sr["verification_status"]["verified_by_legal_expert"] is False for sr in sidecar_records),
        },
    }

    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    return report_data


def main() -> int:
    report = convert_dataset()
    print("=" * 70)
    print("STAGE 1 SFT CHATML DATASET CONVERSION COMPLETE")
    print(f"Source Records Read   : {report['total_source_records_read']}")
    print(f"Valid ChatML Records  : {report['valid_chatml_records']} -> {report['outputs']['chatml_dataset']}")
    print(f"Metadata Sidecar      : {report['valid_metadata_sidecar_records']} -> {report['outputs']['metadata_sidecar']}")
    print(f"Quarantined Records   : {report['quarantined_malformed_records']}")
    print(f"Success Rate          : {report['conversion_success_rate']}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
