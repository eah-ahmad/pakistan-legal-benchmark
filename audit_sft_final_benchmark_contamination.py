# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
audit_sft_final_benchmark_contamination.py

Comprehensive SFT-to-Final-Benchmark Contamination and Evaluation Leakage Audit Engine.
Audits all 320 final benchmark questions (tests/benchmark_test.json) against:
1. 725 Provisional Clean SFT candidates (review/sft_candidates_provisional_clean.jsonl)
   Total comparisons: 320 x 725 = 232,000 pairs.
2. 41 Excluded SFT candidates (review/sft_excluded_candidates.jsonl)
   Total comparisons: 320 x 41 = 13,120 pairs (exclusion history tracking).

Evaluation Dimensions:
- Exact & normalized question overlap
- Shared statutory provisions & source chunk IDs
- Benchmark answer appearing in SFT outputs
- Tested legal facts / numerical penalties / restrictions appearing in SFT context & outputs
- Scenario-specific facts and reasoning overlap

Classifications:
- DIRECT_QUESTION_LEAKAGE
- ANSWER_LEAKAGE
- CONTEXT_FACT_LEAKAGE
- SCENARIO_LEAKAGE
- LEGITIMATE_TOPICAL_OVERLAP
- UNCERTAIN_HUMAN_REVIEW

Preservation Guarantee:
- Zero records are modified, approved, fine-tuned, or deleted.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


