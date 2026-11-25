# Comprehensive SFT-to-Benchmark Contamination & Overlap Audit Report
**Audit Execution Date:** 2026-11-24  
**Total SFT Candidates Examined:** 766  
**Total Benchmark Questions Examined:** 80  
**Total Pair Comparisons:** 61,280 (100% full coverage)  

## 1. Executive Summary
This independent audit systematically evaluated every combination of SFT training candidate against the development benchmark across four analytical dimensions:
1. **Source Overlap:** Shared chunk IDs, statutory provisions, and article/section citations.
2. **Question Overlap:** Exact text matches, normalized prompt hash collisions, and dense semantic similarity.
3. **Answer Leakage:** Whether SFT outputs reveal the benchmark question's exact tested legal fact, penalty, or condition.
4. **Context vs Output Distinction:** Grounded context exposure versus generated model outputs.

### Overlap Breakdown by Category
| Classification Category | Pair Count | Description |
|---|---|---|
| `DIRECT_BENCHMARK_LEAKAGE` | **0** | Exact or normalized question match |
| `POTENTIAL_ANSWER_LEAKAGE` | **41** | Output states exact tested penalty/fact for benchmark rule MCQ |
| `UNCERTAIN_HUMAN_REVIEW` | **8** | High semantic/multi-hop overlap requiring human legal review |
| `LEGITIMATE_TOPICAL_OVERLAP` | **48** | Shared statutory basis without leaking specific benchmark question or answer |
| **Total Flagged Pairs** | **97** | Pairs with any source, question, or answer relation |

### Severity Classification
| Severity Level | Count | Action Required |
|---|---|---|
| `BLOCKER` | **0** | Immediate purge from candidate pool |
| `WARNING` | **49** | Legal expert review before training approval |
| `INFO` / `LOW` | **48** | Legitimate domain overlap; approved to retain |

## 2. Benchmark Questions Overlapping with Multiple SFT Records
A total of **33 benchmark questions** share statutory provisions with at least one SFT candidate. The table below details benchmark questions overlapping with multiple SFT candidates:

