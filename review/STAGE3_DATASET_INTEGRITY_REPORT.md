# Stage 3.3: SFT Experiment Dataset Integrity Report

**Report Date:** 2026-11-25  
**Project:** Pakistani Legal QA SFT Dataset & Model Fine-Tuning Pipeline  
**Target Model:** Qwen/Qwen2.5-3B-Instruct  
**Auditor / Engineer:** Muhammad Ahmad, CMS 542432, BSCS-15-D  
**Dataset Directory:** [`data/experiments/sft_pilot/`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/)

---

## 1. Executive Summary & Legal Eligibility

> [!WARNING]
> **Dataset Eligibility Status: PROVISIONAL / NOT LEGALLY VALIDATED**  
> An inspection of all 668 candidate records across both training and validation sets confirms that **0 records have received qualified Pakistani legal approval** (`"verified_by_legal_expert": false`, `"review_status": "PENDING_LEGAL_REVIEW"` across 100% of records).  
> Automated heuristic tests and pipeline assertions verify computational consistency, token formatting, and citation cross-referencing only. They **do not constitute legal approval**. This dataset is approved exclusively for controlled computational experimentation and baseline research.

---

## 2. Exact Files for Future Training Scripts

The future training script (e.g. `train_qwen.py`) must consume the following exact artifacts:

| Input Role | Exact File Path | SHA256 Hash | Records | Format |
|---|---|---|:---:|---|
| **Training Dataset** | [`data/experiments/sft_pilot/sft_qwen_chatml_train.jsonl`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/sft_qwen_chatml_train.jsonl) | `c32e79b4e87fdeddf562ce237346fe3992440226befa9d25c11336f8889f4d74` | 601 | ChatML JSONL |
| **Validation Dataset** | [`data/experiments/sft_pilot/sft_qwen_chatml_val.jsonl`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/sft_qwen_chatml_val.jsonl) | `3d6fb109d48d7aa49dfcf653bea7d13076b89b6578d6ae555d0ffa36351aef7a` | 67 | ChatML JSONL |
| **Train Metadata Sidecar** | [`data/experiments/sft_pilot/sft_qwen_metadata_train.jsonl`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/sft_qwen_metadata_train.jsonl) | `ccaaa1536bd8c043f1e1edf3ae8ed358b44ff50bf293f97c4e05eb17f42c6d75` | 601 | Metadata JSONL (16 keys) |
| **Validation Metadata Sidecar** | [`data/experiments/sft_pilot/sft_qwen_metadata_val.jsonl`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/sft_qwen_metadata_val.jsonl) | `ed455ef1fbd4fdb21b5d752a6884e4d779c16cf420de2751dc7368995c522418` | 67 | Metadata JSONL (16 keys) |
| **Experiment Manifest** | [`data/experiments/sft_pilot/experiment_dataset_manifest.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/data/experiments/sft_pilot/experiment_dataset_manifest.json) | Verified | — | JSON Configuration |

---

## 3. Structural & Integrity Audits

### A. Record Count & Partition Separation
- **Total Records:** 668 (601 Train, 67 Validation, Split Ratio: 89.97% / 10.03%).
- **ID Overlap:** 0 overlapping IDs between train and validation partitions.
- **Unique IDs:** Verified 601 unique IDs in Train, 67 unique IDs in Validation.

### B. ChatML Format Verification
Every JSONL record strictly contains:
- `messages`: List of exactly 3 message objects (`system`, `user`, `assistant`).
- `messages[0]["role"] == "system"` with non-empty system prompt.
- `messages[1]["role"] == "user"` with non-empty user prompt.
- `messages[2]["role"] == "assistant"` with non-empty target completion containing citations.
- Complete output preservation: 0 truncated assistant responses.

### C. Sidecar Metadata Alignment
- Sidecar records align 1:1 by `id` with ChatML records in both train and validation partitions.
- Schema verified to contain **exactly 16 distinct keys** on every line.
- Source chunk references and expected citation lists remain intact.

### D. Benchmark Contamination Isolation
- Partition files cross-checked against the 320-question frozen benchmark ([`tests/benchmark_test.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/tests/benchmark_test.json)).
- **Direct Leakage / Overlap:** **0 records (100% isolated)**. All 57 contaminated records previously isolated remain in quarantine.

---

## 4. Distribution Statistics

### Stratification by Category:
| Category | Input (668) | Train (601) | Val (67) | Val % |
|---|:---:|:---:|:---:|:---:|
| `statutory_rule` | 283 | 255 | 28 | 9.89% |
| `grounded_qa` | 225 | 202 | 23 | 10.22% |
| `grounded_refusal` | 80 | 72 | 8 | 10.00% |
| `multi_hop` | 56 | 50 | 6 | 10.71% |
| `factual_scenario` | 14 | 13 | 1 | 7.14% |
| `out_of_corpus` | 10 | 9 | 1 | 10.00% |

### Stratification by Legal Code:
| Law | Input (668) | Train (601) | Val (67) | Val % |
|---|:---:|:---:|:---:|:---:|
| `ppc` | 361 | 325 | 36 | 9.97% |
| `constitution` | 207 | 186 | 21 | 10.14% |
| `peca` | 90 | 81 | 9 | 10.00% |
| `none` (out of corpus) | 10 | 9 | 1 | 10.00% |

---

## 5. Audit Verdict

- **Integrity Status:** **PASS (READY FOR COMPUTATIONAL EXPERIMENTATION)**
- **Legal Clearance:** **PROVISIONAL ONLY (NO LEGAL CERTIFICATION)**
