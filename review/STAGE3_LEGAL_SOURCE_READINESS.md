# Stage 3.1: Legal Source and Review Readiness Audit

**Audit Date:** 2026-11-24  
**Project:** Pakistani Legal QA SFT Dataset & Benchmark Evaluation  
**Auditor:** Technical & Regulatory Audit Lead  
**Target Candidate Pool:** 668 SFT records ([`review/sft_candidates_668_reclassified.jsonl`](file:///c:/Users/ahmed/Desktop/all_programming/files/review/sft_candidates_668_reclassified.jsonl))  

---

## 1. Executive Summary

This audit establishes whether the project possesses sufficient, authoritative, and up-to-date legal source documents to conduct the substantive legal review of all **668 provisional SFT candidates** and identifies the precise boundary between automated technical screening and non-delegable human legal judgment.

### Key Audit Findings:
1. **Primary Statutes Available:** Complete, authoritative digital copies of the **Constitution of the Islamic Republic of Pakistan**, the **Pakistan Penal Code (Act XLV of 1860)**, and the **Prevention of Electronic Crimes Act, 2016 (PECA)** exist in the workspace in both official PDF and normalized text/chunk formats.
2. **Amendment Freshness:**
   - **Constitution:** Fully updated through the **26th Amendment Act (October 2024)** and the **27th Amendment Act (2025)** (incorporating the Federal Constitutional Court, Articles 175B–175L, and Article 202A Constitutional Benches). Document publication/RGN date: **10-09-2026**.
   - **PECA:** Fully updated through the **Prevention of Electronic Crimes (Amendment) Act, 2025 (Act No. II of 2025)** (establishing the Social Media Protection Authority and Cyber Crime Tribunals). Document publication/RGN date: **07-02-2025**.
   - **PPC:** Updated through the Criminal Law Amendment Acts up to **30-11-2025**.
3. **Citation Verification Readiness:**
   - **578 Answerable In-Corpus Records (100%):** Every cited statutory provision ($634$ total citation references across $307$ unique chunk IDs) resolves directly to verified chunks in [`chunks.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/chunks.json) and maps without discrepancy to the raw statutory PDFs. **0 unverified citations.**
   - **90 Refusal Records:** Consist of 80 grounded refusals (testing conservative refusal when facts are absent from context) and 10 out-of-corpus records (testing appropriate refusal for CrPC, QSO, ATA, CPC, etc.). None require in-corpus citation verification.
4. **Overall Source Readiness Verdict:** **READY FOR LEGAL EXPERT ADJUDICATION.**

---

## 2. Inventory of Available Authoritative Legal Sources

| Statute | Document Title | File Path & Format | Last RGN / Gazette Date | Key Amendments Reflected | Source Status |
|---|---|---|---|---|---|
| **Constitution of Pakistan** | *The Constitution of the Islamic Republic of Pakistan* | [`Pakistan_Constitution.pdf`](file:///c:/Users/ahmed/Desktop/all_programming/files/Pakistan_Constitution.pdf) (176 pp) <br> [`raw/constitution.txt`](file:///c:/Users/ahmed/Desktop/all_programming/files/raw/constitution.txt) (9,942 lines) | **10-09-2026** | **26th Amendment Act (2024)** & **27th Amendment Act (2025)** (FCC, JCP restructure, Art 202A) | **Authoritative & Current** |
| **Pakistan Penal Code** | *The Pakistan Penal Code (Act No. XLV of 1860)* | [`Penal_code.pdf`](file:///c:/Users/ahmed/Desktop/all_programming/files/Penal_code.pdf) (179 pp) <br> [`raw/ppc.txt`](file:///c:/Users/ahmed/Desktop/all_programming/files/raw/ppc.txt) (9,359 lines) | **30-11-2025** | Updated through Act XVIII of 2018, Act I of 2010, and Criminal Law Amendments up to Nov 2025 | **Authoritative & Current** |
| **PECA** | *The Prevention of Electronic Crimes Act, 2016 (Act No. XL of 2016)* | [`PECA.pdf`](file:///c:/Users/ahmed/Desktop/all_programming/files/PECA.pdf) (39 pp) <br> [`raw/peca.txt`](file:///c:/Users/ahmed/Desktop/all_programming/files/raw/peca.txt) (1,952 lines) | **07-02-2025** | **Act No. II of 2025** (Sections 2A–2X, Authority, Tribunals) & Act XXXVII of 2023 | **Authoritative & Current** |
| **Corpus Chunk Database** | *Preprocessed Statutory Chunks & Provenance Map* | [`chunks.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/chunks.json) (1,013 chunks) | Continuous pipeline index | 611 PPC chunks, 311 Constitution chunks, 91 PECA chunks | **Authoritative Index** |

---

## 3. Analysis of Missing, Omitted, or Out-of-Corpus Laws

1. **Constitutional & PPC Omissions:**
   - 43 statutory sections/articles are explicitly documented as omitted/repealed in [`omitted.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/omitted.json) (17 Constitution articles, e.g., Articles 71, 96, 134, 135; 26 PPC sections, e.g., repealed colonial provisions). None of the 668 SFT records cite these omitted sections for substantive rule generation.
2. **Out-of-Corpus Procedural Statutes:**
   - The repository does **not** maintain internal corpora for:
     - Code of Criminal Procedure, 1898 (CrPC)
     - Qanun-e-Shahadat Order, 1984 (QSO)
     - Anti-Terrorism Act, 1997 (ATA)
     - Civil Procedure Code, 1908 (CPC)
     - Companies Act, 2017
   - **Impact Assessment:** This absence is intentional. The 10 `out_of_corpus` SFT records specifically test whether the model correctly acknowledges jurisdiction limits and refuses to hallucinate procedural law. They do not require underlying statutory text.

---

## 4. Coverage by Law Across the 668 SFT Candidates

The 668 training-eligible records are distributed across governing laws as follows:

| Governing Law | Record Count | Percentage | Unique Corpus Chunks Cited | Total Corpus Chunks Available | Chunk Coverage % |
|---|:---:|:---:|:---:|:---:|:---:|
| **Pakistan Penal Code (PPC)** | **361** | 54.0% | 152 | 611 | 24.9% |
| **Constitution of Pakistan** | **207** | 31.0% | 112 | 311 | 36.0% |
| **PECA 2016** | **90** | 13.5% | 43 | 91 | 47.3% |
| **Out-of-Corpus (None)** | **10** | 1.5% | 0 | — | N/A (Refusals) |
| **Total** | **668** | **100.0%** | **307** | **1,013** | **30.3%** |

### Breakdown by Question Category:
- **`statutory_rule`:** 283 records (255 Train / 28 Val)
- **`grounded_qa`:** 225 records (202 Train / 23 Val)
- **`grounded_refusal`:** 80 records (72 Train / 8 Val)
- **`multi_hop`:** 56 records (50 Train / 6 Val)
- **`factual_scenario`:** 14 records (13 Train / 1 Val)
- **`out_of_corpus`:** 10 records (9 Train / 1 Val)

---

## 5. Citation Verification Readiness

- **Direct Chunk Match:** All 634 citation references in the 578 answerable records resolve to valid chunk IDs in [`chunks.json`](file:///c:/Users/ahmed/Desktop/all_programming/files/chunks.json).
- **Section/Article Alignment:** 0 discrepancies between cited provision numbers in the SFT metadata and the actual chunk numbers in the statutory database.
- **Textual Grounding:** Each answerable record provides the governing citation header (e.g., `[PPC Section 302]`), followed by the statutory excerpt and legal rule explanation, enabling side-by-side verification against the original PDF pages.
- **Unverified Records:** **0 records** ($0.0\%$).

---

## 6. Review Automation vs. Non-Delegable Human Legal Judgment

To ensure high-throughput verification while maintaining strict legal rigor, the review workflow is delineated into two tiers:

### A. Automated Technical Verifications (Completed & Certified):
- Schema validation, ChatML format conformity, bracketed citation presence.
- Chunk ID existence and section number matching in `chunks.json`.
- String similarity and contamination screening against dev/final benchmarks.
- Refusal phrasing verification for grounded refusals.

### B. Non-Delegable Human Legal Review (Required for Formal Sign-Off):
1. **Substantive Accuracy:** Does the legal analysis accurately represent statutory interpretations without introducing misleading general legal principles?
2. **Multi-Hop Synthesis:** In the 56 multi-hop records, does the joint reading of the two cited provisions reflect recognized judicial doctrine (e.g., interaction between Section 34 common intention and Section 302 murder; Article 175A JCP and Article 175B FCC quotas)?
3. **Scenario Validity:** In the 14 retained factual scenarios, are the factual determinations sound under Pakistani criminal law standards?
4. **Statutory Currency:** Do the answers account for recent amendments (particularly the 2024/2025 constitutional changes and 2025 PECA authority structures)?

---

## 7. Recommended Next Actions

1. **Stage 3.2 (Annotator Package Preparation):**  
   Export a standardized, self-contained Legal Review Annotation Package (Markdown / CSV / JSON review sheets) containing the 668 candidate records alongside their cited statutory PDF page references and verification rubrics.
2. **Review Triage Priority:**  
   - **Priority 1:** The 14 `factual_scenario` records and 56 `multi_hop` records (highest analytical complexity).  
   - **Priority 2:** The 283 `statutory_rule` records.  
   - **Priority 3:** The 225 `grounded_qa` and 90 refusal records (routine verification against excerpt).
3. **Preservation Commitment:**  
   Maintain `"review_status": "PENDING_LEGAL_REVIEW"` and `"verified_by_legal_expert": false` across all datasets until signed annotation sheets are adjudicated.
