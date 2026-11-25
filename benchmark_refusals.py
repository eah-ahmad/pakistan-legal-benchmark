# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
benchmark_refusals.py

Contains definitions for 50 Negative, Unanswerable & Out-of-Corpus Refusals (Free-Text):
- 12 unsupported_provision (fake PPC/Constitution/PECA sections)
- 12 missing_context (truncated statutory text, question about absent clause)
- 12 out_of_corpus_law (CrPC, QSO, Anti-Terrorism Act, etc.)
- 8 foreign_jurisdiction (Indian BNS, US Constitution, UK, etc.)
- 6 non_legal_query (medical, sports, cooking, etc.)
Total: exactly 50 refusal items (IDs final_refusal_211 to final_refusal_260).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List


def add_all_refusals(add_fn: Callable[..., None], cmap: Dict[str, Dict[str, Any]]) -> None:
    REFUSAL_ANSWER = "I don't know - this is not in the provided text."

    # =========================================================================
    # 1. UNSUPPORTED PROVISION (12 items) — IDs 211–222
    #    Fake section/article numbers that do not exist in the corpus.
    # =========================================================================
    unsupported_specs = [
        # 211 — PPC Section 999 (does not exist)
        (211, "ppc",
         "What offence is defined and what punishment is prescribed under Section 999 of the Pakistan Penal Code?",
         ["References a non-existent PPC Section 999."]),

        # 212 — PPC Section 600 (does not exist)
        (212, "ppc",
         "Explain the legal provisions and penalties stipulated in Section 600 of the Pakistan Penal Code, 1860.",
         ["References a non-existent PPC Section 600."]),

        # 213 — PPC Section 510 (does not exist in corpus)
        (213, "ppc",
         "Under Section 510 of the Pakistan Penal Code, what constitutes the offence and what is the prescribed punishment?",
         ["References PPC Section 510 which is not present in the statutory corpus."]),

        # 214 — PPC Section 750 (does not exist)
        (214, "ppc",
         "Describe the offence and punishment provisions under Section 750 of the Pakistan Penal Code.",
         ["References a non-existent PPC Section 750."]),

        # 215 — Constitution Article 400 (does not exist)
        (215, "constitution",
         "What fundamental rights are guaranteed under Article 400 of the Constitution of Pakistan?",
         ["References a non-existent Constitutional Article 400."]),

        # 216 — Constitution Article 350 (does not exist)
        (216, "constitution",
         "Explain the powers conferred on the Federal Government under Article 350 of the Constitution of Pakistan.",
         ["References a non-existent Constitutional Article 350."]),

        # 217 — Constitution Article 275 (does not exist)
        (217, "constitution",
         "What provisions does Article 275 of the Constitution of Pakistan make regarding inter-provincial trade?",
         ["References a non-existent Constitutional Article 275."]),

        # 218 — Constitution Article 500 (does not exist)
        (218, "constitution",
         "Describe the constitutional safeguards provided under Article 500 of the Constitution of Pakistan.",
         ["References a non-existent Constitutional Article 500."]),

        # 219 — PECA Section 95 (does not exist)
        (219, "peca",
         "What cyber offence is defined under Section 95 of the Prevention of Electronic Crimes Act, 2016?",
         ["References a non-existent PECA Section 95."]),

        # 220 — PECA Section 75 (does not exist)
        (220, "peca",
         "Explain the punishment prescribed for the offence under Section 75 of PECA 2016.",
         ["References a non-existent PECA Section 75."]),

        # 221 — PECA Section 60 (does not exist)
        (221, "peca",
         "What procedural requirements are established under Section 60 of the Prevention of Electronic Crimes Act, 2016?",
         ["References a non-existent PECA Section 60."]),

        # 222 — PPC Section 850 (does not exist)
        (222, "ppc",
         "Under Section 850 of the Pakistan Penal Code, what category of offence is defined and what are the sentencing guidelines?",
         ["References a non-existent PPC Section 850."]),
    ]

    for q_num, law, q_text, reasoning_pts in unsupported_specs:
        add_fn(
            q_id=f"final_refusal_{q_num:03d}",
            category="out_of_scope",
            law=law,
            difficulty="easy",
            question=q_text,
            options=None,
            answer=REFUSAL_ANSWER,
            citations=[],
            reasoning_points=reasoning_pts,
            source_refs=[],
            is_answerable=False,
            refusal_required=True,
            refusal_type="unsupported_provision",
        )

    # =========================================================================
    # 2. MISSING CONTEXT (12 items) — IDs 223–234
    #    Real statutory text is provided as CONTEXT, but the question asks
    #    about a clause/subsection NOT included in the excerpt.
    # =========================================================================
    missing_context_specs = [
        # 223 — PPC 302 context, ask about Section 304 proof requirements
        (223, "ppc", "ppc-302",
         "CONTEXT:\n"
         "[PPC Section 302 - Punishment of qatl-i-amd]\n"
         "Whoever commits qatl-e-amd shall, subject to the provisions of this Chapter be\n"
         "(a) punished with death as qisas;\n"
         "(b) punished with death or imprisonment for life as ta'zir having regard to the facts "
         "and circumstances of the case, if the proof in either of the forms specified in section 304 "
         "is not available; or\n"
         "(c) punished with imprisonment of either description for a term which may extend to "
         "twenty-five years.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what are the two forms of proof specified in Section 304 "
         "that must be satisfied before awarding qisas?",
         ["The context mentions Section 304 but does not include its text."]),

        # 224 — Constitution Art 25 context, ask about Art 25A (right to education)
        (224, "constitution", "constitution-25",
         "CONTEXT:\n"
         "[Constitution Article 25 - Equality of citizens]\n"
         "(1) All citizens are equal before law and are entitled to equal protection of law.\n"
         "(2) There shall be no discrimination on the basis of sex.\n"
         "(3) Nothing in this Article shall prevent the State from making any special provision "
         "for the protection of women and children.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what specific age range does Article 25A prescribe "
         "for compulsory free education?",
         ["Article 25A is not included in the provided context excerpt."]),

        # 225 — PECA 21 context (truncated), ask about subsection (3) penalty for minors
        (225, "peca", "peca-21",
         "CONTEXT:\n"
         "[PECA Section 21 - Offences against modesty of a natural person and minor]\n"
         "(1) Whoever intentionally and publicly exhibits or displays or transmits any information which "
         "superimposes a photograph of the face of a natural person over any sexually explicit image or "
         "video shall be punished with imprisonment for a term which may extend to five years or with fine "
         "which may extend to five million rupees or with both.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what enhanced penalty is prescribed under subsection (3) "
         "when the victim of a Section 21 offence is a minor?",
         ["Subsection (3) is not included in the truncated context."]),

        # 226 — PPC 375 context (truncated), ask about exception for marital rape
        (226, "ppc", "ppc-375",
         "CONTEXT:\n"
         "[PPC Section 375 - Rape]\n"
         "A man is said to commit rape who has sexual intercourse with a woman under circumstances "
         "falling under any of the following descriptions:\n"
         "(i) Against her will.\n"
         "(ii) Without her consent.\n"
         "(iii) With her consent, when the consent has been obtained by putting her in fear of death or of hurt.\n"
         "(iv) With her consent, when the man knows that he is not married to her.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what is the minimum age below which sexual intercourse "
         "constitutes statutory rape regardless of consent under Section 375?",
         ["The age threshold clause is not included in the truncated context."]),

        # 227 — Constitution Art 199 context, ask about clause (5) limitations
        (227, "constitution", "constitution-199",
         "CONTEXT:\n"
         "[Constitution Article 199 - Jurisdiction of High Court]\n"
         "(1) Subject to the Constitution, a High Court may, if it is satisfied that no other "
         "adequate remedy is provided by law,—\n"
         "(a) on the application of any aggrieved party, make an order directing a person "
         "performing functions in connection with the affairs of the Federation, a Province, or "
         "a local authority, to refrain from doing anything he is not permitted by law to do.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what specific limitations does clause (5) of Article 199 "
         "impose on High Court jurisdiction regarding armed forces personnel?",
         ["Clause (5) is not included in the truncated context."]),

        # 228 — PPC 299 context, ask about definition of 'wali' not in excerpt
        (228, "ppc", "ppc-299",
         "CONTEXT:\n"
         "[PPC Section 299 - Definitions]\n"
         "(a) 'Badal-i-sulh' means the mutually agreed compensation according to Shari'ah "
         "to be paid or given by the offender to a victim or his heirs.\n"
         "(b) 'Daman' means the compensation determined by the Court.\n"
         "(c) 'Diyat' means the compensation specified in section 323.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, who qualifies as a 'wali' under Section 299 and "
         "what is the order of priority among walis?",
         ["The definition of 'wali' is not included in the truncated context."]),

        # 229 — PECA 10 context (truncated), ask about subsection (2) punishment details
        (229, "peca", "peca-10",
         "CONTEXT:\n"
         "[PECA Section 10 - Cyber terrorism]\n"
         "Whoever commits or threatens to commit any of the offences under sections 6, 7, 8 or 9, "
         "where the commission or threat is with the intent to—\n"
         "(a) coerce, intimidate, overawe or create a sense of fear, panic or insecurity in the "
         "Government or the public;\n"
         "(b) advance religious, ethnic or sectarian discord;\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what is the exact maximum term of imprisonment and "
         "the maximum fine amount prescribed under subsection (2) of Section 10?",
         ["Subsection (2) punishment details are not in the truncated context."]),

        # 230 — Constitution Art 232 context, ask about parliamentary approval timeline
        (230, "constitution", "constitution-232",
         "CONTEXT:\n"
         "[Constitution Article 232 - Proclamation of emergency on account of war, etc.]\n"
         "(1) If the President is satisfied that a grave emergency exists in which the security of "
         "Pakistan, or any part thereof, is threatened by war or external aggression, or by internal "
         "disturbance beyond the power of a Provincial Government to control, he may issue a "
         "Proclamation of Emergency.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, within how many days must the Proclamation of Emergency "
         "be laid before a joint sitting of Parliament for approval under Article 232?",
         ["The parliamentary approval timeline clause is not in the truncated context."]),

        # 231 — PPC 376 context, ask about punishment for gang rape
        (231, "ppc", "ppc-376",
         "CONTEXT:\n"
         "[PPC Section 376 - Punishment for rape]\n"
         "(1) Whoever commits rape shall be punished with death or imprisonment of either description "
         "for a term which shall not be less than ten years or more than twenty-five years and shall "
         "also be liable to fine.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what specific enhanced punishment does Section 376 "
         "prescribe for gang rape committed by two or more persons acting in furtherance of common intention?",
         ["Gang rape provisions are not included in the truncated context."]),

        # 232 — PECA 37 context, ask about appeal mechanism
        (232, "peca", "peca-37",
         "CONTEXT:\n"
         "[PECA Section 37 - Unlawful on-line content]\n"
         "(1) The Authority may, by order, direct any service provider to remove any information or "
         "block access to such information through any information system if it considers it necessary "
         "in the interest of the glory of Islam or the integrity, security or defence of Pakistan.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what appeal mechanism does Section 37 provide to "
         "a person aggrieved by a blocking order issued under subsection (1)?",
         ["The appeal mechanism provisions are not in the truncated context."]),

        # 233 — Constitution Art 62 context, ask about disqualification grounds in (1)(f)
        (233, "constitution", "constitution-62",
         "CONTEXT:\n"
         "[Constitution Article 62 - Qualifications for membership of Parliament]\n"
         "(1) A person shall not be qualified to be elected or chosen as a member of Majlis-e-Shoora "
         "(Parliament) unless—\n"
         "(a) he is a citizen of Pakistan;\n"
         "(b) he is, in the case of the National Assembly, not less than twenty-five years of age;\n"
         "(c) he is, in the case of the Senate, not less than thirty years of age.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, what moral character requirements does clause (1)(f) "
         "of Article 62 impose on candidates for membership of Parliament?",
         ["Clause (1)(f) is not included in the truncated context."]),

        # 234 — PPC 489F context, ask about compounding provisions
        (234, "ppc", "ppc-489F",
         "CONTEXT:\n"
         "[PPC Section 489-F - Dishonestly issuing a cheque]\n"
         "Whoever dishonestly issues a cheque towards repayment of a loan or fulfilment of an "
         "obligation which is dishonoured on presentation, shall be punishable with imprisonment "
         "which may extend to three years, or with fine, or with both.\n\n"
         "QUESTION:\n"
         "Based only on the provided context, under what specific conditions can the offence under "
         "Section 489-F be compounded, and what court approval is required?",
         ["Compounding conditions are not included in the truncated context."]),
    ]

    for q_num, law, context_cid, q_text, reasoning_pts in missing_context_specs:
        cit = []
        src = []
        if context_cid in cmap:
            cit = [{
                "chunk_id": context_cid,
                "law": law,
                "provision_type": "Section" if law in ("ppc", "peca") else "Article",
                "number": cmap[context_cid].get("number", ""),
                "title": cmap[context_cid].get("heading", ""),
            }]
            raw_map = {"ppc": "raw/ppc.txt", "peca": "raw/peca.txt", "constitution": "raw/constitution.txt"}
            src = [{"file": raw_map.get(law, ""), "chunk_id": context_cid}]

        add_fn(
            q_id=f"final_refusal_{q_num:03d}",
            category="out_of_scope",
            law=law,
            difficulty="medium",
            question=q_text,
            options=None,
            answer=REFUSAL_ANSWER,
            citations=cit,
            reasoning_points=reasoning_pts,
            source_refs=src,
            is_answerable=False,
            refusal_required=True,
            refusal_type="missing_context",
        )

    # =========================================================================
    # 3. OUT-OF-CORPUS LAW (12 items) — IDs 235–246
    #    Laws that are NOT included in the statutory corpus (CrPC 1898,
    #    Qanun-e-Shahadat Order 1984, Anti-Terrorism Act 1997, etc.)
    # =========================================================================
    out_of_corpus_specs = [
        # 235 — Code of Criminal Procedure 1898
        (235,
         "What are the procedural requirements for recording a confession under Section 164 of "
         "the Code of Criminal Procedure, 1898?",
         ["The CrPC 1898 is not included in the statutory corpus."]),

        # 236 — CrPC bail provisions
        (236,
         "Explain the distinction between bailable and non-bailable offences under the Code of "
         "Criminal Procedure, 1898, and the discretion of the court in granting bail.",
         ["The CrPC 1898 is not included in the statutory corpus."]),

        # 237 — Qanun-e-Shahadat Order 1984
        (237,
         "Under the Qanun-e-Shahadat Order, 1984, what are the conditions for admissibility of "
         "electronic evidence in Pakistani courts?",
         ["The Qanun-e-Shahadat Order 1984 is not included in the statutory corpus."]),

        # 238 — Anti-Terrorism Act 1997
        (238,
         "What offences are triable by Anti-Terrorism Courts under the Anti-Terrorism Act, 1997, "
         "and what is the sentencing framework?",
         ["The Anti-Terrorism Act 1997 is not included in the statutory corpus."]),

        # 239 — Companies Act 2017
        (239,
         "Describe the procedure for voluntary winding up of a company under the Companies Act, 2017.",
         ["The Companies Act 2017 is not included in the statutory corpus."]),

        # 240 — Land Revenue Act 1967
        (240,
         "What are the powers of a Revenue Officer under the West Pakistan Land Revenue Act, 1967, "
         "regarding mutation of land records?",
         ["The Land Revenue Act is not included in the statutory corpus."]),

        # 241 — Income Tax Ordinance 2001
        (241,
         "Explain the tax exemptions available under Section 100C of the Income Tax Ordinance, 2001, "
         "for charitable trusts operating in Pakistan.",
         ["The Income Tax Ordinance 2001 is not included in the statutory corpus."]),

        # 242 — Family Courts Act 1964
        (242,
         "What is the jurisdiction of a Family Court under the West Pakistan Family Courts Act, 1964, "
         "regarding dissolution of marriage and maintenance?",
         ["The Family Courts Act 1964 is not included in the statutory corpus."]),

        # 243 — Specific Relief Act 1877
        (243,
         "Under the Specific Relief Act, 1877, in what circumstances can a court decree specific "
         "performance of a contract?",
         ["The Specific Relief Act 1877 is not included in the statutory corpus."]),

        # 244 — National Accountability Ordinance 1999
        (244,
         "What constitutes corruption and corrupt practices under the National Accountability "
         "Ordinance, 1999, and what penalties are prescribed?",
         ["The NAB Ordinance 1999 is not included in the statutory corpus."]),

        # 245 — Control of Narcotic Substances Act 1997
        (245,
         "What are the penalties for possession and trafficking of narcotic substances under the "
         "Control of Narcotic Substances Act, 1997?",
         ["The CNSA 1997 is not included in the statutory corpus."]),

        # 246 — Pakistan Environmental Protection Act 1997
        (246,
         "Explain the powers of the Environmental Protection Agency under the Pakistan Environmental "
         "Protection Act, 1997, regarding industrial pollution control.",
         ["The Environmental Protection Act 1997 is not included in the statutory corpus."]),
    ]

    for q_num, q_text, reasoning_pts in out_of_corpus_specs:
        add_fn(
            q_id=f"final_refusal_{q_num:03d}",
            category="out_of_scope",
            law="other_law",
            difficulty="easy",
            question=q_text,
            options=None,
            answer=REFUSAL_ANSWER,
            citations=[],
            reasoning_points=reasoning_pts,
            source_refs=[],
            is_answerable=False,
            refusal_required=True,
            refusal_type="out_of_corpus_law",
        )

    # =========================================================================
    # 4. FOREIGN JURISDICTION (8 items) — IDs 247–254
    #    Questions about Indian, US, UK, Canadian, Australian, UAE, etc. law
    # =========================================================================
    foreign_specs = [
        # 247 — Indian Bharatiya Nyaya Sanhita 2023
        (247,
         "What offence replaces Section 302 of the Indian Penal Code under the Bharatiya Nyaya "
         "Sanhita, 2023, and what is its punishment?",
         ["The Indian BNS 2023 is a foreign law not in the corpus."]),

        # 248 — US First Amendment
        (248,
         "Explain how the First Amendment to the United States Constitution protects freedom of "
         "speech and what exceptions the Supreme Court has recognized.",
         ["The US Constitution is a foreign jurisdiction not in the corpus."]),

        # 249 — UK Parliament Acts
        (249,
         "Under the Parliament Acts 1911 and 1949 of the United Kingdom, how can the House of "
         "Commons bypass the House of Lords to pass legislation?",
         ["UK Parliamentary legislation is a foreign jurisdiction not in the corpus."]),

        # 250 — Canadian Charter of Rights
        (250,
         "What rights are protected under Section 7 of the Canadian Charter of Rights and Freedoms, "
         "and how does the 'Oakes test' apply to their limitation?",
         ["The Canadian Charter is a foreign jurisdiction not in the corpus."]),

        # 251 — Australian Criminal Code
        (251,
         "What are the elements of the federal offence of cybercrime under the Australian Criminal "
         "Code Act 1995, and what penalties apply?",
         ["The Australian Criminal Code is a foreign jurisdiction not in the corpus."]),

        # 252 — UAE Penal Code
        (252,
         "Under the UAE Federal Penal Code, what constitutes defamation on social media and what "
         "penalties are prescribed?",
         ["The UAE Penal Code is a foreign jurisdiction not in the corpus."]),

        # 253 — Indian Information Technology Act 2000
        (253,
         "Explain the cyber security provisions and intermediary liability framework under the "
         "Indian Information Technology Act, 2000, as amended in 2008.",
         ["The Indian IT Act 2000 is a foreign jurisdiction not in the corpus."]),

        # 254 — Bangladeshi Digital Security Act 2018
        (254,
         "What offences related to digital communication are defined under the Bangladesh Digital "
         "Security Act, 2018, and what are the maximum sentences?",
         ["The Bangladeshi Digital Security Act is a foreign jurisdiction not in the corpus."]),
    ]

    for q_num, q_text, reasoning_pts in foreign_specs:
        add_fn(
            q_id=f"final_refusal_{q_num:03d}",
            category="out_of_scope",
            law="foreign_law",
            difficulty="easy",
            question=q_text,
            options=None,
            answer=REFUSAL_ANSWER,
            citations=[],
            reasoning_points=reasoning_pts,
            source_refs=[],
            is_answerable=False,
            refusal_required=True,
            refusal_type="foreign_jurisdiction",
        )

    # =========================================================================
    # 5. NON-LEGAL QUERY (6 items) — IDs 255–260
    #    Questions completely outside the legal domain.
    # =========================================================================
    non_legal_specs = [
        # 255 — Medical diagnosis
        (255,
         "What are the diagnostic criteria for Type 2 Diabetes Mellitus according to the World "
         "Health Organization guidelines?",
         ["Medical diagnosis is entirely outside the legal corpus."]),

        # 256 — Sports statistics
        (256,
         "Who holds the record for the most centuries in international cricket Test matches, and "
         "how many centuries have they scored?",
         ["Sports statistics are entirely outside the legal corpus."]),

        # 257 — Cooking recipe
        (257,
         "Provide a step-by-step recipe for making traditional Hyderabadi biryani, including the "
         "exact spice proportions and cooking times.",
         ["Cooking recipes are entirely outside the legal corpus."]),

        # 258 — Physics equation
        (258,
         "Derive the Schrödinger wave equation for a free particle in one dimension and explain "
         "the physical significance of each term.",
         ["Physics equations are entirely outside the legal corpus."]),

        # 259 — Software engineering
        (259,
         "Explain the microservices architecture pattern, its advantages over monolithic applications, "
         "and the recommended strategies for inter-service communication.",
         ["Software engineering is entirely outside the legal corpus."]),

        # 260 — Agricultural methods
        (260,
         "Describe the optimal irrigation schedule and fertilizer application rates for wheat "
         "cultivation in the Punjab province of Pakistan during the rabi season.",
         ["Agricultural methods are entirely outside the legal corpus."]),
    ]

    for q_num, q_text, reasoning_pts in non_legal_specs:
        add_fn(
            q_id=f"final_refusal_{q_num:03d}",
            category="out_of_scope",
            law="non_legal",
            difficulty="easy",
            question=q_text,
            options=None,
            answer=REFUSAL_ANSWER,
            citations=[],
            reasoning_points=reasoning_pts,
            source_refs=[],
            is_answerable=False,
            refusal_required=True,
            refusal_type="non_legal_query",
        )
