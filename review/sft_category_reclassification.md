# SFT Category Misclassification Resolution Report

**Resolution Execution Date:** 2026-11-24  
**Base Dataset:** [`review\sft_candidates_final_provisional.jsonl`](file:///C:/Users/ahmed/Desktop/all_programming/files/review/sft_candidates_final_provisional.jsonl) (668 records)  
**Derived Reclassified Dataset:** [`review\sft_candidates_668_reclassified.jsonl`](file:///C:/Users/ahmed/Desktop/all_programming/files/review/sft_candidates_668_reclassified.jsonl) (668 records)  
**Total Records Reclassified:** **108** (`factual_scenario` -> `statutory_rule`)  

## 1. Category Distribution Comparison

| Category | Original Count | Revised Count | Net Change | Substantive Meaning |
|---|:---:|:---:|:---:|---|
| `factual_scenario` | 122 | **14** | -108 | Retains 14 genuine situational fact patterns |
| `grounded_qa` | 225 | **225** | 0 | Unchanged |
| `grounded_refusal` | 80 | **80** | 0 | Unchanged |
| `multi_hop` | 56 | **56** | 0 | Unchanged |
| `out_of_corpus` | 10 | **10** | 0 | Unchanged |
| `statutory_rule` | 175 | **283** | +108 | Absorbed 108 rule-lookup inquiries |
| **Total** | **668** | **668** | **0** | Partition size fully preserved |

## 2. Substantive Justification

The 108 candidates originally labeled `factual_scenario` had been generated with template queries:  
> *"What rule or requirement does [Section] — [Title] — establish under the [Act]?"*  

These queries do not present characters, actions, or situational dilemmas requiring application of law to facts. Instead, they require the model to state the statutory text and explain the legal rule. Classifying them as `statutory_rule` restores taxonomic consistency.

The **14 genuine situational fact patterns** beginning with *"A situation arises in which..."* have been preserved in `factual_scenario`.

## 3. Sample Reclassified Candidates

| Record ID | Law | Provision Cited | Input Excerpt | Action |
|---|:---:|---|---|:---:|
| `sft_scenario_ppc_0000` | PPC | `ppc-19` | What rule or requirement does [PPC Section 19] — ""Judge"" —... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0002` | PPC | `ppc-34` | What rule or requirement does [PPC Section 34] — "Acts done ... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0003` | PPC | `ppc-35` | What rule or requirement does [PPC Section 35] — "When such ... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0004` | PPC | `ppc-36` | What rule or requirement does [PPC Section 36] — "Effect cau... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0006` | PPC | `ppc-38` | What rule or requirement does [PPC Section 38] — "Persons co... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0007` | PPC | `ppc-39` | What rule or requirement does [PPC Section 39] — ""Voluntari... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0008` | PPC | `ppc-40` | What rule or requirement does [PPC Section 40] — ""Offence""... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0009` | PPC | `ppc-46` | What rule or requirement does [PPC Section 46] — ""Death"" —... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0010` | PPC | `ppc-53` | What rule or requirement does [PPC Section 53] — "Punishment... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0011` | PPC | `ppc-54` | What rule or requirement does [PPC Section 54] — "Commutatio... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0012` | PPC | `ppc-55` | What rule or requirement does [PPC Section 55] — "Commutatio... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0013` | PPC | `ppc-55A` | What rule or requirement does [PPC Section 55A] — "Saving fo... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0014` | PPC | `ppc-57` | What rule or requirement does [PPC Section 57] — "Fractions ... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0015` | PPC | `ppc-60` | What rule or requirement does [PPC Section 60] — "Sentence m... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0016` | PPC | `ppc-63` | What rule or requirement does [PPC Section 63] — "Amount of ... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0017` | PPC | `ppc-64` | What rule or requirement does [PPC Section 64] — "Sentence o... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0018` | PPC | `ppc-65` | What rule or requirement does [PPC Section 65] — "Limit to i... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0019` | PPC | `ppc-66` | What rule or requirement does [PPC Section 66] — "Descriptio... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0020` | PPC | `ppc-67` | What rule or requirement does [PPC Section 67] — "Imprisonme... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0021` | PPC | `ppc-68` | What rule or requirement does [PPC Section 68] — "Imprisonme... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0022` | PPC | `ppc-69` | What rule or requirement does [PPC Section 69] — "Terminatio... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0023` | PPC | `ppc-70` | What rule or requirement does [PPC Section 70] — "Fine levia... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0024` | PPC | `ppc-71` | What rule or requirement does [PPC Section 71] — "Limit of p... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0025` | PPC | `ppc-72` | What rule or requirement does [PPC Section 72] — "Punishment... | Reclassified to `statutory_rule` |
| `sft_scenario_ppc_0026` | PPC | `ppc-73` | What rule or requirement does [PPC Section 73] — "Solitary c... | Reclassified to `statutory_rule` |

*(Showing 25 of 108 reclassified candidates. Complete audit trail in `review/sft_category_reclassification.json`)*

## 4. Preservation & Invariants Verification

- **Record Count Invariant:** Exactly 668 records in base and derived datasets.
- **Identifier Preservation:** Exactly zero IDs added, removed, or altered.
- **Content Immutability:** All inputs, outputs, citations, prompt modes, instructions, and metadata are 100% identical.
- **Status Invariant:** All 668 records remain in `PENDING_LEGAL_REVIEW` (`verified_by_legal_expert: false`).
- **No Fine-Tuning:** Fine-tuning has not been initiated.
