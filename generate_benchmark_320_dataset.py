# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
generate_benchmark_320_dataset.py

Constructs the complete 320-question canonical final evaluation benchmark
for Pakistani Legal QA according to BENCHMARK_EXPANSION_PLAN.md:
1. 120 Substantive Statutory-Rule MCQs (60 PPC, 40 Constitution, 20 PECA)
2. 40 Factual Legal Scenarios (MCQ) (20 PPC, 12 Constitution, 8 PECA)
3. 20 Factual Legal Scenarios (Free-Text) (10 PPC, 6 Constitution, 4 PECA)
4. 30 Complex Multi-Hop Inquiries (Free-Text) (12 Constitution, 10 PPC, 8 PECA)
5. 50 Negative, Unanswerable & Out-of-Corpus Refusals (Free-Text)
6. 60 Natural-Language Information Retrieval Inquiries (30 PPC, 20 Constitution, 10 PECA)
Total: exactly 320 records.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


def create_record(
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
    distractor_explanations: Optional[Dict[str, str]] = None,
    is_answerable: bool = True,
    refusal_required: bool = False,
    refusal_type: str = "none",
) -> Dict[str, Any]:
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
    if distractor_explanations:
        rec["distractor_explanations"] = distractor_explanations
    return rec
