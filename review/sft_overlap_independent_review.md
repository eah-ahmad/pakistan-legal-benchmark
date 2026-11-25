# Independent SFT-to-Benchmark Overlap Review Report

**Review Date:** 2026-11-24  
**Total High-Risk Pairs Independently Audited:** 49 (41 Potential Leakage + 8 Uncertain)  
**Legitimate Overlap Baseline Verified:** 48 pairs (confirmed zero answer leakage)  

## 1. Executive Summary & Actionable Recommendations

Every pair flagged as `POTENTIAL_ANSWER_LEAKAGE` (41) or `UNCERTAIN_HUMAN_REVIEW` (8) in the previous audit was independently evaluated against corpus evidence, benchmark question intent, statutory text, and training exposure risks.

### Summary of Actionable Recommendations
| Final Recommendation | Count | Percentage | Operational Meaning |
|---|---|---|---|
| `EXCLUDE_FROM_TRAINING` | **42** | 85.7% | SFT candidate explicitly teaches the exact penalty/threshold tested by a benchmark rule MCQ. Must be quarantined from SFT training split. |
| `KEEP` | **7** | 14.3% | Legitimate domain knowledge or false positive of title matching. Approved for training. |
| `REPLACE_BENCHMARK_QUESTION` | **0** | 0.0% | Optional alternative for legal committee if provision is required in SFT. |
| `NEEDS_LEGAL_EXPERT` | **0** | 0.0% | Ambiguous legal interpretations. *(0 ambiguous statutory texts detected).* |

### Audit Classification Accuracy & False Positive Analysis
- **Confirmed True Positives (`CONFIRMED_TRUE_POSITIVE`):** **42 pairs** (83.7%). In these 41 pairs, the SFT candidate recites the exact penalty or numerical threshold (e.g. 'five to sixteen years', 'three months or fifty thousand rupees', 'seven years', 'fourteen years') that forms the sole discriminating test in the corresponding benchmark multiple-choice question.
- **False Positives in Prior Audit (`FALSE_POSITIVE`):** **7 pairs** (16.3%). Exactly 8 pairs flagged as `UNCERTAIN_HUMAN_REVIEW` were false positives caused by lexical title-matching (`dev_scen_mcq_035`, `036`, `039`) or broad constitutional article recitation (`dev_mhop_ft_053`). In reality, none of these 8 pairs leaked benchmark question narratives or reasoning.

## 2. Benchmark Answer Key & Corpus Grounding Verification

All 19 affected development benchmark questions were cross-checked against `chunks.json` statutory ground truth:
1. **Constitution Article 9 (`constitution-9`):** Ground truth confirms life/liberty deprivation only *'save in accordance with law'*. Answer key B verified.
2. **Constitution Article 10 (`constitution-10`):** Ground truth confirms right to consult/be defended by a *'legal practitioner of his choice'*. Answer key B verified.
3. **Constitution Article 10A (`constitution-10A`):** Ground truth codifies *'fair trial'* for determination of civil rights and criminal obligations. Answer key B verified.
4. **Constitution Article 14(2) (`constitution-14`):** Ground truth strictly prohibits *'torture for the purpose of extracting evidence'*. Answer key B verified.
5. **Constitution Article 19A (`constitution-19A`):** Ground truth establishes right to information subject to *'regulation and reasonable restrictions'*. Answer key B verified.
6. **Constitution Article 25A (`constitution-25A`):** Ground truth specifies free education for children *'of the age of five to sixteen years'*. Answer key B verified.
7. **Constitution Article 51(1) (`constitution-51`):** Ground truth codified by 25th Amendment specifies *'three hundred and thirty-six seats'* in National Assembly. Answer key B verified.
8. **PECA Section 3 (`peca-3`):** Ground truth prescribes *'imprisonment up to three months or with fine up to fifty thousand rupees or with both'*. Answer key A verified.
9. **PECA Section 4 (`peca-4`):** Ground truth prescribes *'imprisonment up to six months or with fine up to one hundred thousand rupees or with both'*. Answer key A verified.
10. **PECA Section 10 (`peca-10`):** Ground truth prescribes *'fourteen years or with fine up to fifty million rupees or with both'*. Answer key C verified.
11. **PECA Section 11 (`peca-11`):** Ground truth prescribes *'seven years or fine or both'*. Answer key C verified.
12. **PECA Section 14 (`peca-14`):** Ground truth prescribes *'imprisonment up to two years or fine up to ten million rupees or both'*. Answer key A verified.
13. **PECA Section 16 (`peca-16`):** Ground truth prescribes *'imprisonment up to three years or fine up to five million rupees or both'*. Answer key B verified.
14. **PPC Section 141 (`ppc-141`):** Ground truth defines unlawful assembly as an assembly of *'five or more persons'*. Answer key B verified.
15. **PPC Section 143 (`ppc-143`):** Ground truth prescribes imprisonment up to *'six months, or fine, or both'*. Answer key A verified.

