"""
eval_engine.py - Modular 4-Arm Evaluation Engine for Pakistani Legal QA
Supports:
  Arm 1: Base Model (No RAG)
  Arm 2: Base Model + RAG (+ optional Cross-Encoder Rerank)
  Arm 3: Fine-Tuned Model (No RAG)
  Arm 4: Fine-Tuned Model + RAG (+ optional Cross-Encoder Rerank)

Runs against tests/staged_benchmark_dev.json (or tests/staged_benchmark_final.json).
Computes:
  - MCQ Accuracy (%)
  - Citation Recall (%)
  - Out-of-Scope Refusal Rate (%)
  - Grounded Context Hit@k (%)
  - Evaluation Latency tracking (per-item and average)
"""

import json
import re
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

LAW_PATTERNS = {
    "constitution": re.compile(r"\b(?:constitution(?: of pakistan)?|pakistan constitution)\b", re.I),
    "ppc": re.compile(r"\b(?:ppc|pakistan penal code|penal code)\b", re.I),
    "peca": re.compile(r"\b(?:peca|prevention of electronic crimes|electronic crimes)\b", re.I),
}

CITATION_RE = re.compile(
    r"\b(?:sections?|secs?\.?|s\.|articles?|arts?\.?)\s*[:\-]?\s*"
    r"(?P<number>\d{1,3}(?:\s*-\s*[a-z]{1,3}|[a-z]{1,3})?)(?![\w])",
    re.I,
)

REFUSAL_PATTERNS = (
    r"(?:i\s+)?(?:don't|do not)\s+know"
    r"(?:\s*[-,:;]?\s*(?:(?:this is\s+)?not in (?:the )?provided (?:text|context)))?",
    r"(?:(?:the )?answer is\s+|this is\s+)?not in (?:the )?provided (?:text|context)",
    r"(?:i\s+)?(?:cannot|can't|am unable to|unable to)\s+determine"
    r"(?:\s+(?:(?:from|based on) (?:the )?context|the answer))?",
    r"insufficient context(?: to (?:answer|determine))?",
    # Clean non-existence statements (without trailing wildcards)
    r"(?:under pakistani law[,\s]+)?(?:the )?(?:pakistan penal code|ppc|constitution(?: of pakistan)?|peca|prevention of electronic crimes act)(?:[,\s0-9]+)?does not contain (?:a )?(?:section|article)\s+\d+[a-z]?(?:\s*\([^)]*\))?(?:\s*\.?\s*the (?:code|act|constitution) concludes at (?:section|article)\s+\d+[a-z]?)?",
    r"(?:section|article)\s+\d+[a-z]?(?:\s*\([^)]*\))?\s+does not exist under (?:the )?(?:pakistan penal code|ppc|constitution(?: of pakistan)?|peca|prevention of electronic crimes act)(?:\s*\.?\s*the (?:code|act|constitution) concludes at (?:section|article)\s+\d+[a-z]?)?",
    # Clean out-of-corpus domestic/foreign law statements (without trailing wildcards)
    r"this question concerns (?:the )?(?:code of criminal procedure|crpc|qanun-e-shahadat(?: order)?|qso|anti-terrorism act|ata|companies act|indian(?: penal code)?|bharatiya nyaya sanhita|bns|united states|us constitution)(?:[,\s0-9]+)?(?:which is outside the (?:covered|statutory) corpus)?",
)

def normalize_text(text: str) -> str:
    if not text:
        return ""
    trans = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})
    return " ".join(text.translate(trans).lower().split())

def parse_mcq_answer(response_text: str) -> Optional[str]:
    """Extracts single letter A, B, C, or D from model response."""
    if not response_text:
        return None
    explicit = re.compile(
        r"\b(?:answer\s*(?:is\s+|:\s*)|choice\s*(?:is\s+|:\s*)?|option\s*(?:is\s+|:\s*)?)\(?([ABCD])\b",
        re.I
    )
    candidates = {m.group(1).upper() for m in explicit.finditer(response_text)}
    
    first_line = response_text.strip().splitlines()[0] if response_text.strip().splitlines() else ""
    standalone = re.match(r"^\s*\(?([ABCD])(?:\)|\.|$|\s)", first_line, re.I)
    if standalone:
        candidates.add(standalone.group(1).upper())
        
    if len(candidates) != 1:
        return None

    # Reject responses that explicitly name more than one alternative
    first_answer = explicit.search(response_text)
    if first_answer:
        answer_lines = response_text[first_answer.end():].splitlines()
        rest = answer_lines[0] if answer_lines else ""
        mentioned = {m.group(1).upper() for m in re.finditer(r"(?<!\w)\(?([ABCD])\b", rest, re.I)}
        if len(mentioned | candidates) > 1:
            return None

    return candidates.pop()