| Benchmark ID | Category | Law & Section | Overlapping SFT Count | Tested Fact / Target Answer Summary |
|---|---|---|---|---|
| `dev_scen_mcq_037` | factual_scenario | CONSTITUTION 9, CONSTITUTION 10 | **7** | Article 9 and Article 10 only |
| `dev_rule_const_019` | statutory_rule | CONSTITUTION 10 | **4** | The right to consult and be defended by a legal practitioner |
| `dev_rule_peca_025` | statutory_rule | PECA 3 | **4** | Imprisonment up to three months, or fine up to fifty thousan |
| `dev_rule_peca_030` | statutory_rule | PECA 4 | **4** | Imprisonment up to six months, or fine up to one hundred tho |
| `dev_scen_ft_045` | factual_scenario | PECA 4 | **4** | This act constitutes the offence of unauthorized copying or  |
| `dev_rule_peca_027` | statutory_rule | PECA 10 | **4** | Fourteen years, or fine up to fifty million rupees, or both |
| `dev_scen_ft_042` | factual_scenario | PECA 10 | **4** | Under PECA 2016, this act constitutes Cyber Terrorism under  |
| `dev_rule_peca_026` | statutory_rule | PECA 11 | **4** | Seven years, or fine, or both |
| `dev_ret_072` | retrieval | PECA 11 | **4** | Section 11 of the Prevention of Electronic Crimes Act 2016.  |
| `dev_rule_const_018` | statutory_rule | CONSTITUTION 9 | **3** | Save in accordance with law |
| `dev_rule_const_021` | statutory_rule | CONSTITUTION 14 | **3** | No person shall be subjected to torture for the purpose of e |
| `dev_scen_mcq_038` | factual_scenario | CONSTITUTION 14 | **3** | Article 14(2) (Inviolability of dignity of man / prohibition |
| `dev_ret_079` | retrieval | CONSTITUTION 14 | **3** | Article 14(2) of the Constitution of Pakistan. [Constitution |
| `dev_rule_const_022` | statutory_rule | CONSTITUTION 25 | **3** | Sex alone |
| `dev_scen_ft_044` | factual_scenario | PPC 141, PPC 143 | **3** | This collective action constitutes the offence of being a me |
| `dev_rule_peca_028` | statutory_rule | PECA 14 | **3** | Imprisonment up to two years, or fine up to ten million rupe |
| `dev_rule_peca_029` | statutory_rule | PECA 16 | **3** | Imprisonment up to three years, or fine up to five million r |
| `dev_scen_mcq_036` | factual_scenario | PECA 16 | **3** | Section 16 (Unauthorized use of identity information) |
| `dev_scen_mcq_034` | factual_scenario | PECA 21 | **3** | Offences against modesty under Section 21(1), maximum five y |
| `dev_ret_073` | retrieval | PECA 21 | **3** | Section 21 of the Prevention of Electronic Crimes Act 2016.  |
| `dev_rule_const_020` | statutory_rule | CONSTITUTION 10A | **2** | Right to fair trial for civil rights and criminal charges |
| `dev_mhop_ft_053` | multi_hop | CONSTITUTION 19 | **2** | Under Article 19 of the Constitution, freedom of speech, exp |
| `dev_rule_const_024` | statutory_rule | CONSTITUTION 19A | **2** | Subject to regulation and reasonable restrictions imposed by |
| `dev_scen_mcq_039` | factual_scenario | CONSTITUTION 19A | **2** | Article 19A (Right to information) |
| `dev_rule_const_015` | statutory_rule | CONSTITUTION 25A | **2** | Five to sixteen years |
| `dev_scen_ft_043` | factual_scenario | CONSTITUTION 25A | **2** | This policy violates Article 25A of the Constitution of Paki |
| `dev_ret_076` | retrieval | CONSTITUTION 25A | **2** | Article 25A of the Constitution of Pakistan. [Constitution A |
| `dev_rule_const_016` | statutory_rule | CONSTITUTION 51 | **2** | Three hundred and thirty-six seats |
| `dev_rule_ppc_005` | statutory_rule | PPC 143 | **2** | Imprisonment up to six months, or fine, or both |
| `dev_scen_mcq_035` | factual_scenario | PECA 24 | **2** | Section 24 (Cyber stalking) |
| `dev_ret_074` | retrieval | PECA 24 | **2** | Section 24 of the Prevention of Electronic Crimes Act 2016.  |

## 3. Potential Answer Leakage Pairs (Detailed Audit)
A total of **41 pairs** exhibit potential answer leakage, where SFT outputs teach the specific legal rule or penalty tested by a benchmark question. In each case, the SFT candidate is marked `PENDING_LEGAL_REVIEW`.

### Pair: `sft_rule_constitution_0103__dev_rule_const_018`
- **SFT Candidate:** `sft_rule_constitution_0103` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_018` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-9` (Chunks: `constitution-9`)
- **Benchmark Tested Answer:** `Save in accordance with law`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 9] — Security of person

Statutory Text:
[Constitution Article 9] provides: Security of person. No person shall be deprived of life or liberty save in accord`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Save in accordance with law) tested by benchmark MCQ dev_rule_const_018.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0105__dev_rule_const_019`
- **SFT Candidate:** `sft_rule_constitution_0105` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_019` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10` (Chunks: `constitution-10`)
- **Benchmark Tested Answer:** `The right to consult and be defended by a legal practitioner of his choice`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 10] — Safeguards as to arrest and detention

Statutory Text:
[Constitution Article 10] provides: Safeguards as to arrest and detention. (1) No person who is `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (The right to consult and be defended by a legal practitioner of his choice) tested by benchmark MCQ dev_rule_const_019.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0106__dev_rule_const_020`
- **SFT Candidate:** `sft_rule_constitution_0106` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_020` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10a` (Chunks: `constitution-10A`)
- **Benchmark Tested Answer:** `Right to fair trial for civil rights and criminal charges`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 10A] — Right to fair trial

Statutory Text:
[Constitution Article 10A] provides: Right to fair trial. For the determination of his civil rights and obligatio`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Right to fair trial for civil rights and criminal charges) tested by benchmark MCQ dev_rule_const_020.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0110__dev_rule_const_021`
- **SFT Candidate:** `sft_rule_constitution_0110` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_021` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-14` (Chunks: `constitution-14`)
- **Benchmark Tested Answer:** `No person shall be subjected to torture for the purpose of extracting evidence`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 14] — Inviolability of dignity of man, etc

