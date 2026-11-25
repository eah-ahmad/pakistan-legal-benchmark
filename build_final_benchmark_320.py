# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
build_final_benchmark_320.py

Generates the complete canonical 320-item Final Evaluation Benchmark (tests/benchmark_test.json)
strictly adhering to BENCHMARK_EXPANSION_PLAN.md:
- 120 Substantive Statutory-Rule MCQs (60 PPC, 40 Constitution, 20 PECA)
- 40 Factual Legal Scenarios (MCQ) (20 PPC, 12 Constitution, 8 PECA)
- 20 Factual Legal Scenarios (Free-Text) (10 PPC, 6 Constitution, 4 PECA)
- 30 Complex Multi-Hop Inquiries (Free-Text) (12 Constitution, 10 PPC, 8 PECA)
- 50 Negative, Unanswerable & Out-of-Corpus Refusals (Free-Text)
- 60 Natural-Language Information Retrieval Inquiries (30 PPC, 20 Constitution, 10 PECA)
Total: exactly 320 questions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


def generate_benchmark() -> List[Dict[str, Any]]:
    with open("chunks.json", "r", encoding="utf-8") as f:
        chunks = json.load(f)
    chunk_map = {c["id"]: c for c in chunks}

    with open("tests/staged_benchmark_dev.json", "r", encoding="utf-8") as f:
        dev = json.load(f)
    dev_qs = set(d["question"].strip().lower() for d in dev)

    records: List[Dict[str, Any]] = []

    def make_rec(
        q_id: str,
        category: str,
        law: str,
        difficulty: str,
        question: str,
        answer: str,
        options: Optional[Dict[str, str]],
        citations: List[Dict[str, Any]],
        reasoning: List[str],
        source_refs: List[Dict[str, Any]],
        distractor_exp: Optional[Dict[str, str]] = None,
        is_answerable: bool = True,
        refusal_required: bool = False,
        refusal_type: str = "none",
    ) -> Dict[str, Any]:
        norm = question.strip().lower()
        if norm in dev_qs:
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
            "required_reasoning_points": reasoning,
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
        return rec

    # Import specialized builders
    from benchmark_spec_data import (
        get_rule_mcqs,
        get_scenario_mcqs,
        get_scenario_freetext,
        get_multihop_freetext,
        get_refusal_freetext,
        get_retrieval_freetext,
    )

    # 1. 120 Rule MCQs
    rule_mcqs = get_rule_mcqs(chunk_map, make_rec)
    records.extend(rule_mcqs)

    # 2. 40 Scenario MCQs
    scen_mcqs = get_scenario_mcqs(chunk_map, make_rec)
    records.extend(scen_mcqs)

    # 3. 20 Scenario Free-Text
    scen_ft = get_scenario_freetext(chunk_map, make_rec)
    records.extend(scen_ft)

    # 4. 30 Multi-Hop Free-Text
    mhop_ft = get_multihop_freetext(chunk_map, make_rec)
    records.extend(mhop_ft)

    # 5. 50 Negative Refusals
    refusals = get_refusal_freetext(chunk_map, make_rec)
    records.extend(refusals)

    # 6. 60 Retrieval Questions
    retrievals = get_retrieval_freetext(chunk_map, make_rec)
    records.extend(retrievals)

    if len(records) != 320:
        raise ValueError(f"Expected 320 records, got {len(records)}")

    return records


def main() -> int:
    print("=" * 70)
    print("GENERATING 320 CANONICAL FINAL BENCHMARK CANDIDATES")
    print("=" * 70)
    records = generate_benchmark()
    out_path = Path("tests/benchmark_test.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)

    print(f"Successfully serialized {len(records)} benchmark questions to {out_path}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    main()