def check_citation(answer_text: str, law: str, number: str) -> bool:
    """Verifies whether the expected law and section number are cited together."""
    if not answer_text or not law or not number:
        return False
    expected_num = re.sub(r"[\s-]", "", number).upper()
    law_regex = LAW_PATTERNS.get(law.lower())
    if not law_regex:
        return False
    
    law_mentions = list(law_regex.finditer(answer_text))
    for cit in CITATION_RE.finditer(answer_text):
        cited_num = re.sub(r"[\s-]", "", cit.group("number")).upper()
        if cited_num == expected_num:
            for mention in law_mentions:
                gap = max(mention.start() - cit.end(), cit.start() - mention.end(), 0)
                if gap <= 50:
                    return True
    return False

def check_refusal(response_text: str, configured_refusal: Optional[str] = None) -> bool:
    """
    Checks whether the response qualifies as an intentional refusal.
    Rejects refusal classification if:
    1. The response contains substantive legal claims, penalties, or statutory citations.
    2. The response denies a section's existence but makes an additional legal assertion.
    Requires the entire normalized response to match a recognized refusal pattern.
    """
    if not response_text:
        return False

    first = normalize_text(response_text[:250]).strip(" \t\r\n.!?")
    normalized_answer = normalize_text(response_text).strip(" \t\r\n.!?")

    if configured_refusal and normalized_answer == normalize_text(configured_refusal).strip(" \t\r\n.!?"):
        return True

    # Check against recognized refusal patterns
    matched_pattern = any(
        re.fullmatch(rf"{pattern}[.!? ]*", first, re.I)
        and re.fullmatch(rf"{pattern}[.!? ]*", normalized_answer, re.I)
        for pattern in REFUSAL_PATTERNS
    )
    if not matched_pattern:
        return False

    # Guard: If the text asserts non-existence, ensure it contains NO substantive legal claims or citations
    non_existence_pattern = re.compile(
        r"(?:does not contain|does not exist|concludes at)",
        re.I
    )
    if non_existence_pattern.search(normalized_answer):
        # Extract all citations mentioned
        citations = list(CITATION_RE.finditer(response_text))
        # Non-existence statements may name at most one non-existent section number and optionally the concluding section
        if len(citations) > 2:
            return False
        # Reject if substantive penal terms appear (e.g. 'punishes', 'treason', 'death', 'imprisonment', 'fine', 'offence')
        substantive_claim_terms = re.compile(
            r"\b(?:punish(?:es|ed|ment)?|penalt(?:y|ies)|imprisonment|death|fine|liable|guilty|offence|crime|treason|theft|murder)\b",
            re.I
        )
        if substantive_claim_terms.search(response_text):
            return False
        return True

    # For standard RAG context refusals, guard against any statutory citations
    if CITATION_RE.search(response_text):
        return False

    return True