Statutory Text:
[Constitution Article 14] provides: Inviolability of dignity of man, etc. (1) The dignity of man `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (No person shall be subjected to torture for the purpose of extracting evidence) tested by benchmark MCQ dev_rule_const_021.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0116__dev_rule_const_024`
- **SFT Candidate:** `sft_rule_constitution_0116` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_024` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-19a` (Chunks: `constitution-19A`)
- **Benchmark Tested Answer:** `Subject to regulation and reasonable restrictions imposed by law`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 19A] — Right to information

Statutory Text:
[Constitution Article 19A] provides: Right to information. Every citizen shall have the right to have access to `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Subject to regulation and reasonable restrictions imposed by law) tested by benchmark MCQ dev_rule_const_024.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0123__dev_rule_const_015`
- **SFT Candidate:** `sft_rule_constitution_0123` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_015` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-25a` (Chunks: `constitution-25A`)
- **Benchmark Tested Answer:** `Five to sixteen years`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 25A] — Right to education

Statutory Text:
[Constitution Article 25A] provides: Right to education. The State shall provide free and compulsory education to `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Five to sixteen years) tested by benchmark MCQ dev_rule_const_015.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_constitution_0149__dev_rule_const_016`
- **SFT Candidate:** `sft_rule_constitution_0149` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_016` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-51` (Chunks: `constitution-51`)
- **Benchmark Tested Answer:** `Three hundred and thirty-six seats`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 51] — National Assembly

Statutory Text:
[Constitution Article 51] provides: National Assembly. (1) There shall be three hundred and thirty-six seats for mem`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Three hundred and thirty-six seats) tested by benchmark MCQ dev_rule_const_016.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_peca_0191__dev_rule_peca_025`
- **SFT Candidate:** `sft_rule_peca_0191` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_025` (Category: `statutory_rule`)
- **Shared Provision:** `peca-3` (Chunks: `peca-3`)
- **Benchmark Tested Answer:** `Imprisonment up to three months, or fine up to fifty thousand rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 3] — Unauthorized access to information system or data

Statutory Text:
[PECA Section 3] provides as follows: Unauthorized access to information system or data.— Who`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three months, or fine up to fifty thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_025.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_peca_0192__dev_rule_peca_030`
- **SFT Candidate:** `sft_rule_peca_0192` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_030` (Category: `statutory_rule`)
- **Shared Provision:** `peca-4` (Chunks: `peca-4`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine up to one hundred thousand rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 4] — Unauthorized copying or transmission of data

Statutory Text:
[PECA Section 4] provides as follows: Unauthorized copying or transmission of data.— Whoever with `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine up to one hundred thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_030.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_peca_0198__dev_rule_peca_027`
- **SFT Candidate:** `sft_rule_peca_0198` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_027` (Category: `statutory_rule`)
- **Shared Provision:** `peca-10` (Chunks: `peca-10`)
- **Benchmark Tested Answer:** `Fourteen years, or fine up to fifty million rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 10] — Cyber terrorism

Statutory Text:
[PECA Section 10] provides as follows: Cyber terrorism.— Whoever commits or threatens to commit any of the offences under sect`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Fourteen years, or fine up to fifty million rupees, or both) tested by benchmark MCQ dev_rule_peca_027.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_rule_peca_0199__dev_rule_peca_026`
- **SFT Candidate:** `sft_rule_peca_0199` (Category: `statutory_rule`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_026` (Category: `statutory_rule`)
- **Shared Provision:** `peca-11` (Chunks: `peca-11`)
- **Benchmark Tested Answer:** `Seven years, or fine, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 11] — Hate speech

Statutory Text:
[PECA Section 11] provides as follows: Hate speech.— Whoever prepares or disseminates information, through any information system `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Seven years, or fine, or both) tested by benchmark MCQ dev_rule_peca_026.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_ppc_0080__dev_rule_ppc_005`
- **SFT Candidate:** `sft_scenario_ppc_0080` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_ppc_005` (Category: `statutory_rule`)
- **Shared Provision:** `ppc-143` (Chunks: `ppc-143`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PPC Section 143] — Punishment