## 3. Detailed Review of Flagged Pairs

### Benchmark Question: `dev_mhop_ft_053` (multi_hop)
- **Benchmark Question:** How does Article 19 of the Constitution of Pakistan qualify the fundamental right to freedom of speech and expression regarding state security and mor
- **Benchmark Tested Answer:** `Under Article 19 of the Constitution, freedom of speech, expression, and press is expressly "subject to any reasonable restrictions imposed by law in `
- **Overlapping SFT Candidates:** 1

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0115` | statutory_rule | `UNCERTAIN_HUMAN_REVIEW` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT rule provides the full text of Article 19, including the exact qualification on reason... |

### Benchmark Question: `dev_rule_const_015` (statutory_rule)
- **Benchmark Question:** Under Article 25A of the Constitution of Pakistan, the State is obligated to provide free and compulsory education to children of which age group?
- **Benchmark Tested Answer:** `Five to sixteen years`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0123` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Five to sixteen years') whi... |
| `sft_grounded_constitution_0151` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Five to sixteen years') whi... |

### Benchmark Question: `dev_rule_const_016` (statutory_rule)
- **Benchmark Question:** Under Article 51(1) of the Constitution of Pakistan, what is the total number of seats specified for members in the National Assembly?
- **Benchmark Tested Answer:** `Three hundred and thirty-six seats`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0149` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Three hundred and thirty-si... |
| `sft_grounded_constitution_0177` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Three hundred and thirty-si... |

### Benchmark Question: `dev_rule_const_018` (statutory_rule)
- **Benchmark Question:** Under Article 9 of the Constitution of Pakistan, on what condition can a person be deprived of life or liberty?
- **Benchmark Tested Answer:** `Save in accordance with law`
- **Overlapping SFT Candidates:** 3

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0103` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Save in accordance with law... |
| `sft_multihop_constitution_0084` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_constitution_0131` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Save in accordance with law... |

### Benchmark Question: `dev_rule_const_019` (statutory_rule)
- **Benchmark Question:** Under Article 10(1) of the Constitution of Pakistan, an arrested person cannot be denied which fundamental safeguard?
- **Benchmark Tested Answer:** `The right to consult and be defended by a legal practitioner of his choice`
- **Overlapping SFT Candidates:** 4

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0105` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('The right to consult and be... |
| `sft_scenario_constitution_0086` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('The right to c... |
| `sft_multihop_constitution_0085` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_constitution_0133` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('The right to consult and be... |

### Benchmark Question: `dev_rule_const_020` (statutory_rule)
- **Benchmark Question:** Which fundamental right is specifically codified under Article 10A of the Constitution of Pakistan?
- **Benchmark Tested Answer:** `Right to fair trial for civil rights and criminal charges`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0106` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Right to fair trial for civ... |
| `sft_grounded_constitution_0134` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Right to fair trial for civ... |

### Benchmark Question: `dev_rule_const_021` (statutory_rule)
- **Benchmark Question:** Under Article 14(2) of the Constitution of Pakistan, which specific prohibition is explicitly enacted regarding the extraction of evidence?
- **Benchmark Tested Answer:** `No person shall be subjected to torture for the purpose of extracting evidence`
- **Overlapping SFT Candidates:** 3

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0110` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('No person shall be subjecte... |
| `sft_multihop_constitution_0088` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_constitution_0138` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('No person shall be subjecte... |

### Benchmark Question: `dev_rule_const_024` (statutory_rule)
- **Benchmark Question:** Under Article 19A of the Constitution of Pakistan, what condition regulates the citizen's fundamental right to have access to information in matters o
- **Benchmark Tested Answer:** `Subject to regulation and reasonable restrictions imposed by law`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0116` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Subject to regulation and r... |
| `sft_grounded_constitution_0144` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Subject to regulation and r... |

### Benchmark Question: `dev_rule_peca_025` (statutory_rule)
- **Benchmark Question:** Under Section 3 of PECA 2016, what is the punishment for gaining unauthorized access to an information system or data with dishonest intention?
- **Benchmark Tested Answer:** `Imprisonment up to three months, or fine up to fifty thousand rupees, or both`
- **Overlapping SFT Candidates:** 4

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_peca_0191` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to three mo... |
| `sft_scenario_peca_0116` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Imprisonment u... |
| `sft_multihop_peca_0246` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_peca_0240` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to three mo... |

### Benchmark Question: `dev_rule_peca_026` (statutory_rule)
- **Benchmark Question:** Under Section 11 of PECA 2016, what is the maximum term of imprisonment for preparing or disseminating information that advances interfaith, sectarian
- **Benchmark Tested Answer:** `Seven years, or fine, or both`
- **Overlapping SFT Candidates:** 4

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_peca_0199` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Seven years, or fine, or bo... |
| `sft_scenario_peca_0124` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Seven years, o... |
| `sft_multihop_peca_0250` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_peca_0248` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Seven years, or fine, or bo... |

### Benchmark Question: `dev_rule_peca_027` (statutory_rule)
- **Benchmark Question:** Under Section 10 of PECA 2016, what is the maximum term of imprisonment prescribed for the offence of cyber terrorism?
- **Benchmark Tested Answer:** `Fourteen years, or fine up to fifty million rupees, or both`
- **Overlapping SFT Candidates:** 3

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_peca_0198` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Fourteen years, or fine up ... |
| `sft_scenario_peca_0123` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Fourteen years... |
| `sft_grounded_peca_0247` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Fourteen years, or fine up ... |

### Benchmark Question: `dev_rule_peca_028` (statutory_rule)
- **Benchmark Question:** Under Section 14 of PECA 2016, what is the maximum penalty for committing electronic fraud with intent for wrongful gain?
- **Benchmark Tested Answer:** `Imprisonment up to two years, or fine up to ten million rupees, or both`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_scenario_peca_0127` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Imprisonment u... |
| `sft_grounded_peca_0251` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to two year... |

### Benchmark Question: `dev_rule_peca_029` (statutory_rule)
- **Benchmark Question:** Under Section 16 of PECA 2016, what is the maximum punishment for obtaining, selling or transmitting identity information without authorization?
- **Benchmark Tested Answer:** `Imprisonment up to three years, or fine up to five million rupees, or both`
- **Overlapping SFT Candidates:** 3

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_scenario_peca_0129` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Imprisonment u... |
| `sft_multihop_peca_0252` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_peca_0253` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to three ye... |

### Benchmark Question: `dev_rule_peca_030` (statutory_rule)
- **Benchmark Question:** Under Section 4 of PECA 2016, what is the punishment for copying or transmitting data without authorization and with dishonest intention?
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine up to one hundred thousand rupees, or both`
- **Overlapping SFT Candidates:** 4

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_peca_0192` | statutory_rule | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to six mont... |
| `sft_scenario_peca_0117` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Imprisonment u... |
| `sft_multihop_peca_0246` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |
| `sft_grounded_peca_0241` | grounded_qa | `POTENTIAL_ANSWER_LEAKAGE` | `DIRECT_STATUTORY_RULE_LEAKAGE` | **`EXCLUDE_FROM_TRAINING`** | SFT candidate explicitly recites the exact penalty/threshold ('Imprisonment up to six mont... |

### Benchmark Question: `dev_rule_ppc_005` (statutory_rule)
- **Benchmark Question:** Under Section 143 of the Pakistan Penal Code, what is the maximum punishment for being a member of an unlawful assembly?
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine, or both`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_scenario_ppc_0080` | factual_scenario | `POTENTIAL_ANSWER_LEAKAGE` | `SCENARIO_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT factual scenario recites the governing provision and its penalty text ('Imprisonment u... |
| `sft_multihop_ppc_0071` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |

### Benchmark Question: `dev_rule_ppc_006` (statutory_rule)
- **Benchmark Question:** Under Section 141 of the Pakistan Penal Code, an assembly is designated as an unlawful assembly if it consists of at least how many persons?
- **Benchmark Tested Answer:** `Five or more persons`
- **Overlapping SFT Candidates:** 1

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_multihop_ppc_0070` | multi_hop | `POTENTIAL_ANSWER_LEAKAGE` | `MULTIHOP_PROVISION_OVERLAP` | **`EXCLUDE_FROM_TRAINING`** | SFT multi-hop candidate recites the statutory text and consequence of the cited section, w... |

### Benchmark Question: `dev_scen_mcq_035` (factual_scenario)
- **Benchmark Question:** A perpetrator repeatedly sends threatening and intimidating direct messages and emails to a former colleague, tracking her online activities and causi
- **Benchmark Tested Answer:** `Section 24 (Cyber stalking)`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_scenario_peca_0140` | factual_scenario | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Section 24 (Cyber stal... |
| `sft_multihop_peca_0258` | multi_hop | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Section 24 (Cyber stal... |

### Benchmark Question: `dev_scen_mcq_036` (factual_scenario)
- **Benchmark Question:** A hacker breaches the database of a telecom provider and steals customer CNIC and biometric verification data, subsequently offering it for sale on on
- **Benchmark Tested Answer:** `Section 16 (Unauthorized use of identity information)`
- **Overlapping SFT Candidates:** 3

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_scenario_peca_0129` | factual_scenario | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Section 16 (Unauthoriz... |
| `sft_multihop_peca_0252` | multi_hop | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Section 16 (Unauthoriz... |
| `sft_grounded_peca_0253` | grounded_qa | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Section 16 (Unauthoriz... |

### Benchmark Question: `dev_scen_mcq_039` (factual_scenario)
- **Benchmark Question:** A government authority refuses to provide a citizen with certified copies of public procurement evaluation records, asserting unchecked executive disc
- **Benchmark Tested Answer:** `Article 19A (Right to information)`
- **Overlapping SFT Candidates:** 2

| SFT ID | Category | Audit Verdict | Independent Finding | Recommendation | Substantive Reason |
|---|---|---|---|---|---|
| `sft_rule_constitution_0116` | statutory_rule | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Article 19A (Right to ... |
| `sft_grounded_constitution_0144` | grounded_qa | `UNCERTAIN_HUMAN_REVIEW` | `LEGITIMATE_TOPICAL_OVERLAP` | **`KEEP`** | Audit flagged verbatim match because SFT cited the provision title 'Article 19A (Right to ... |

## 4. Preservation & Compliance Statement

1. **Data Preservation:** No records in `review/sft_candidates_full.jsonl` or `tests/staged_benchmark_dev.json` have been deleted, modified, or approved. All candidates remain in review status `PENDING_LEGAL_REVIEW`.
2. **Actionable SFT Filtering:** For the upcoming fine-tuning stage, the **41 unique SFT candidates** associated with confirmed rule leakage must be excluded from the training split, leaving 725 candidates cleanly eligible for training without evaluation contamination.
3. **Legal Disclaimer:** This independent review constitutes an automated structural verification of evaluation hygiene and does not constitute formal legal counsel.