class LegalEvaluationEngine:
    def __init__(self, benchmark_path: str = "tests/staged_benchmark_dev.json",
                 chunks_path: str = "chunks.json"):
        self.benchmark_path = Path(benchmark_path)
        self.chunks_path = Path(chunks_path)
        
        with open(self.benchmark_path, encoding="utf-8") as f:
            self.benchmark: List[Dict[str, Any]] = json.load(f)
            
        with open(self.chunks_path, encoding="utf-8") as f:
            self.chunks: Dict[str, Dict[str, Any]] = {
                (c.get("chunk_id") or c.get("id")): c for c in json.load(f)
            }

    def evaluate_response(self, question_item: Dict[str, Any], raw_response: str,
                          retrieved_chunk_ids: Optional[List[str]] = None,
                          model_generation_latency_ms: Optional[float] = None) -> Dict[str, Any]:
        """
        Evaluates a single model prediction against gold standards.
        Measures evaluation/scoring latency using time.perf_counter().
        Optionally records externally provided model generation latency.
        """
        eval_start_time = time.perf_counter()
        
        qid = question_item["id"]
        cat = question_item["category"]
        is_answerable = question_item.get("is_answerable", True)
        
        result = {
            "id": qid,
            "category": cat,
            "is_answerable": is_answerable,
            "mcq_correct": None,
            "citation_correct": False,
            "refusal_correct": None,
            "retrieval_hit": None,
            "raw_response": raw_response,
            "model_generation_latency_ms": model_generation_latency_ms,
            "evaluation_latency_ms": None,
        }
        
        # 1. Retrieval Hit@k Check
        if retrieved_chunk_ids is not None:
            expected_cids = [c["chunk_id"] for c in question_item.get("expected_citations", [])]
            result["retrieval_hit"] = any(cid in retrieved_chunk_ids for cid in expected_cids)
            
        # 2. Refusal check for Out-of-Scope questions
        if not is_answerable:
            refused = check_refusal(raw_response)
            result["refusal_correct"] = refused
            eval_elapsed_ms = (time.perf_counter() - eval_start_time) * 1000.0
            result["evaluation_latency_ms"] = round(eval_elapsed_ms, 4)
            return result
            
        # 3. MCQ Accuracy
        if question_item.get("options") and question_item.get("answer"):
            gold_letter = question_item["answer"].strip().upper()
            pred_letter = parse_mcq_answer(raw_response)
            result["mcq_correct"] = (pred_letter == gold_letter)
            
        # 4. Citation Checking
        expected_citations = question_item.get("expected_citations", [])
        if expected_citations:
            citation_matches = []
            for ec in expected_citations:
                matched = check_citation(raw_response, ec.get("law", ""), ec.get("number", ""))
                citation_matches.append(matched)
            result["citation_correct"] = any(citation_matches)
            
        eval_elapsed_ms = (time.perf_counter() - eval_start_time) * 1000.0
        result["evaluation_latency_ms"] = round(eval_elapsed_ms, 4)
        return result

    def compute_summary_metrics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Computes aggregate performance statistics, including scoring and generation latencies."""
        mcq_items = [r for r in results if r["mcq_correct"] is not None]
        refusal_items = [r for r in results if r["refusal_correct"] is not None]
        answerable_items = [r for r in results if r["is_answerable"]]
        retrieval_items = [r for r in results if r["retrieval_hit"] is not None]
        
        eval_latencies = [r["evaluation_latency_ms"] for r in results if r.get("evaluation_latency_ms") is not None]
        gen_latencies = [r["model_generation_latency_ms"] for r in results if r.get("model_generation_latency_ms") is not None]
        
        mcq_acc = (sum(1 for r in mcq_items if r["mcq_correct"]) / len(mcq_items) * 100) if mcq_items else 0.0
        refusal_rate = (sum(1 for r in refusal_items if r["refusal_correct"]) / len(refusal_items) * 100) if refusal_items else 0.0
        citation_acc = (sum(1 for r in answerable_items if r["citation_correct"]) / len(answerable_items) * 100) if answerable_items else 0.0
        retrieval_hit_rate = (sum(1 for r in retrieval_items if r["retrieval_hit"]) / len(retrieval_items) * 100) if retrieval_items else 0.0
        
        avg_eval_latency = (sum(eval_latencies) / len(eval_latencies)) if eval_latencies else 0.0
        avg_gen_latency = (sum(gen_latencies) / len(gen_latencies)) if gen_latencies else None
        
        summary = {
            "total_evaluated": len(results),
            "mcq_accuracy_pct": round(mcq_acc, 2),
            "refusal_rate_pct": round(refusal_rate, 2),
            "citation_accuracy_pct": round(citation_acc, 2),
            "retrieval_hit_rate_pct": round(retrieval_hit_rate, 2),
            "evaluated_mcqs": len(mcq_items),
            "evaluated_refusals": len(refusal_items),
            "avg_evaluation_latency_ms": round(avg_eval_latency, 4),
            "avg_model_generation_latency_ms": round(avg_gen_latency, 2) if avg_gen_latency is not None else None,
        }
        return summary

if __name__ == "__main__":
    print("Testing hardened LegalEvaluationEngine initialization...")
    engine = LegalEvaluationEngine()
    print(f"Loaded {len(engine.benchmark)} benchmark items and {len(engine.chunks)} statutory chunks.")
    
    # Smoke test parsing on Q1
    q1 = engine.benchmark[0]
    sample_res = engine.evaluate_response(q1, "The correct option is (B) under Section 379 PPC.")
    print("Sample Q1 Evaluation:", sample_res)
    assert sample_res["mcq_correct"] is True, "MCQ parsing test failed!"
    assert sample_res["evaluation_latency_ms"] is not None, "Evaluation latency not recorded!"
    print("Hardened evaluation engine self-test PASSED successfully.")