Statutory Text:
Punishment. Whoever is a member of an unlawful assembly, shall be punished with imprisonment of either description for a term which`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine, or both) tested by benchmark MCQ dev_rule_ppc_005.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_constitution_0086__dev_rule_const_019`
- **SFT Candidate:** `sft_scenario_constitution_0086` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_019` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10` (Chunks: `constitution-10`)
- **Benchmark Tested Answer:** `The right to consult and be defended by a legal practitioner of his choice`
- **SFT Output Excerpt:** `Governing Provision:
[Constitution Article 10] — Safeguards as to arrest and detention

Statutory Text:
Safeguards as to arrest and detention. (1) No person who is arrested shall be detained in custod`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (The right to consult and be defended by a legal practitioner of his choice) tested by benchmark MCQ dev_rule_const_019.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0116__dev_rule_peca_025`
- **SFT Candidate:** `sft_scenario_peca_0116` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_025` (Category: `statutory_rule`)
- **Shared Provision:** `peca-3` (Chunks: `peca-3`)
- **Benchmark Tested Answer:** `Imprisonment up to three months, or fine up to fifty thousand rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 3] — Unauthorized access to information system or data

Statutory Text:
Unauthorized access to information system or data.— Whoever with dishonest intention gains un`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three months, or fine up to fifty thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_025.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0117__dev_rule_peca_030`
- **SFT Candidate:** `sft_scenario_peca_0117` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_030` (Category: `statutory_rule`)
- **Shared Provision:** `peca-4` (Chunks: `peca-4`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine up to one hundred thousand rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 4] — Unauthorized copying or transmission of data

Statutory Text:
Unauthorized copying or transmission of data.— Whoever with dishonest intention and without author`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine up to one hundred thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_030.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0123__dev_rule_peca_027`
- **SFT Candidate:** `sft_scenario_peca_0123` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_027` (Category: `statutory_rule`)
- **Shared Provision:** `peca-10` (Chunks: `peca-10`)
- **Benchmark Tested Answer:** `Fourteen years, or fine up to fifty million rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 10] — Cyber terrorism

Statutory Text:
Cyber terrorism.— Whoever commits or threatens to commit any of the offences under sections 6, 7, 8 or 9, where the commission`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Fourteen years, or fine up to fifty million rupees, or both) tested by benchmark MCQ dev_rule_peca_027.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0124__dev_rule_peca_026`
- **SFT Candidate:** `sft_scenario_peca_0124` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_026` (Category: `statutory_rule`)
- **Shared Provision:** `peca-11` (Chunks: `peca-11`)
- **Benchmark Tested Answer:** `Seven years, or fine, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 11] — Hate speech

Statutory Text:
Hate speech.— Whoever prepares or disseminates information, through any information system or device, that advances or is likely t`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Seven years, or fine, or both) tested by benchmark MCQ dev_rule_peca_026.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0127__dev_rule_peca_028`
- **SFT Candidate:** `sft_scenario_peca_0127` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_028` (Category: `statutory_rule`)
- **Shared Provision:** `peca-14` (Chunks: `peca-14`)
- **Benchmark Tested Answer:** `Imprisonment up to two years, or fine up to ten million rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 14] — Electronic fraud

