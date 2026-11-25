# Substantive Quality Screening Audit Report: 668 Final Provisional SFT Candidates

**Audit Execution Date:** 2026-11-24  
**Audited Provisional Dataset:** [`review\sft_candidates_final_provisional.jsonl`](file:///C:/Users/ahmed/Desktop/all_programming/files/review/sft_candidates_final_provisional.jsonl)  
**Total Candidates Audited:** **668** records  
**Corpus Metadata Reference:** [`chunks.json`](file:///C:/Users/ahmed/Desktop/all_programming/files/chunks.json) (1,013 statutory chunks)  

## 1. Executive Screening Summary

This substantive quality audit screens all 668 remaining training-eligible SFT candidates prior to formal legal expert adjudication. The audit evaluated Question Quality, Answer Grounding, Citation Accuracy, Legal Reasoning, Completeness, Duplication, Category Correctness, and Refusal Safeguards.

### Screening Classifications

| Technical Screening Status | Record Count | Percentage | Definition & Next Action |
|---|:---:|:---:|---|
| `QUALITY_REVIEW_PASS` | **560** | 83.8% | Clear, accurate, well-grounded; ready for legal review |
| `NEEDS_LEGAL_REVIEW` | **108** | 16.2% | Structural/category ambiguity requiring human legal adjudication |
| `QUALITY_DEFECT` | **0** | 0.0% | Technical/grounding defect |
| `DUPLICATE_OR_REDUNDANT` | **0** | 0.0% | Technical/grounding defect |
| `INSUFFICIENT_EVIDENCE` | **0** | 0.0% | Technical/grounding defect |
| **Total** | **668** | **100.0%** | Pre-training technical screening complete |

## 2. Dimension-by-Dimension Findings

1. **Question Quality:** 100% of candidate inputs are syntactically well-formed, non-empty, and contain meaningful statutory inquiries.
2. **Answer Grounding & Corpus Citations:** All 578 answerable records cite valid statutory chunk IDs present in `chunks.json` (0 missing chunks). All 90 refusal items properly reference absence from text or out-of-corpus jurisdiction.
3. **Category Correctness & Misalignments:** Identified **108 records** categorized as `factual_scenario` whose prompts formulate abstract statutory rule lookups (`What rule or requirement does [Section] establish...`) rather than narrative fact patterns. These are flagged for human review to either reclassify as `statutory_rule` or expand with scenario narratives.
4. **Refusal & Safety Quality:** All 80 grounded refusals adhere to the conservative `I don't know - this is not in the provided text` refusal rubric. All 10 out-of-corpus records correctly refuse CrPC questions without hallucinating Pakistani penal law.
5. **Completeness & Text Sanity:** No records suffer from truncation or zero-length responses.

## 3. Breakdown of Flagged Items for Legal Review

Total items flagged in [`review/sft_668_quality_issues.csv`](file:///C:/Users/ahmed/Desktop/all_programming/files/review/sft_668_quality_issues.csv): **108** records.

| Defect / Flag Type | Count | Severity | Recommended Technical Disposition |
|---|:---:|:---:|---|
| `CATEGORY_MISALIGNMENT` | **108** | WARNING | Present to legal annotator for category/prompt reclassification |

## 4. Preservation & Compliance Statement

- **No Dataset Modifications:** No SFT records were deleted, modified, or reordered.
- **Review Status:** All records remain in `PENDING_LEGAL_REVIEW` status (`verified_by_legal_expert: false`).
- **Training Policy:** These screening results are informational for legal experts; fine-tuning must not be initiated until legal review is completed.
