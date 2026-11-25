# Independent Review of Final Benchmark Contamination & Leakage Findings

**Review Execution Date:** 2026-11-24  
**Total Flagged Pairs Evaluated:** **61** (59 Answer Leakage + 2 Scenario Leakage)  
**Evaluated Benchmark Suite:** [`tests/benchmark_test.json`](file:///C:/Users/ahmed/Desktop/all_programming/files/tests/benchmark_test.json) (320 items)  
**Evaluated Provisional Dataset:** [`review/sft_candidates_provisional_clean.jsonl`](file:///C:/Users/ahmed/Desktop/all_programming/files/review/sft_candidates_provisional_clean.jsonl) (725 items)  

## 1. Executive Summary & Verdict

An exhaustive, independent review was performed on all 61 flagged pairs to distinguish genuine evaluation leakage from benign shared statutory topic overlap and false positives.

### Adjudication Breakdown

| Recommendation | Pair Count | Description | Action Required |
|---|:---:|---|---|
| `EXCLUDE_FROM_TRAINING` | **59** | Candidate directly teaches exact tested benchmark option/fact | Quarantine into excluded set |
| `KEEP` | **2** | False positive or legitimate general statutory rule without scenario compromise | Retain in training dataset |
| **Total** | **61** | — | — |

### Unique Records Impact Summary

- **Unique SFT Records Recommended for Exclusion (`EXCLUDE_FROM_TRAINING`):** **57**
- **Unique SFT Records Validated as Safe (`KEEP` / False Positives):** **2**
- **Unique Benchmark Questions Protected from Evaluation Leakage:** **24**
- **Audit False Positive Count:** **2** (Both `SCENARIO_LEAKAGE` pairs were determined to be benign topical overlap because SFT candidates lacked the tested narrative facts).

## 2. False Positive Analysis

### Pair `sft_scenario_ppc_0039__final_scen_ft_ppc_162`
- **Original Classification:** `SCENARIO_LEAKAGE` -> **Independent Verdict:** `KEEP`
- **Benchmark Question:** In the middle of the night, a homeowner awakens to find two armed burglars breaking through his residential bedroom window with crowbars and firearms. Believing his family is in mortal danger, the homeowner fires a licensed shotgun, killing one burglar. Evaluate whether the right of private defence of property shields the homeowner under Section 103 PPC.
- **SFT Input:** What rule or requirement does [PPC Section 103] — "When the right of private defence of property extends to causing death" — establish under the Pakistan Penal Code?
- **Reasoning:** Audit flagged scenario word overlap on general statutory terminology. However, SFT candidate sft_scenario_ppc_0039 is a statutory definition query and does NOT contain the specific narrative facts, scenario characters, or situation tested by benchmark final_scen_ft_ppc_162. The scenario in the benchmark remains completely uncompromised.

### Pair `sft_scenario_ppc_0084__final_scen_mcq_ppc_121`
- **Original Classification:** `SCENARIO_LEAKAGE` -> **Independent Verdict:** `KEEP`
- **Benchmark Question:** A mob of six armed individuals carrying firearms and axes forcibly storms a commercial plaza to evict tenants, firing shots in the air and breaking display windows. Which specific provision of the Pakistan Penal Code directly penalizes their conduct?
- **SFT Input:** A situation arises in which: "Whoever is guilty of rioting, being armed with a deadly weapon or with anything which, used as a weapon of offence, is l". Which provision of the Pakistan Penal Code is most directly engaged, and what statutory consequence does it prescribe?
- **Reasoning:** Audit flagged scenario word overlap on general statutory terminology. However, SFT candidate sft_scenario_ppc_0084 is a statutory definition query and does NOT contain the specific narrative facts, scenario characters, or situation tested by benchmark final_scen_mcq_ppc_121. The scenario in the benchmark remains completely uncompromised.

## 3. Confirmed Evaluation Leakage Pairs (Sample Overview)

| SFT ID | Benchmark ID | Statute / Section | Tested Fact / Option | Recommended Action |
|---|---|---|---|:---:|
| `sft_rule_ppc_0016` | `final_rule_ppc_001` | `ppc-21` | `Every commissioned officer in the Military, Naval,...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_ppc_0074` | `final_rule_ppc_006` | `ppc-82` | `Under ten years of age...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_ppc_0088` | `final_rule_ppc_008` | `ppc-96` | `Nothing is an offence which is done in the exercis...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_constitution_0098` | `final_rule_const_063` | `constitution-4` | `To enjoy the protection of law and to be treated i...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_constitution_0112` | `final_rule_const_073` | `constitution-16` | `Every citizen shall have the right to assemble pea...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_constitution_0122` | `final_rule_const_079` | `constitution-25` | `Nothing in this Article shall prevent the State fr...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_constitution_0148` | `final_rule_const_084` | `constitution-50` | `The President and two Houses to be known respectiv...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_constitution_0157` | `final_rule_const_087` | `constitution-59` | `Ninety-six members...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_peca_0193` | `final_rule_peca_103` | `peca-5` | `Imprisonment which may extend to two years, or wit...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_peca_0194` | `final_rule_peca_104` | `peca-6` | `Imprisonment which may extend to three years, or w...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_peca_0195` | `final_rule_peca_105` | `peca-7` | `Imprisonment for a term which may extend to five y...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_peca_0196` | `final_rule_peca_106` | `peca-8` | `Imprisonment which may extend to seven years, or w...` | `EXCLUDE_FROM_TRAINING` |
| `sft_rule_peca_0197` | `final_rule_peca_107` | `peca-9` | `Preparing or disseminating information with intent...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_ppc_0001` | `final_rule_ppc_001` | `ppc-21` | `Every commissioned officer in the Military, Naval,...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_ppc_0055` | `final_rule_ppc_015` | `ppc-120B` | `In the same manner as if he had abetted such offen...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0118` | `final_rule_peca_103` | `peca-5` | `Imprisonment which may extend to two years, or wit...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0119` | `final_rule_peca_104` | `peca-6` | `Imprisonment which may extend to three years, or w...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0121` | `final_rule_peca_106` | `peca-8` | `Imprisonment which may extend to seven years, or w...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0122` | `final_rule_peca_107` | `peca-9` | `Preparing or disseminating information with intent...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0125` | `final_rule_peca_110` | `peca-12` | `Imprisonment for a term which may extend to seven ...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0126` | `final_rule_peca_111` | `peca-13` | `Imprisonment of either description for a term whic...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0128` | `final_rule_peca_113` | `peca-15` | `Imprisonment for a term which may extend to six mo...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0130` | `final_rule_peca_115` | `peca-17` | `Imprisonment for a term which may extend to three ...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0131` | `final_rule_peca_116` | `peca-18` | `Imprisonment which may extend to three years, or w...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0132` | `final_rule_peca_117` | `peca-19` | `Imprisonment of either description for a term whic...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0133` | `final_rule_peca_118` | `peca-20` | `Intentionally and publicly exhibiting or transmitt...` | `EXCLUDE_FROM_TRAINING` |
| `sft_scenario_peca_0139` | `final_rule_peca_119` | `peca-23` | `Imprisonment for a term which may extend to two ye...` | `EXCLUDE_FROM_TRAINING` |
| `sft_multihop_ppc_0008` | `final_rule_ppc_001` | `ppc-21` | `Every commissioned officer in the Military, Naval,...` | `EXCLUDE_FROM_TRAINING` |
| `sft_multihop_ppc_0044` | `final_rule_ppc_008` | `ppc-96` | `Nothing is an offence which is done in the exercis...` | `EXCLUDE_FROM_TRAINING` |
| `sft_multihop_ppc_0057` | `final_rule_ppc_015` | `ppc-120B` | `In the same manner as if he had abetted such offen...` | `EXCLUDE_FROM_TRAINING` |

*(Showing 30 of 59 confirmed leakage pairs. Full pair details recorded in JSON report)*

## 4. Dataset Invariant & Preservation Notice

- **No Dataset Modifications:** Zero candidate records were moved, altered, or deleted during this independent review.
- **Review Status:** All records remain strictly in `PENDING_LEGAL_REVIEW` status (`verified_by_legal_expert: false`).
- **Training Segregation:** Fine-tuning must not be initiated until the 59 confirmed leakage SFT candidates are officially quarantined.