Statutory Text:
Electronic fraud.—Whoever with the intent for wrongful gain interferes with or uses any information system, device or data or`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to two years, or fine up to ten million rupees, or both) tested by benchmark MCQ dev_rule_peca_028.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_scenario_peca_0129__dev_rule_peca_029`
- **SFT Candidate:** `sft_scenario_peca_0129` (Category: `factual_scenario`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_029` (Category: `statutory_rule`)
- **Shared Provision:** `peca-16` (Chunks: `peca-16`)
- **Benchmark Tested Answer:** `Imprisonment up to three years, or fine up to five million rupees, or both`
- **SFT Output Excerpt:** `Governing Provision:
[PECA Section 16] — Unauthorized use of identity information

Statutory Text:
Unauthorized use of identity information.— (1) Whoever obtains, sells, possesses, transmits or uses a`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three years, or fine up to five million rupees, or both) tested by benchmark MCQ dev_rule_peca_029.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_ppc_0070__dev_rule_ppc_006`
- **SFT Candidate:** `sft_multihop_ppc_0070` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_ppc_006` (Category: `statutory_rule`)
- **Shared Provision:** `ppc-141` (Chunks: `ppc-141`)
- **Benchmark Tested Answer:** `Five or more persons`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PPC Section 141]: Unlawful assembly
Unlawful assembly. An assembly of five or more persons is designated an “unlawful `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Five or more persons) tested by benchmark MCQ dev_rule_ppc_006.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_ppc_0071__dev_rule_ppc_005`
- **SFT Candidate:** `sft_multihop_ppc_0071` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_ppc_005` (Category: `statutory_rule`)
- **Shared Provision:** `ppc-143` (Chunks: `ppc-143`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine, or both`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PPC Section 143]: Punishment
Punishment. Whoever is a member of an unlawful assembly, shall be punished with imprisonm`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine, or both) tested by benchmark MCQ dev_rule_ppc_005.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_constitution_0084__dev_rule_const_018`
- **SFT Candidate:** `sft_multihop_constitution_0084` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_018` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-9` (Chunks: `constitution-9`)
- **Benchmark Tested Answer:** `Save in accordance with law`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [Constitution Article 8]: Laws inconsistent with or in derogation of Fundamental Rights to be void
Laws inconsistent wi`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Save in accordance with law) tested by benchmark MCQ dev_rule_const_018.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_constitution_0085__dev_rule_const_019`
- **SFT Candidate:** `sft_multihop_constitution_0085` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_019` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10` (Chunks: `constitution-10`)
- **Benchmark Tested Answer:** `The right to consult and be defended by a legal practitioner of his choice`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [Constitution Article 9A]: Clean and healthy environment
Clean and healthy environment. Every person shall be entitled `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (The right to consult and be defended by a legal practitioner of his choice) tested by benchmark MCQ dev_rule_const_019.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_constitution_0088__dev_rule_const_021`
- **SFT Candidate:** `sft_multihop_constitution_0088` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_const_021` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-14` (Chunks: `constitution-14`)
- **Benchmark Tested Answer:** `No person shall be subjected to torture for the purpose of extracting evidence`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [Constitution Article 14]: Inviolability of dignity of man, etc
Inviolability of dignity of man, etc. (1) The dignity o`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (No person shall be subjected to torture for the purpose of extracting evidence) tested by benchmark MCQ dev_rule_const_021.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_peca_0246__dev_rule_peca_025`
- **SFT Candidate:** `sft_multihop_peca_0246` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_025` (Category: `statutory_rule`)
- **Shared Provision:** `peca-3` (Chunks: `peca-3`)
- **Benchmark Tested Answer:** `Imprisonment up to three months, or fine up to fifty thousand rupees, or both`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PECA Section 3]: Unauthorized access to information system or data
Unauthorized access to information system or data.—`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three months, or fine up to fifty thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_025.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_peca_0246__dev_rule_peca_030`
- **SFT Candidate:** `sft_multihop_peca_0246` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_030` (Category: `statutory_rule`)
- **Shared Provision:** `peca-4` (Chunks: `peca-4`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine up to one hundred thousand rupees, or both`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PECA Section 3]: Unauthorized access to information system or data
Unauthorized access to information system or data.—`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine up to one hundred thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_030.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_peca_0250__dev_rule_peca_026`
- **SFT Candidate:** `sft_multihop_peca_0250` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_026` (Category: `statutory_rule`)
- **Shared Provision:** `peca-11` (Chunks: `peca-11`)
- **Benchmark Tested Answer:** `Seven years, or fine, or both`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PECA Section 11]: Hate speech
Hate speech.— Whoever prepares or disseminates information, through any information syst`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Seven years, or fine, or both) tested by benchmark MCQ dev_rule_peca_026.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_multihop_peca_0252__dev_rule_peca_029`
- **SFT Candidate:** `sft_multihop_peca_0252` (Category: `multi_hop`, Mode: `standalone`)
- **Benchmark Question:** `dev_rule_peca_029` (Category: `statutory_rule`)
- **Shared Provision:** `peca-16` (Chunks: `peca-16`)
- **Benchmark Tested Answer:** `Imprisonment up to three years, or fine up to five million rupees, or both`
- **SFT Output Excerpt:** `This question requires reading two statutory provisions together:

