# Instructions for Qualified Pakistani Legal Reviewers

**Project:** Pakistani Legal QA Dataset & Model Fine-Tuning  
**Scope:** Expert Legal Adjudication of 668 Supervised Fine-Tuning (SFT) Records  
**Jurisdiction:** Islamic Republic of Pakistan (Federal Statutes)  
**Author:** Technical & Regulatory Audit Lead (Muhammad Ahmad, CMS 542432, BSCS-15-D)

---

## 1. Statutory Scope & Review Purpose

This package contains **668 synthetic Pakistani legal question-answer records** generated for fine-tuning open legal AI models (specifically Qwen2.5-3B-Instruct).

> [!CRITICAL]
> **Regulatory Disclaimer:**  
> Programmatic, syntactic, and pipeline checks conducted to date establish technical provenance and data stability only. **They do not constitute Pakistani legal verification or approval.** Every candidate QA pair must be evaluated and approved by an advocate or legal scholar qualified to practice under the legal system of Pakistan.

### Governing Primary Sources
Reviewers should evaluate candidate records against the latest consolidated enactments incorporating all amendments up to late 2025:
1. **The Constitution of the Islamic Republic of Pakistan, 1973** (Incorporating the 26th Amendment Act, 2024, and the 27th Amendment Act, 2025 [Act XXXII of 2025]).
2. **The Prevention of Electronic Crimes Act, 2016 (PECA)** (Incorporating the PECA Amendment Act, 2025 [Act II of 2025]).
3. **The Pakistan Penal Code, 1860 (Act XLV of 1860)** (Incorporating Criminal Laws Amendment Act, 2025 [Act XXVII of 2025]).

---

## 2. Review Prioritization Strategy

Records in [`review/legal_review_package/sft_review_records_668.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/review/legal_review_package/sft_review_records_668.json) and [`sft_review_records_668.csv`](file:///c:/Users/ahmed/Desktop/all_programming/files/review/legal_review_package/sft_review_records_668.csv) are ordered into five priority tiers:

| Tier | Priority Label | Record Count | Description & Review Focus |
|:---:|---|:---:|---|
| **Tier 1** | `HIGH_PRIORITY_AMENDMENT_SENSITIVE` | **74** | Records testing post-2024/2025 amendments (PECA Social Media Protection Authority under Sections 2A–2X, Federal Constitutional Court under Constitution Articles 175B–175L, and PPC Sec 354A capital omission). Verify current statutory accuracy. |
| **Tier 2** | `PRIORITY_MULTI_HOP_REASONING` | **56** | Cross-statute or multi-section legal syntheses (e.g., interaction between constitutional fundamental rights and penal enactments). Verify step-by-step statutory deduction. |
| **Tier 3** | `PRIORITY_FACTUAL_SCENARIO` | **14** | Factual hypothetical problems requiring statutory law application. Verify that legal elements (mens rea, actus reus, statutory exceptions) are correctly identified and applied. |
| **Tier 4** | `SPECIAL_REFUSAL_OR_OUT_OF_CORPUS` | **90** | Unanswerable prompts (80 grounded refusals) and non-Pakistani/unrelated legal queries (10 out-of-corpus). Verify that the refusal tone is professional, non-hallucinatory, and correctly states lack of statutory grounding. |
| **Tier 5** | `ORDINARY_STATUTORY_RULE_OR_QA` | **434** | Direct statutory rule inquiries and standard QA. Verify section title, text citation, and core doctrine. |

---

## 3. Evaluation Rubric Guidelines

For each candidate record, the reviewer must complete the following fields in the review sheet:

### 1. Legal Correctness (`legal_correctness`)
- **`CORRECT`**: The substantive legal principles, rules, and statutory conclusions expressed in the answer are accurate under Pakistani law.
- **`PARTIALLY_CORRECT`**: The main conclusion is sound, but subsidiary statements are misleading, ambiguous, or imprecise.
- **`INCORRECT`**: The answer misstates Pakistani law, misapplies a statute, or states an invalid legal conclusion.

### 2. Citation Accuracy (`citation_accuracy`)
- **`ACCURATE`**: The cited Section, Article, Act title, and year are exact.
- **`INACCURATE`**: The cited number, section title, or statute name is incorrect.
- **`MISSING_PROVISION`**: The answer relies on an unstated legal rule without citing the necessary statutory section.

### 3. Provision Supports Answer (`provision_supports_answer`)
- **`FULLY_SUPPORTS`**: The cited statutory text directly warrants the reasoning and conclusion in the answer.
- **`PARTIALLY_SUPPORTS`**: The cited provision touches on the topic, but additional provisions or case law interpretations are required to support the answer.
- **`DOES_NOT_SUPPORT`**: The cited provision is irrelevant or does not support the stated conclusion.

### 4. Amendment & Current Law Accuracy (`amendment_current_law_accuracy`)
- **`CURRENT_LAW`**: The answer reflects the law in force as of late 2025/2026.
- **`OUTDATED_LAW`**: The answer cites a repealed provision or ignores a published amendment (e.g., treating PTA as the primary authority under PECA rather than the Social Media Protection Authority, or failing to recognize the Federal Constitutional Court).
- **`NOT_APPLICABLE`**: The provision has not been subject to recent statutory amendment.

### 5. Missing Qualifications & Exceptions (`missing_qualifications_exceptions`)
- **`NONE`**: The answer covers all necessary statutory provisos, explanations, and jurisdictional boundaries.
- **`MINOR_MISSING`**: An exception or condition exists (e.g., requirement of prior sanction, limitation period) that would enhance clarity but does not make the core answer false.
- **`SUBSTANTIAL_EXCEPTION_OMITTED`**: A critical statutory exception (e.g., self-defense, presidential immunity, bona fide exception) is missing, rendering the statement dangerously misleading.

### 6. Recommendation (`recommendation`)
- **`ACCEPT`**: Clean record ready for training.
- **`NEEDS_CORRECTION`**: The answer requires editorial adjustment. Provide the corrected wording in `corrected_answer`.
- **`REJECT`**: The record is fundamentally flawed, based on a faulty premise, or irredeemably contaminated.

---

## 4. Reviewer Identification & Traceability

Reviewers must record:
- **`reviewer_name`**: Full name, Bar Council license / registration number, or academic title.
- **`review_date`**: Date of adjudication (YYYY-MM-DD).
- **`reviewer_comments`**: Legal rationale for any correction or rejection.

Completed review files can be returned in either JSON or CSV format for automated re-integration.
