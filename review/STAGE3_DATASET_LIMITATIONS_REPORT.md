# Stage 3.3: SFT Experiment Dataset Limitations Report

**Project:** Pakistani Legal QA SFT Dataset & Model Fine-Tuning Pipeline  
**Scope:** Research and Practical Limitations of the Pilot Experiment Dataset  
**Auditor / Engineer:** Muhammad Ahmad, CMS 542432, BSCS-15-D

---

## 1. Substantive Legal Limitations

1. **Absence of Human Advocate Adjudication:**
   - The 668 dataset pairs were synthetically generated and filtered via automated heuristics. No Pakistani advocate or judge has reviewed or signed off on any individual pair.
   - Outputs fine-tuned on this dataset must never be treated as legal advice or authoritative interpretations of Pakistani statutes.

2. **Recent Amendment Vulnerabilities (74 Records):**
   - While the underlying statutes include the 26th and 27th Constitutional Amendments (Acts XXVI of 2024 and XXXII of 2025) and PECA Amendment Act 2025 (Act II of 2025), synthetic answers involving the Federal Constitutional Court or Social Media Protection Authority may lack judicial case law interpretation (as no major case law has yet been reported on these brand-new enactments).
   - These 74 records carry higher epistemic uncertainty.

3. **Exclusion of the Code of Criminal Procedure (CrPC):**
   - Procedural aspects of PPC offences (bailability, cognizability, compoundability, and trial court designation under CrPC Schedule II) are outside the corpus.
   - Questions requiring procedural adjudication are ungrounded or out of scope.

---

## 2. Dataset Distribution & Structural Limitations

1. **Small Sample Size for Rare Strata:**
   - `factual_scenario`: Only 14 records total (13 train, 1 validation).
   - `out_of_corpus`: Only 10 records total (9 train, 1 validation).
   - The model's generalization on complex multi-party factual scenarios will be limited and should be measured cautiously on the benchmark.

2. **Statutory Code Imbalance:**
   - PPC accounts for 54.0% of the dataset (361 records), Constitution accounts for 31.0% (207 records), and PECA accounts for 13.5% (90 records).
   - Fine-tuned representations will naturally reflect stronger prior weight on criminal provisions than on telecommunications or cybercrime regulations.

3. **Provision Overlap Between Train and Validation:**
   - The dataset uses category-level stratification rather than provision-level group splitting. Consequently, 54 of the 67 validation records test statutory provisions that are also touched by some record in the training set (though with completely distinct questions and scenarios).
   - This measures in-domain comprehension of statutory texts rather than zero-shot generalization to unseen statutory enactments.

---

## 3. Computational Experimentation Guardrails

1. **Strictly Pilot Scope:**
   - Dataset is sized for a parameter-efficient fine-tuning (LoRA / QLoRA) pilot of Qwen2.5-3B-Instruct.
2. **Benchmark Quarantine Invariant:**
   - Under no circumstances should any of the 320 frozen benchmark evaluation questions be merged into the training set.