Provision 1 — [PECA Section 15]: Making, obtaining, or supplying device for use in offence
Making, obtaining, or supplying device for`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three years, or fine up to five million rupees, or both) tested by benchmark MCQ dev_rule_peca_029.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0131__dev_rule_const_018`
- **SFT Candidate:** `sft_grounded_constitution_0131` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_018` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-9` (Chunks: `constitution-9`)
- **Benchmark Tested Answer:** `Save in accordance with law`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 9] — Security of person — provides:
Security of person. No person shall be deprived of life or liberty save in accordance with law.

Governing Prov`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Save in accordance with law) tested by benchmark MCQ dev_rule_const_018.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0133__dev_rule_const_019`
- **SFT Candidate:** `sft_grounded_constitution_0133` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_019` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10` (Chunks: `constitution-10`)
- **Benchmark Tested Answer:** `The right to consult and be defended by a legal practitioner of his choice`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 10] — Safeguards as to arrest and detention — provides:
Safeguards as to arrest and detention. (1) No person who is arrested shall be detained in c`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (The right to consult and be defended by a legal practitioner of his choice) tested by benchmark MCQ dev_rule_const_019.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0134__dev_rule_const_020`
- **SFT Candidate:** `sft_grounded_constitution_0134` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_020` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-10a` (Chunks: `constitution-10A`)
- **Benchmark Tested Answer:** `Right to fair trial for civil rights and criminal charges`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 10A] — Right to fair trial — provides:
Right to fair trial. For the determination of his civil rights and obligations or in any criminal charge aga`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Right to fair trial for civil rights and criminal charges) tested by benchmark MCQ dev_rule_const_020.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0138__dev_rule_const_021`
- **SFT Candidate:** `sft_grounded_constitution_0138` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_021` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-14` (Chunks: `constitution-14`)
- **Benchmark Tested Answer:** `No person shall be subjected to torture for the purpose of extracting evidence`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 14] — Inviolability of dignity of man, etc — provides:
Inviolability of dignity of man, etc. (1) The dignity of man and, subject to law, the privac`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (No person shall be subjected to torture for the purpose of extracting evidence) tested by benchmark MCQ dev_rule_const_021.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0144__dev_rule_const_024`
- **SFT Candidate:** `sft_grounded_constitution_0144` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_024` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-19a` (Chunks: `constitution-19A`)
- **Benchmark Tested Answer:** `Subject to regulation and reasonable restrictions imposed by law`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 19A] — Right to information — provides:
Right to information. Every citizen shall have the right to have access to information in all matters of pu`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Subject to regulation and reasonable restrictions imposed by law) tested by benchmark MCQ dev_rule_const_024.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0151__dev_rule_const_015`
- **SFT Candidate:** `sft_grounded_constitution_0151` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_015` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-25a` (Chunks: `constitution-25A`)
- **Benchmark Tested Answer:** `Five to sixteen years`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 25A] — Right to education — provides:
Right to education. The State shall provide free and compulsory education to all children of the age of five `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Five to sixteen years) tested by benchmark MCQ dev_rule_const_015.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_constitution_0177__dev_rule_const_016`
- **SFT Candidate:** `sft_grounded_constitution_0177` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_const_016` (Category: `statutory_rule`)
- **Shared Provision:** `constitution-51` (Chunks: `constitution-51`)
- **Benchmark Tested Answer:** `Three hundred and thirty-six seats`
- **SFT Output Excerpt:** `Based on the provided context, [Constitution Article 51] — National Assembly — provides:
National Assembly. (1) There shall be three hundred and thirty-six seats for members in the National Assembly, `
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Three hundred and thirty-six seats) tested by benchmark MCQ dev_rule_const_016.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0240__dev_rule_peca_025`
- **SFT Candidate:** `sft_grounded_peca_0240` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_025` (Category: `statutory_rule`)
- **Shared Provision:** `peca-3` (Chunks: `peca-3`)
- **Benchmark Tested Answer:** `Imprisonment up to three months, or fine up to fifty thousand rupees, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 3] — Unauthorized access to information system or data — provides:
Unauthorized access to information system or data.— Whoever with dishonest intention gai`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three months, or fine up to fifty thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_025.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0241__dev_rule_peca_030`
- **SFT Candidate:** `sft_grounded_peca_0241` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_030` (Category: `statutory_rule`)
- **Shared Provision:** `peca-4` (Chunks: `peca-4`)
- **Benchmark Tested Answer:** `Imprisonment up to six months, or fine up to one hundred thousand rupees, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 4] — Unauthorized copying or transmission of data — provides:
Unauthorized copying or transmission of data.— Whoever with dishonest intention and without a`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to six months, or fine up to one hundred thousand rupees, or both) tested by benchmark MCQ dev_rule_peca_030.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0247__dev_rule_peca_027`
- **SFT Candidate:** `sft_grounded_peca_0247` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_027` (Category: `statutory_rule`)
- **Shared Provision:** `peca-10` (Chunks: `peca-10`)
- **Benchmark Tested Answer:** `Fourteen years, or fine up to fifty million rupees, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 10] — Cyber terrorism — provides:
Cyber terrorism.— Whoever commits or threatens to commit any of the offences under sections 6, 7, 8 or 9, where the commi`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Fourteen years, or fine up to fifty million rupees, or both) tested by benchmark MCQ dev_rule_peca_027.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0248__dev_rule_peca_026`
- **SFT Candidate:** `sft_grounded_peca_0248` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_026` (Category: `statutory_rule`)
- **Shared Provision:** `peca-11` (Chunks: `peca-11`)
- **Benchmark Tested Answer:** `Seven years, or fine, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 11] — Hate speech — provides:
Hate speech.— Whoever prepares or disseminates information, through any information system or device, that advances or is lik`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Seven years, or fine, or both) tested by benchmark MCQ dev_rule_peca_026.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0251__dev_rule_peca_028`
- **SFT Candidate:** `sft_grounded_peca_0251` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_028` (Category: `statutory_rule`)
- **Shared Provision:** `peca-14` (Chunks: `peca-14`)
- **Benchmark Tested Answer:** `Imprisonment up to two years, or fine up to ten million rupees, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 14] — Electronic fraud — provides:
Electronic fraud.—Whoever with the intent for wrongful gain interferes with or uses any information system, device or da`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to two years, or fine up to ten million rupees, or both) tested by benchmark MCQ dev_rule_peca_028.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

### Pair: `sft_grounded_peca_0253__dev_rule_peca_029`
- **SFT Candidate:** `sft_grounded_peca_0253` (Category: `grounded_qa`, Mode: `grounded`)
- **Benchmark Question:** `dev_rule_peca_029` (Category: `statutory_rule`)
- **Shared Provision:** `peca-16` (Chunks: `peca-16`)
- **Benchmark Tested Answer:** `Imprisonment up to three years, or fine up to five million rupees, or both`
- **SFT Output Excerpt:** `Based on the provided context, [PECA Section 16] — Unauthorized use of identity information — provides:
Unauthorized use of identity information.— (1) Whoever obtains, sells, possesses, transmits or u`
- **Audit Finding:** SFT output provides the exact statutory rule/penalty (Imprisonment up to three years, or fine up to five million rupees, or both) tested by benchmark MCQ dev_rule_peca_029.
- **Recommended Action:** `QUARANTINE_FOR_LEGAL_REVIEW`

## 4. Legitimate Topical Overlap vs Contamination Safeguards
The audit confirmed key methodological boundaries:
- **Retrieval Questions (15 benchmark questions):** Retrieval questions assess whether the model can identify a statute/provision given an un-cited legal scenario. SFT rule records teach the substantive content *given* the cited section. Shared provisions here do NOT constitute answer leakage.
- **Factual Scenario Questions:** Benchmark scenario questions evaluate complex legal reasoning applied to unique hypothetical fact patterns (e.g., unauthorized USB copying, mob field disputes). No SFT candidate replicates the benchmark scenario narratives.
- **Direct Benchmark Leakage:** **Zero** exact question matches and zero normalized prompt collisions were found across the entire 61,280 pair matrix.

## 5. Certification & Review Status
All 766 SFT candidates remain strictly designated as `PENDING_LEGAL_REVIEW`. No records have been modified, approved, or deleted. Quarantined pairs are fully cataloged in `review/sft_benchmark_overlap_pairs.csv` for human legal sign-off.