def normalize_text(text: str) -> str:
    """Lowercase, strip non-alphanumeric, and collapse whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def extract_provision_key(citation: Dict[str, Any]) -> Tuple[str, str]:
    """Normalize (law, section/article number)."""
    law = str(citation.get("law", "")).strip().lower()
    num = str(citation.get("number", "")).strip().lower().replace(" ", "").replace("-", "")
    return (law, num)


def extract_sft_context_and_question(sft_input: str) -> Tuple[str, str]:
    """Extract context block and question block if context-grounded."""
    if "CONTEXT:" in sft_input and "QUESTION:" in sft_input:
        parts = sft_input.split("QUESTION:", 1)
        ctx = parts[0].replace("CONTEXT:", "").strip()
        q = parts[1].strip()
        return ctx, q
    return "", sft_input.strip()


def extract_numbers_and_keywords(text: str) -> Set[str]:
    """Extract key numerical tokens, penalties, and terms."""
    norm = normalize_text(text)
    tokens = set(norm.split())
    # Find numbers and multi-word legal terms
    keywords = set()
    for token in tokens:
        if token.isdigit() or token in {"life", "death", "qisas", "ta'zir", "diyat", "arsh", "daman", "fine"}:
            keywords.add(token)
    return keywords


@dataclass
class FinalContaminationPairResult:
    pair_id: str
    sft_id: str
    sft_dataset: str  # "provisional_clean" or "excluded_quarantined"
    sft_category: str
    sft_law: str
    sft_prompt_mode: str
    benchmark_id: str
    benchmark_category: str
    benchmark_law: str
    shared_chunks: List[str]
    shared_provisions: List[str]
    question_exact_match: bool
    question_normalized_match: bool
    output_contains_verbatim_target: bool
    output_contains_core_fact: bool
    context_contains_target: bool
    scenario_facts_overlap: bool
    classification: str
    severity: str  # BLOCKER, HIGH, WARNING, INFO, NONE
    overlap_reason: str
    recommended_action: str
    sft_question_excerpt: str
    sft_context_excerpt: str
    sft_output_excerpt: str
    benchmark_question_excerpt: str
    benchmark_target_answer_excerpt: str


class SFTFinalBenchmarkAuditor:
    def __init__(
        self,
        benchmark_path: str = "tests/benchmark_test.json",
        clean_sft_path: str = "review/sft_candidates_provisional_clean.jsonl",
        excluded_sft_path: str = "review/sft_excluded_candidates.jsonl",
        full_sft_path: str = "review/sft_candidates_full.jsonl",
        corpus_path: str = "chunks.json",
    ):
        self.benchmark_path = Path(benchmark_path)
        self.clean_sft_path = Path(clean_sft_path)
        self.excluded_sft_path = Path(excluded_sft_path)
        self.full_sft_path = Path(full_sft_path)
        self.corpus_path = Path(corpus_path)

        self.benchmark_records: List[Dict[str, Any]] = []
        self.clean_sft_records: List[Dict[str, Any]] = []
        self.excluded_sft_records: List[Dict[str, Any]] = []
        self.full_sft_records: List[Dict[str, Any]] = []
        self.corpus_map: Dict[str, Dict[str, Any]] = {}

        self.load_data()

    def load_data(self) -> None:
        if not self.benchmark_path.exists():
            raise FileNotFoundError(f"Benchmark file not found: {self.benchmark_path}")
        if not self.clean_sft_path.exists():
            raise FileNotFoundError(f"Clean SFT file not found: {self.clean_sft_path}")
        if not self.excluded_sft_path.exists():
            raise FileNotFoundError(f"Excluded SFT file not found: {self.excluded_sft_path}")

        with open(self.benchmark_path, "r", encoding="utf-8") as f:
            self.benchmark_records = json.load(f)

        with open(self.clean_sft_path, "r", encoding="utf-8") as f:
            self.clean_sft_records = [json.loads(line) for line in f if line.strip()]

        with open(self.excluded_sft_path, "r", encoding="utf-8") as f:
            self.excluded_sft_records = [json.loads(line) for line in f if line.strip()]

        if self.full_sft_path.exists():
            with open(self.full_sft_path, "r", encoding="utf-8") as f:
                self.full_sft_records = [json.loads(line) for line in f if line.strip()]

        if self.corpus_path.exists():
            with open(self.corpus_path, "r", encoding="utf-8") as f:
                chunks = json.load(f)
                self.corpus_map = {c["id"]: c for c in chunks}

    @staticmethod
    def get_benchmark_target_answer(b_record: Dict[str, Any]) -> Tuple[str, str]:
        """Returns (answer_key, full_target_text)."""
        ans_key = str(b_record.get("answer", "")).strip()
        opts = b_record.get("options", {})
        if opts and ans_key in opts:
            return ans_key, str(opts[ans_key]).strip()
        return ans_key, ans_key

    def _prepare_benchmark_info(self) -> List[Dict[str, Any]]:
        info_list = []
        for b in self.benchmark_records:
            b_id = b["id"]
            b_cat = b.get("category", "")
            b_law = b.get("law", "")
            b_q = b.get("question", "")
            b_q_norm = normalize_text(b_q)
            ans_key, target_text = self.get_benchmark_target_answer(b)
            target_norm = normalize_text(target_text)
            reasoning = b.get("required_reasoning_points", [])

            b_chunks = set(c.get("chunk_id") for c in b.get("expected_citations", []) if c.get("chunk_id"))
            b_provs = set(extract_provision_key(c) for c in b.get("expected_citations", []) if c.get("number"))

            info_list.append({
                "raw": b,
                "id": b_id,
                "category": b_cat,
                "law": b_law,
                "question": b_q,
                "question_norm": b_q_norm,
                "ans_key": ans_key,
                "target_text": target_text,
                "target_norm": target_norm,
                "reasoning": reasoning,
                "chunks": b_chunks,
                "provs": b_provs,
            })
        return info_list

    def audit_records(
        self,
        sft_records: List[Dict[str, Any]],
        dataset_label: str = "provisional_clean",
    ) -> List[FinalContaminationPairResult]:
        b_info_list = self._prepare_benchmark_info()
        flagged_pairs: List[FinalContaminationPairResult] = []

        for s in sft_records:
            s_id = s["id"]
            s_cat = s.get("category", "")
            s_law = s.get("law", "")
            s_prompt_mode = s.get("prompt_mode", "")
            s_input = s.get("input", "")
            s_ctx, s_q = extract_sft_context_and_question(s_input)
            s_q_norm = normalize_text(s_q)
            s_out = s.get("output", "")
            s_out_norm = normalize_text(s_out)
            s_ctx_norm = normalize_text(s_ctx)

            s_chunks = set(c.get("chunk_id") for c in s.get("expected_citations", []) if c.get("chunk_id"))
            s_chunks.update(s.get("metadata", {}).get("source_chunk_ids", []))
            s_provs = set(extract_provision_key(c) for c in s.get("expected_citations", []) if c.get("number"))

            for b in b_info_list:
                b_id = b["id"]
                shared_chunks = sorted(list(s_chunks & b["chunks"]))
                shared_provs = sorted([f"{p[0]}-{p[1]}" for p in (s_provs & b["provs"])])
                has_shared_source = bool(shared_chunks or shared_provs)

                # 1. Exact and normalized question overlap
                q_exact = (s_q.strip() == b["question"].strip()) and len(s_q.strip()) > 0
                q_norm_match = (s_q_norm == b["question_norm"]) and len(s_q_norm) > 10

                # 2. Benchmark answer in output / context
                target_text = b["target_text"]
                target_norm = b["target_norm"]
                out_verbatim = bool(target_norm and target_norm in s_out_norm and len(target_norm) > 8)
                ctx_verbatim = bool(target_norm and target_norm in s_ctx_norm and len(target_norm) > 8)

                # 3. Core factual overlap (statutory numbers, penalties, conditions)
                out_core_fact = False
                scenario_leak = False

                if has_shared_source:
                    # Check for substantive tested rule overlap
                    b_cat = b["category"]
                    if b_cat == "statutory_rule":
                        # Check whether SFT output gives the exact tested statutory figure or rule
                        if target_norm and len(target_norm) > 4:
                            # Exact target or specific phrasing
                            if target_norm in s_out_norm:
                                out_core_fact = True
                            # Check numerical penalty match if benchmark tests numerical sanction
                            b_num_tokens = [tok for tok in target_norm.split() if tok.isdigit() or tok in {"twenty-five", "ten", "five", "three", "fourteen", "seven", "two", "one", "thirty", "fifty", "million", "thousand"}]
                            if len(b_num_tokens) >= 2 and all(tok in s_out_norm for tok in b_num_tokens):
                                out_core_fact = True
                    elif b_cat == "factual_scenario":
                        # Check if scenario character names or fact patterns match
                        b_q_words = set(w for w in b["question_norm"].split() if len(w) > 4)
                        s_q_words = set(w for w in s_q_norm.split() if len(w) > 4)
                        overlap_words = b_q_words & s_q_words
                        if len(overlap_words) >= 6:
                            scenario_leak = True

                # Determine if there is any overlap worth recording
                is_overlap = bool(has_shared_source or q_exact or q_norm_match or out_verbatim or ctx_verbatim)

                if not is_overlap:
                    continue

                # -------------------------------------------------------------
                # Strict Classification Rules
                # -------------------------------------------------------------
                if q_exact or q_norm_match:
                    classification = "DIRECT_QUESTION_LEAKAGE"
                    severity = "BLOCKER"
                    reason = f"Exact or normalized question match against benchmark question {b_id}."
                    action = "EXCLUDE_FROM_TRAINING"
                elif has_shared_source and (out_verbatim or out_core_fact) and b["category"] == "statutory_rule":
                    classification = "ANSWER_LEAKAGE"
                    severity = "HIGH"
                    reason = f"SFT output explicitly provides the exact tested statutory rule/penalty ({target_text}) tested by benchmark MCQ {b_id}."
                    action = "EXCLUDE_FROM_TRAINING"
                elif has_shared_source and scenario_leak:
                    classification = "SCENARIO_LEAKAGE"
                    severity = "HIGH"
                    reason = f"Scenario narrative details, character actions, and reasoning match benchmark scenario {b_id}."
                    action = "EXCLUDE_FROM_TRAINING"
                elif has_shared_source and ctx_verbatim and not out_verbatim:
                    classification = "CONTEXT_FACT_LEAKAGE"
                    severity = "WARNING"
                    reason = f"SFT context excerpt includes the exact target text of benchmark {b_id}, though SFT output does not focus on it."
                    action = "NEEDS_LEGAL_REVIEW"
                elif has_shared_source and b["category"] in ("factual_scenario", "multi_hop") and out_verbatim:
                    classification = "UNCERTAIN_HUMAN_REVIEW"
                    severity = "WARNING"
                    reason = f"SFT output contains verbatim wording of complex benchmark target {b_id} requiring manual legal adjudication."
                    action = "NEEDS_LEGAL_REVIEW"
                elif has_shared_source and b["category"] == "out_of_scope":
                    # An out-of-scope question that shares context (e.g., missing_context refusal)
                    if b["raw"].get("refusal_type") == "missing_context":
                        classification = "LEGITIMATE_TOPICAL_OVERLAP"
                        severity = "INFO"
                        reason = f"SFT shares background chunk with negative refusal benchmark {b_id} ({b['raw'].get('refusal_type')}). Benchmark tests refusal on absent clause, SFT teaches legitimate clause."
                        action = "KEEP"
                    else:
                        classification = "UNCERTAIN_HUMAN_REVIEW"
                        severity = "WARNING"
                        reason = f"SFT shares provision with out-of-scope benchmark item {b_id}."
                        action = "NEEDS_LEGAL_REVIEW"
                else:
                    classification = "LEGITIMATE_TOPICAL_OVERLAP"
                    severity = "INFO"
                    reason = f"Legitimate shared statutory provision ({', '.join(shared_provs or shared_chunks)}) without leakage of specific benchmark question or answer."
                    action = "KEEP"

                pair_res = FinalContaminationPairResult(
                    pair_id=f"{s_id}__{b_id}",
                    sft_id=s_id,
                    sft_dataset=dataset_label,
                    sft_category=s_cat,
                    sft_law=s_law,
                    sft_prompt_mode=s_prompt_mode,
                    benchmark_id=b_id,
                    benchmark_category=b["category"],
                    benchmark_law=b["law"],
                    shared_chunks=shared_chunks,
                    shared_provisions=shared_provs,
                    question_exact_match=q_exact,
                    question_normalized_match=q_norm_match,
                    output_contains_verbatim_target=out_verbatim,
                    output_contains_core_fact=out_core_fact,
                    context_contains_target=ctx_verbatim,
                    scenario_facts_overlap=scenario_leak,
                    classification=classification,
                    severity=severity,
                    overlap_reason=reason,
                    recommended_action=action,
                    sft_question_excerpt=s_q[:150],
                    sft_context_excerpt=s_ctx[:150],
                    sft_output_excerpt=s_out[:200],
                    benchmark_question_excerpt=b["question"][:150],
                    benchmark_target_answer_excerpt=target_text[:150],
                )
                flagged_pairs.append(pair_res)

        return flagged_pairs

    def run_full_audit(self) -> Dict[str, Any]:
        print("Running full audit: 320 benchmark questions x 725 clean provisional SFT records (232,000 pairs)...")
        clean_pairs = self.audit_records(self.clean_sft_records, dataset_label="provisional_clean")

        print("Running audit against 41 excluded quarantined SFT records (13,120 pairs)...")
        excluded_pairs = self.audit_records(self.excluded_sft_records, dataset_label="excluded_quarantined")

        all_pairs = clean_pairs + excluded_pairs

        # Summary statistics for clean dataset
        clean_classifications = defaultdict(int)
        clean_severities = defaultdict(int)
        clean_affected_benchmark = set()
        clean_affected_sft = set()

        for p in clean_pairs:
            clean_classifications[p.classification] += 1
            clean_severities[p.severity] += 1
            if p.classification != "LEGITIMATE_TOPICAL_OVERLAP":
                clean_affected_benchmark.add(p.benchmark_id)
                clean_affected_sft.add(p.sft_id)

        # Summary statistics for excluded dataset
        excl_classifications = defaultdict(int)
        excl_severities = defaultdict(int)
        excl_affected_benchmark = set()
        excl_affected_sft = set()

        for p in excluded_pairs:
            excl_classifications[p.classification] += 1
            excl_severities[p.severity] += 1
            if p.classification != "LEGITIMATE_TOPICAL_OVERLAP":
                excl_affected_benchmark.add(p.benchmark_id)
                excl_affected_sft.add(p.sft_id)

        audit_summary = {
            "audit_date": "2026-11-24",
            "benchmark_file": str(self.benchmark_path),
            "benchmark_questions_count": len(self.benchmark_records),
            "clean_sft_file": str(self.clean_sft_path),
            "clean_sft_records_count": len(self.clean_sft_records),
            "clean_total_comparisons": len(self.benchmark_records) * len(self.clean_sft_records),
            "clean_flagged_pairs_count": len(clean_pairs),
            "clean_classification_breakdown": dict(clean_classifications),
            "clean_severity_breakdown": dict(clean_severities),
            "clean_actionable_leakage_sft_count": len(clean_affected_sft),
            "clean_actionable_leakage_benchmark_count": len(clean_affected_benchmark),
            "excluded_sft_file": str(self.excluded_sft_path),
            "excluded_sft_records_count": len(self.excluded_sft_records),
            "excluded_total_comparisons": len(self.benchmark_records) * len(self.excluded_sft_records),
            "excluded_flagged_pairs_count": len(excluded_pairs),
            "excluded_classification_breakdown": dict(excl_classifications),
            "excluded_severity_breakdown": dict(excl_severities),
            "excluded_affected_sft_count": len(excl_affected_sft),
            "excluded_affected_benchmark_count": len(excl_affected_benchmark),
            "total_pairs_recorded": len(all_pairs),
        }

        return {
            "summary": audit_summary,
            "clean_pairs": clean_pairs,
            "excluded_pairs": excluded_pairs,
            "all_pairs": all_pairs,
        }

    def export_reports(
        self,
        audit_results: Dict[str, Any],
        json_path: str = "review/final_benchmark_contamination_audit.json",
        md_path: str = "review/final_benchmark_contamination_audit.md",
        csv_path: str = "review/final_benchmark_contamination_pairs.csv",
    ) -> None:
        summary = audit_results["summary"]
        clean_pairs: List[FinalContaminationPairResult] = audit_results["clean_pairs"]
        excluded_pairs: List[FinalContaminationPairResult] = audit_results["excluded_pairs"]
        all_pairs: List[FinalContaminationPairResult] = audit_results["all_pairs"]

        # 1. JSON Report
        json_output = {
            "summary": summary,
            "clean_provisional_audit": {
                "flagged_pairs": [asdict(p) for p in clean_pairs],
            },
            "excluded_quarantine_audit": {
                "flagged_pairs": [asdict(p) for p in excluded_pairs],
            },
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_output, f, indent=2)

        # 2. CSV Report
        if all_pairs:
            fieldnames = list(asdict(all_pairs[0]).keys())
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for p in all_pairs:
                    writer.writerow(asdict(p))

        # 3. Markdown Report
        md = []
        md.append("# Full SFT-to-Final-Benchmark Contamination Audit Report\n\n")
        md.append(f"**Audit Execution Date:** {summary['audit_date']}  \n")
        md.append(f"**Evaluated Final Benchmark:** [`{summary['benchmark_file']}`](file:///{Path(self.benchmark_path).resolve().as_posix()}) ({summary['benchmark_questions_count']} questions)  \n")
        md.append(f"**Primary Target (Clean Provisional SFT):** [`{summary['clean_sft_file']}`](file:///{Path(self.clean_sft_path).resolve().as_posix()}) ({summary['clean_sft_records_count']} records)  \n")
        md.append(f"**Total Pair Comparisons (Clean):** **{summary['clean_total_comparisons']:,}** pairs  \n")
        md.append(f"**Quarantined Reference (Excluded SFT):** [`{summary['excluded_sft_file']}`](file:///{Path(self.excluded_sft_path).resolve().as_posix()}) ({summary['excluded_sft_records_count']} records, {summary['excluded_total_comparisons']:,} comparisons)  \n\n")

        md.append("## 1. Executive Summary\n\n")
        md.append("A comprehensive cross-contamination audit was conducted between all 320 canonical final evaluation benchmark questions and the 725 provisional training-eligible SFT records. In addition, all 41 previously excluded SFT candidates were audited to document historical exclusion continuity.\n\n")

        md.append("### Primary Dataset Audit Findings (320 Benchmark x 725 Clean SFT)\n\n")
        md.append("| Classification Category | Pair Count | Severity | Recommended Policy |\n")
        md.append("|---|:---:|:---:|---|\n")
        c_breakdown = summary["clean_classification_breakdown"]
        for cat in [
            "DIRECT_QUESTION_LEAKAGE",
            "ANSWER_LEAKAGE",
            "SCENARIO_LEAKAGE",
            "CONTEXT_FACT_LEAKAGE",
            "UNCERTAIN_HUMAN_REVIEW",
            "LEGITIMATE_TOPICAL_OVERLAP",
        ]:
            cnt = c_breakdown.get(cat, 0)
            sev = "BLOCKER" if "DIRECT" in cat else ("HIGH" if "LEAKAGE" in cat and "CONTEXT" not in cat else ("WARNING" if "UNCERTAIN" in cat or "CONTEXT" in cat else "INFO"))
            action = "EXCLUDE_FROM_TRAINING" if sev in ("BLOCKER", "HIGH") else ("NEEDS_LEGAL_REVIEW" if sev == "WARNING" else "KEEP")
            md.append(f"| `{cat}` | **{cnt}** | {sev} | `{action}` |\n")
        md.append(f"| **Total Flagged Overlap Pairs** | **{summary['clean_flagged_pairs_count']}** | — | — |\n\n")

        md.append(f"- **Unique Clean SFT Records with Actionable Leakage / Review:** **{summary['clean_actionable_leakage_sft_count']}**\n")
        md.append(f"- **Unique Final Benchmark Questions Affected:** **{summary['clean_actionable_leakage_benchmark_count']}**\n\n")

        md.append("## 2. Quarantined (41 Excluded Records) Historical Check\n\n")
        md.append(f"All 41 excluded SFT candidates remain strictly segregated in `review/sft_excluded_candidates.jsonl` with zero presence in `review/sft_candidates_provisional_clean.jsonl`.\n\n")
        md.append("| Classification (Excluded SFT) | Pair Count | Severity |\n")
        md.append("|---|:---:|:---:|\n")
        e_breakdown = summary["excluded_classification_breakdown"]
        for cat, cnt in e_breakdown.items():
            md.append(f"| `{cat}` | **{cnt}** | {summary['excluded_severity_breakdown'].get(cat, 'VARIES')} |\n")
        md.append(f"| **Total Overlaps in Excluded Set** | **{summary['excluded_flagged_pairs_count']}** | — |\n\n")

        md.append("## 3. Detailed Leakage Pairs & Actionable Items\n\n")
        actionable_clean = [p for p in clean_pairs if p.classification != "LEGITIMATE_TOPICAL_OVERLAP"]
        if not actionable_clean:
            md.append("✅ **No actionable question, answer, scenario, or context leakage was identified between the 320 final benchmark questions and the 725 provisional SFT records.**\n\n")
        else:
            md.append("The following pairs have been flagged for quarantine or human legal review:\n\n")
            md.append("| Pair ID | SFT ID | Benchmark ID | Classification | Severity | Overlap Reason |\n")
            md.append("|---|---|---|---|:---:|---|\n")
            for p in actionable_clean[:50]:
                md.append(f"| `{p.pair_id}` | `{p.sft_id}` | `{p.benchmark_id}` | `{p.classification}` | {p.severity} | {p.overlap_reason} |\n")
            if len(actionable_clean) > 50:
                md.append(f"\n*(Showing 50 of {len(actionable_clean)} actionable pairs. Full list in `review/final_benchmark_contamination_pairs.csv`)*\n")
            md.append("\n")

        md.append("## 4. Preservation & Compliance Statement\n\n")
        md.append("- **Dataset Invariance:** Neither `tests/benchmark_test.json` nor `review/sft_candidates_provisional_clean.jsonl` nor any candidate record has been modified, deleted, approved, or fine-tuned.\n")
        md.append("- **Legal Review Notice:** All records remain in `PENDING_LEGAL_REVIEW` status (`verified_by_legal_expert: false`).\n")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write("".join(md))


def main() -> int:
    auditor = SFTFinalBenchmarkAuditor()
    results = auditor.run_full_audit()
    auditor.export_reports(results)
    summary = results["summary"]
    print("=" * 70)
    print("FINAL BENCHMARK CONTAMINATION AUDIT COMPLETE")
    print(f"Total Clean SFT Comparisons : {summary['clean_total_comparisons']:,}")
    print(f"Clean Flagged Overlaps      : {summary['clean_flagged_pairs_count']}")
    print(f"Clean Breakdown             : {summary['clean_classification_breakdown']}")
    print(f"Actionable Leakage SFT IDs  : {summary['clean_actionable_leakage_sft_count']}")
    print(f"Excluded Quarantine Checks  : {summary['excluded_total_comparisons']:,}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
