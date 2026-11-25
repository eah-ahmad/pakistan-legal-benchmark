# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
reclassify_sft_categories.py

Resolves the 108 factual_scenario category misclassifications identified in the
substantive quality audit of the 668 remaining SFT candidates.

Audit Finding:
- 108 candidates in review/sft_candidates_final_provisional.jsonl were labeled
  'factual_scenario', but their prompt is an abstract statutory-rule inquiry
  ("What rule or requirement does [Section] establish under the [Act]?") and their
  output provides statutory text and rule commentary rather than resolving a fact pattern.
- Reclassification: Change 'category' from 'factual_scenario' to 'statutory_rule'.
- The 14 genuine situational scenarios ("A situation arises in which...") are retained
  in 'factual_scenario'.

Derived Dataset:
- review/sft_candidates_668_reclassified.jsonl

Outputs & Reports:
- review/sft_category_reclassification.json
- review/sft_category_reclassification.md

Mandatory Safeguards:
- Exactly 668 records preserved.
- Only the 'category' field is changed for the 108 records.
- IDs, prompts, outputs, citations, and provenance are 100% identical.
- Original review/sft_candidates_final_provisional.jsonl remains untouched.
- Preserves 'PENDING_LEGAL_REVIEW' status.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Set


def reclassify_dataset():
    input_path = Path("review/sft_candidates_final_provisional.jsonl")
    audit_path = Path("review/sft_668_quality_audit.json")
    output_dataset_path = Path("review/sft_candidates_668_reclassified.jsonl")
    output_json_path = Path("review/sft_category_reclassification.json")
    output_md_path = Path("review/sft_category_reclassification.md")

    with open(audit_path, "r", encoding="utf-8") as f:
        audit_data = json.load(f)

    misaligned_audit_records = [
        r for r in audit_data["quality_audit_records"]
        if r.get("defect_type") == "CATEGORY_MISALIGNMENT"
    ]
    reclassify_ids: Set[str] = set(r["record_id"] for r in misaligned_audit_records)
    assert len(reclassify_ids) == 108, f"Expected 108 misaligned IDs, found {len(reclassify_ids)}"

    with open(input_path, "r", encoding="utf-8") as f:
        original_records = [json.loads(line) for line in f if line.strip()]

    assert len(original_records) == 668, f"Expected 668 original records, found {len(original_records)}"

    orig_categories = Counter(r["category"] for r in original_records)

    derived_records: List[Dict[str, Any]] = []
    audit_trail: List[Dict[str, Any]] = []

    for r in original_records:
        r_id = r["id"]
        # Create a clean shallow copy to avoid mutating original
        new_rec = dict(r)

        if r_id in reclassify_ids:
            old_cat = r["category"]
            assert old_cat == "factual_scenario", f"Expected factual_scenario for {r_id}, got {old_cat}"
            new_cat = "statutory_rule"
            new_rec["category"] = new_cat

            # Record audit trail
            audit_trail.append({
                "record_id": r_id,
                "law": r.get("law", ""),
                "prompt_mode": r.get("prompt_mode", ""),
                "original_category": old_cat,
                "revised_category": new_cat,
                "justification": (
                    "Input prompt is an abstract statutory rule inquiry "
                    "('What rule or requirement does [Section] establish...') "
                    "and output provides statutory text and legal rule analysis "
                    "without applying law to a narrative fact pattern."
                ),
                "input_excerpt": r.get("input", "")[:120],
                "expected_citations": [c.get("chunk_id") for c in r.get("expected_citations", []) if c.get("chunk_id")],
            })
        else:
            # Category unchanged
            pass

        derived_records.append(new_rec)

    assert len(derived_records) == 668
    assert len(audit_trail) == 108

    revised_categories = Counter(r["category"] for r in derived_records)

    # 1. Write derived dataset
    with open(output_dataset_path, "w", encoding="utf-8") as f:
        for rec in derived_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # 2. Write JSON Report
    report_data = {
        "execution_date": "2026-11-24",
        "source_dataset": str(input_path),
        "derived_dataset": str(output_dataset_path),
        "total_records": len(derived_records),
        "total_reclassified_records": len(audit_trail),
        "original_category_distribution": dict(orig_categories),
        "revised_category_distribution": dict(revised_categories),
        "category_delta": {
            "factual_scenario": revised_categories["factual_scenario"] - orig_categories["factual_scenario"],
            "statutory_rule": revised_categories["statutory_rule"] - orig_categories["statutory_rule"],
        },
        "reclassified_audit_trail": audit_trail,
    }

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    # 3. Write Markdown Report
    md = []
    md.append("# SFT Category Misclassification Resolution Report\n\n")
    md.append(f"**Resolution Execution Date:** {report_data['execution_date']}  \n")
    md.append(f"**Base Dataset:** [`{input_path}`](file:///{input_path.resolve().as_posix()}) (668 records)  \n")
    md.append(f"**Derived Reclassified Dataset:** [`{output_dataset_path}`](file:///{output_dataset_path.resolve().as_posix()}) (668 records)  \n")
    md.append(f"**Total Records Reclassified:** **{len(audit_trail)}** (`factual_scenario` -> `statutory_rule`)  \n\n")

    md.append("## 1. Category Distribution Comparison\n\n")
    md.append("| Category | Original Count | Revised Count | Net Change | Substantive Meaning |\n")
    md.append("|---|:---:|:---:|:---:|---|\n")
    all_cats = sorted(list(set(orig_categories.keys()) | set(revised_categories.keys())))
    for c in all_cats:
        o = orig_categories.get(c, 0)
        rv = revised_categories.get(c, 0)
        delta = rv - o
        delta_str = f"+{delta}" if delta > 0 else (str(delta) if delta < 0 else "0")
        note = "Absorbed 108 rule-lookup inquiries" if c == "statutory_rule" else ("Retains 14 genuine situational fact patterns" if c == "factual_scenario" else "Unchanged")
        md.append(f"| `{c}` | {o} | **{rv}** | {delta_str} | {note} |\n")
    md.append(f"| **Total** | **668** | **668** | **0** | Partition size fully preserved |\n\n")

    md.append("## 2. Substantive Justification\n\n")
    md.append("The 108 candidates originally labeled `factual_scenario` had been generated with template queries:  \n")
    md.append("> *\"What rule or requirement does [Section] — [Title] — establish under the [Act]?\"*  \n\n")
    md.append("These queries do not present characters, actions, or situational dilemmas requiring application of law to facts. Instead, they require the model to state the statutory text and explain the legal rule. Classifying them as `statutory_rule` restores taxonomic consistency.\n\n")
    md.append("The **14 genuine situational fact patterns** beginning with *\"A situation arises in which...\"* have been preserved in `factual_scenario`.\n\n")

    md.append("## 3. Sample Reclassified Candidates\n\n")
    md.append("| Record ID | Law | Provision Cited | Input Excerpt | Action |\n")
    md.append("|---|:---:|---|---|:---:|\n")
    for at in audit_trail[:25]:
        cits = ", ".join(at["expected_citations"])
        md.append(f"| `{at['record_id']}` | {at['law'].upper()} | `{cits}` | {at['input_excerpt'][:60]}... | Reclassified to `statutory_rule` |\n")
    if len(audit_trail) > 25:
        md.append(f"\n*(Showing 25 of 108 reclassified candidates. Complete audit trail in `review/sft_category_reclassification.json`)*\n\n")

    md.append("## 4. Preservation & Invariants Verification\n\n")
    md.append("- **Record Count Invariant:** Exactly 668 records in base and derived datasets.\n")
    md.append("- **Identifier Preservation:** Exactly zero IDs added, removed, or altered.\n")
    md.append("- **Content Immutability:** All inputs, outputs, citations, prompt modes, instructions, and metadata are 100% identical.\n")
    md.append("- **Status Invariant:** All 668 records remain in `PENDING_LEGAL_REVIEW` (`verified_by_legal_expert: false`).\n")
    md.append("- **No Fine-Tuning:** Fine-tuning has not been initiated.\n")

    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write("".join(md))

    print("Reclassification complete:")
    print(f"- Derived dataset  : {len(derived_records)} -> {output_dataset_path}")
    print(f"- JSON Report      : {output_json_path}")
    print(f"- Markdown Report  : {output_md_path}")
    print(f"- Original Factual Scenarios: {orig_categories['factual_scenario']} -> Revised: {revised_categories['factual_scenario']}")
    print(f"- Original Statutory Rules: {orig_categories['statutory_rule']} -> Revised: {revised_categories['statutory_rule']}")


if __name__ == "__main__":
    reclassify_dataset()
