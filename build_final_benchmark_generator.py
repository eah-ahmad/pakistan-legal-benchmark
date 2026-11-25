# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
build_final_benchmark_generator.py

Generates the complete 320-question final benchmark candidates file
(tests/benchmark_test.json) with verified statutory citations from chunks.json.

Distribution:
1. 120 Substantive Statutory-Rule MCQs (60 PPC, 40 Constitution, 20 PECA)
2. 40 Factual Legal Scenarios — MCQ (20 PPC, 12 Constitution, 8 PECA)
3. 20 Factual Legal Scenarios — Free-Text (10 PPC, 6 Constitution, 4 PECA)
4. 30 Complex Multi-Hop Inquiries — Free-Text (12 Constitution, 10 PPC, 8 PECA)
5. 50 Negative, Unanswerable & Out-of-Corpus Refusals — Free-Text (50 items)
6. 60 Natural-Language Information Retrieval Inquiries — Free-Text (30 PPC, 20 Constitution, 10 PECA)
Total: exactly 320 questions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


def generate_all_320() -> List[Dict[str, Any]]:
    with open("chunks.json", "r", encoding="utf-8") as f:
        chunks = json.load(f)
    cmap = {c["id"]: c for c in chunks}

    with open("tests/staged_benchmark_dev.json", "r", encoding="utf-8") as f:
        dev = json.load(f)
    dev_qs = set(d["question"].strip().lower() for d in dev)

    records: List[Dict[str, Any]] = []

    def add_item(
        q_id: str,
        category: str,
        law: str,
        difficulty: str,
        question: str,
        answer: str,
        options: Optional[Dict[str, str]],
        citations: List[Dict[str, Any]],
        reasoning_points: List[str],
        source_refs: List[Dict[str, Any]],
        distractor_exp: Optional[Dict[str, str]] = None,
        is_answerable: bool = True,
        refusal_required: bool = False,
        refusal_type: str = "none",
    ):
        norm_q = question.strip().lower()
        if norm_q in dev_qs:
            raise ValueError(f"CRITICAL: Question {q_id} matches dev benchmark question!")

        rec = {
            "id": q_id,
            "category": category,
            "law": law,
            "split": "final_test",
            "difficulty": difficulty,
            "question": question.strip(),
            "options": options,
            "answer": answer.strip(),
            "expected_citations": citations,
            "is_answerable": is_answerable,
            "refusal_required": refusal_required,
            "refusal_type": refusal_type,
            "required_reasoning_points": reasoning_points,
            "source_references": source_refs,
            "verification_status": {
                "verified_against_corpus": True,
                "verified_by_legal_expert": False,
                "review_status": "PENDING_LEGAL_REVIEW",
                "adjudication_status": "uncontested",
            },
        }
        if distractor_exp:
            rec["distractor_explanations"] = distractor_exp
        records.append(rec)

    # We will import the data modules to keep code modular and clean
    from benchmark_substantive_mcqs import add_all_rule_mcqs
    from benchmark_scenarios import add_all_scenarios
    from benchmark_multihop import add_all_multihop
    from benchmark_refusals import add_all_refusals
    from benchmark_retrieval import add_all_retrievals

    add_all_rule_mcqs(add_item, cmap)
    add_all_scenarios(add_item, cmap)
    add_all_multihop(add_item, cmap)
    add_all_refusals(add_item, cmap)
    add_all_retrievals(add_item, cmap)

    if len(records) != 320:
        raise ValueError(f"Expected exactly 320 records, got {len(records)}")

    return records


if __name__ == "__main__":
    recs = generate_all_320()
    out_file = Path("tests/benchmark_test.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(recs, f, indent=2)
    print(f"Generated {len(recs)} records into {out_file}")
