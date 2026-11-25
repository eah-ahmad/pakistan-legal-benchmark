# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
benchmark_retrieval.py

Contains definitions for 60 Natural-Language Information Retrieval Inquiries (Free-Text):
- 30 PPC (final_ret_261 to final_ret_290)
- 20 Constitution (final_ret_291 to final_ret_310)
- 10 PECA (final_ret_311 to final_ret_320)
Total: exactly 60 retrieval items.

Each question is a natural-language description of a legal concept/situation that
maps to a specific statutory provision. Question wording must NOT use the statutory
heading verbatim (heading_overlap_ratio < 0.35).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List


def add_all_retrievals(add_fn: Callable[..., None], cmap: Dict[str, Dict[str, Any]]) -> None:

    # =========================================================================
    # 1. PPC RETRIEVAL (30 items) — IDs 261–290
    # =========================================================================
    ppc_ret_specs = [
        # 261 — ppc-131: Abetting mutiny
        (261, "ppc-131", "ppc",
         "Which provision of the Pakistan Penal Code penalizes a person who encourages or incites soldiers, sailors, or airmen to disobey their commanding officers or desert military duty?",
         "Section 131 of the Pakistan Penal Code. [PPC Section 131]",
         ["Identifies Section 131 PPC dealing with abetment of mutiny and seduction of military personnel."]),

        # 262 — ppc-153A: Promoting enmity between groups
        (262, "ppc-153A", "ppc",
         "Under the Pakistan Penal Code, which section makes it a criminal offence to incite hatred or hostility between different religious, racial, linguistic, or regional groups within Pakistan?",
         "Section 153-A of the Pakistan Penal Code. [PPC Section 153-A]",
         ["Identifies Section 153-A PPC addressing promotion of enmity between groups."]),

        # 263 — ppc-170: Personating a public servant
        (263, "ppc-170", "ppc",
         "Which PPC provision covers the offence where a person falsely pretends to hold public office or impersonates a government official to exercise authority?",
         "Section 170 of the Pakistan Penal Code. [PPC Section 170]",
         ["Identifies Section 170 PPC for personation of public servants."]),

        # 264 — ppc-186: Obstructing public servant
        (264, "ppc-186", "ppc",
         "Under the PPC, which section applies when someone deliberately prevents or hinders a government officer from carrying out their lawful official duties?",
         "Section 186 of the Pakistan Penal Code. [PPC Section 186]",
         ["Identifies Section 186 PPC for obstructing public servants in discharge of functions."]),

        # 265 — ppc-216: Harbouring offender
        (265, "ppc-216", "ppc",
         "Which provision of the PPC punishes a person who knowingly shelters or conceals a fugitive who has escaped from legal custody or whose arrest has been ordered?",
         "Section 216 of the Pakistan Penal Code. [PPC Section 216]",
         ["Identifies Section 216 PPC for harbouring escaped offenders."]),

        # 266 — ppc-224: Resistance to lawful apprehension
        (266, "ppc-224", "ppc",
         "Under the PPC, which section punishes a person who resists or physically obstructs their own lawful arrest by a police officer?",
         "Section 224 of the Pakistan Penal Code. [PPC Section 224]",
         ["Identifies Section 224 PPC for resistance to lawful apprehension."]),

        # 267 — ppc-268: Public nuisance
        (267, "ppc-268", "ppc",
         "Which PPC section defines the offence committed by a person whose act or illegal omission causes common injury, danger, or annoyance to the general public or to persons residing in the neighbourhood?",
         "Section 268 of the Pakistan Penal Code. [PPC Section 268]",
         ["Identifies Section 268 PPC for the definition of public nuisance."]),

        # 268 — ppc-279: Rash driving
        (268, "ppc-279", "ppc",
         "Under the PPC, which section addresses the offence of driving or riding any vehicle on a public road in such a reckless or negligent manner that it endangers the life or safety of others?",
         "Section 279 of the Pakistan Penal Code. [PPC Section 279]",
         ["Identifies Section 279 PPC for rash driving or riding on public ways."]),

        # 269 — ppc-289: Negligent conduct with animals
        (269, "ppc-289", "ppc",
         "Which PPC provision penalizes a person who negligently fails to guard a dangerous animal under their charge, thereby endangering human life or causing likely injury?",
         "Section 289 of the Pakistan Penal Code. [PPC Section 289]",
         ["Identifies Section 289 PPC for negligent conduct with respect to animals."]),

        # 270 — ppc-292: Sale of obscene material
        (270, "ppc-292", "ppc",
         "Under the PPC, which section makes it an offence to sell, distribute, publicly exhibit, or put into circulation any obscene book, pamphlet, drawing, or representation?",
         "Section 292 of the Pakistan Penal Code. [PPC Section 292]",
         ["Identifies Section 292 PPC for sale and distribution of obscene materials."]),

        # 271 — ppc-294: Obscene acts
        (271, "ppc-294", "ppc",
         "Which PPC section penalizes a person who performs any obscene act or sings any obscene song in or near a public place, causing annoyance to others?",
         "Section 294 of the Pakistan Penal Code. [PPC Section 294]",
         ["Identifies Section 294 PPC for obscene acts and songs."]),

        # 272 — ppc-337K: Hurt to extort confession
        (272, "ppc-337K", "ppc",
         "Under the PPC, which section addresses the offence of deliberately causing bodily harm to a detained person in order to extract a confession or force them to reveal the location of hidden property?",
         "Section 337-K of the Pakistan Penal Code. [PPC Section 337-K]",
         ["Identifies Section 337-K PPC for causing hurt to extort confession."]),

        # 273 — ppc-338: Isqat-i-Haml
        (273, "ppc-338", "ppc",
         "Which provision of the PPC defines the offence of causing miscarriage or termination of pregnancy (Isqat-i-Haml) of a woman?",
         "Section 338 of the Pakistan Penal Code. [PPC Section 338]",
         ["Identifies Section 338 PPC for the offence of Isqat-i-Haml."]),

        # 274 — ppc-338A: Punishment for Isqat-i-Haml
        (274, "ppc-338A", "ppc",
         "Under the PPC, which section prescribes the specific punishment for the offence of causing the termination of pregnancy before the organs are formed?",
         "Section 338-A of the Pakistan Penal Code. [PPC Section 338-A]",
         ["Identifies Section 338-A PPC for punishment for Isqat-i-haml."]),

        # 275 — ppc-341: Wrongful restraint
        (275, "ppc-341", "ppc",
         "Which PPC section prescribes the punishment for a person who wrongfully restrains another person by voluntarily obstructing their path so as to prevent them from proceeding in any direction?",
         "Section 341 of the Pakistan Penal Code. [PPC Section 341]",
         ["Identifies Section 341 PPC for punishment of wrongful restraint."]),

        # 276 — ppc-342: Wrongful confinement
        (276, "ppc-342", "ppc",
         "Under the PPC, which section punishes a person who wrongfully confines another by restricting their movement within defined boundaries and preventing them from leaving?",
         "Section 342 of the Pakistan Penal Code. [PPC Section 342]",
         ["Identifies Section 342 PPC for punishment of wrongful confinement."]),

        # 277 — ppc-349: Force
        (277, "ppc-349", "ppc",
         "Which PPC section defines what constitutes 'force' against another person, involving causing motion, change of motion, or cessation of motion in a person's body?",
         "Section 349 of the Pakistan Penal Code. [PPC Section 349]",
         ["Identifies Section 349 PPC for the statutory definition of force."]),

        # 278 — ppc-350: Criminal force
        (278, "ppc-350", "ppc",
         "Under the PPC, which section defines the concept of 'criminal force' as the intentional use of force against a person without their consent in order to commit an offence or cause injury, fear, or annoyance?",
         "Section 350 of the Pakistan Penal Code. [PPC Section 350]",
         ["Identifies Section 350 PPC for the statutory definition of criminal force."]),

        # 279 — ppc-352: Assault or criminal force on grave provocation
        (279, "ppc-352", "ppc",
         "Which PPC provision prescribes the penalty for committing assault or using criminal force against a person otherwise than on grave and sudden provocation?",
         "Section 352 of the Pakistan Penal Code. [PPC Section 352]",
         ["Identifies Section 352 PPC for punishment of assault or criminal force without grave provocation."]),

        # 280 — ppc-369: Kidnapping child to steal
        (280, "ppc-369", "ppc",
         "Under the PPC, which section addresses the offence of kidnapping or abducting a child under the age of ten years with the intention of stealing articles from the child's person?",
         "Section 369 of the Pakistan Penal Code. [PPC Section 369]",
         ["Identifies Section 369 PPC for kidnapping a child under ten to steal from them."]),

        # 281 — ppc-377: Unnatural offences
        (281, "ppc-377", "ppc",
         "Which PPC section criminalizes carnal intercourse against the order of nature with any man, woman, or animal?",
         "Section 377 of the Pakistan Penal Code. [PPC Section 377]",
         ["Identifies Section 377 PPC for unnatural offences."]),

        # 282 — ppc-384: Extortion punishment
        (282, "ppc-384", "ppc",
         "Under the PPC, which section prescribes the punishment for a person who obtains property or valuable security from another by putting that person in fear of injury?",
         "Section 384 of the Pakistan Penal Code. [PPC Section 384]",
         ["Identifies Section 384 PPC for punishment of extortion."]),

        # 283 — ppc-385: Putting in fear for extortion
        (283, "ppc-385", "ppc",
         "Which PPC section applies when a person places another in fear of physical or reputational injury in order to dishonestly induce them to deliver property or a valuable security?",
         "Section 385 of the Pakistan Penal Code. [PPC Section 385]",
         ["Identifies Section 385 PPC for putting person in fear of injury for extortion."]),

        # 284 — ppc-411: Receiving stolen property
        (284, "ppc-411", "ppc",
         "Under the PPC, which section punishes a person who dishonestly receives or retains any stolen property, knowing or having reason to believe the property to be stolen?",
         "Section 411 of the Pakistan Penal Code. [PPC Section 411]",
         ["Identifies Section 411 PPC for dishonestly receiving stolen property."]),

        # 285 — ppc-417: Cheating punishment
        (285, "ppc-417", "ppc",
         "Which PPC provision prescribes the punishment for the basic offence of cheating, where a person deceives another and thereby dishonestly induces the person deceived to deliver property?",
         "Section 417 of the Pakistan Penal Code. [PPC Section 417]",
         ["Identifies Section 417 PPC for punishment for cheating."]),

        # 286 — ppc-426: Mischief punishment
        (286, "ppc-426", "ppc",
         "Under the PPC, which section prescribes the penalty for the offence of mischief, involving the intentional destruction or diminution in value of another person's property?",
         "Section 426 of the Pakistan Penal Code. [PPC Section 426]",
         ["Identifies Section 426 PPC for punishment for mischief."]),

        # 287 — ppc-448: House-trespass punishment
        (287, "ppc-448", "ppc",
         "Which PPC section prescribes the penalty for entering or remaining in a building used as a human dwelling without the occupant's consent?",
         "Section 448 of the Pakistan Penal Code. [PPC Section 448]",
         ["Identifies Section 448 PPC for punishment for house-trespass."]),

        # 288 — ppc-468: Forgery for cheating
        (288, "ppc-468", "ppc",
         "Under the PPC, which section addresses the aggravated offence of committing forgery with the specific intent of using the forged document to cheat another person?",
         "Section 468 of the Pakistan Penal Code. [PPC Section 468]",
         ["Identifies Section 468 PPC for forgery for the purpose of cheating."]),

        # 289 — ppc-309: Waiver of qisas
        (289, "ppc-309", "ppc",
         "Which PPC section governs the right of the legal heirs of a murder victim to voluntarily pardon the offender by waiving their right to capital punishment as qisas?",
         "Section 309 of the Pakistan Penal Code. [PPC Section 309]",
         ["Identifies Section 309 PPC for waiver (afw) of qisas in qatl-i-amd."]),

        # 290 — ppc-311: Ta'zir after waiver
        (290, "ppc-311", "ppc",
         "Under the PPC, which section empowers a court to still impose imprisonment even after the victim's heirs have pardoned the murderer, particularly when the offender poses a continuing threat to society?",
         "Section 311 of the Pakistan Penal Code. [PPC Section 311]",
         ["Identifies Section 311 PPC for ta'zir after waiver or compounding of qisas."]),
    ]

    for q_num, cid, law, q_text, ans_text, reasoning_pts in ppc_ret_specs:
        chunk = cmap.get(cid, {})
        add_fn(
            q_id=f"final_ret_{q_num:03d}",
            category="retrieval",
            law=law,
            difficulty="medium",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": law,
                "provision_type": "Section",
                "number": chunk.get("number", ""),
                "title": chunk.get("heading", ""),
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/ppc.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none",
        )

    # =========================================================================
    # 2. CONSTITUTION RETRIEVAL (20 items) — IDs 291–310
    # =========================================================================
    const_ret_specs = [
        # 291 — constitution-2: State religion
        (291, "constitution-2", "constitution",
         "Which Article of the Constitution of Pakistan declares the official religion of the state?",
         "Article 2 of the Constitution of Pakistan. [Constitution Article 2]",
         ["Identifies Article 2 establishing Islam as the State religion."]),

        # 292 — constitution-3: Elimination of exploitation
        (292, "constitution-3", "constitution",
         "Which constitutional article sets out the state's duty to ensure the elimination of all forms of exploitation and to ensure equitable distribution of material resources?",
         "Article 3 of the Constitution of Pakistan. [Constitution Article 3]",
         ["Identifies Article 3 addressing elimination of exploitation."]),

        # 293 — constitution-5: Loyalty and obedience
        (293, "constitution-5", "constitution",
         "Under the Constitution of Pakistan, which article establishes the obligation of every citizen to maintain loyalty to the state and obedience to the Constitution and law?",
         "Article 5 of the Constitution of Pakistan. [Constitution Article 5]",
         ["Identifies Article 5 requiring loyalty to State and obedience to Constitution."]),

        # 294 — constitution-7: Definition of the State
        (294, "constitution-7", "constitution",
         "Which article of the Pakistani Constitution provides the formal definition of what entities constitute 'the State' for the purpose of enforcing fundamental rights?",
         "Article 7 of the Constitution of Pakistan. [Constitution Article 7]",
         ["Identifies Article 7 defining the State."]),

        # 295 — constitution-21: Tax and religion
        (295, "constitution-21", "constitution",
         "Which constitutional provision protects citizens from being compelled to pay any special tax whose proceeds are specifically allocated for the propagation or maintenance of a religion other than their own?",
         "Article 21 of the Constitution of Pakistan. [Constitution Article 21]",
         ["Identifies Article 21 safeguarding against taxation for a particular religion."]),

        # 296 — constitution-22: Religious education
        (296, "constitution-22", "constitution",
         "Under the Constitution of Pakistan, which article protects students in educational institutions from being compelled to receive religious instruction or attend religious ceremonies other than those of their own denomination?",
         "Article 22 of the Constitution of Pakistan. [Constitution Article 22]",
         ["Identifies Article 22 safeguarding religious freedom in educational institutions."]),

        # 297 — constitution-26: Access to public places
        (297, "constitution-26", "constitution",
         "Which constitutional article prohibits discrimination based on race, religion, caste, sex, residence, or place of birth in access to places of public entertainment or resort?",
         "Article 26 of the Constitution of Pakistan. [Constitution Article 26]",
         ["Identifies Article 26 on non-discrimination in access to public places."]),

        # 298 — constitution-27: Discrimination in services
        (298, "constitution-27", "constitution",
         "Under the Pakistani Constitution, which article provides safeguards against discrimination in recruitment to government services on the basis of race, religion, caste, sex, residence, or place of birth?",
         "Article 27 of the Constitution of Pakistan. [Constitution Article 27]",
         ["Identifies Article 27 safeguarding against discrimination in services."]),

        # 299 — constitution-28: Language and culture
        (299, "constitution-28", "constitution",
         "Which article of the Pakistani Constitution guarantees the right of any section of citizens with a distinct language, script, or culture to preserve and promote the same?",
         "Article 28 of the Constitution of Pakistan. [Constitution Article 28]",
         ["Identifies Article 28 preserving language, script and culture."]),

        # 300 — constitution-37: Social justice
        (300, "constitution-37", "constitution",
         "Which constitutional directive principle requires the state to promote social justice by preventing concentration of wealth, ensuring equitable adjustment of rights, and eradicating social evils such as prostitution, gambling, and drug abuse?",
         "Article 37 of the Constitution of Pakistan. [Constitution Article 37]",
         ["Identifies Article 37 promoting social justice and eradication of social evils."]),

        # 301 — constitution-45: Presidential pardon
        (301, "constitution-45", "constitution",
         "Under the Constitution of Pakistan, which article empowers the President to grant pardon, reprieve, or commute the sentence of any person convicted of an offence against a federal law?",
         "Article 45 of the Constitution of Pakistan. [Constitution Article 45]",
         ["Identifies Article 45 giving the President power to grant pardon."]),

        # 302 — constitution-54: Summoning Parliament
        (302, "constitution-54", "constitution",
         "Which constitutional article governs the procedure for summoning and proroguing sessions of the federal legislature (Majlis-e-Shoora)?",
         "Article 54 of the Constitution of Pakistan. [Constitution Article 54]",
         ["Identifies Article 54 for summoning and prorogation of Parliament."]),

        # 303 — constitution-55: Voting and quorum
        (303, "constitution-55", "constitution",
         "Under the Pakistani Constitution, which article establishes the rules for voting procedures in the National Assembly and the minimum number of members required to constitute a quorum?",
         "Article 55 of the Constitution of Pakistan. [Constitution Article 55]",
         ["Identifies Article 55 for voting in Assembly and quorum."]),

        # 304 — constitution-62: Qualifications for Parliament
        (304, "constitution-62", "constitution",
         "Which constitutional article sets out the minimum age, citizenship, and other qualifications a person must possess to be eligible for election as a member of the federal Parliament?",
         "Article 62 of the Constitution of Pakistan. [Constitution Article 62]",
         ["Identifies Article 62 for qualifications for membership of Majlis-e-Shoora."]),

        # 305 — constitution-64: Vacation of seats
        (305, "constitution-64", "constitution",
         "Under the Pakistani Constitution, which article specifies the circumstances under which a member of Parliament shall vacate their seat, including dual citizenship or absences?",
         "Article 64 of the Constitution of Pakistan. [Constitution Article 64]",
         ["Identifies Article 64 for vacation of seats."]),

        # 306 — constitution-80: Annual Budget
        (306, "constitution-80", "constitution",
         "Which article of the Constitution of Pakistan requires the Federal Government to lay before the National Assembly an annual statement of estimated receipts and expenditures for each financial year?",
         "Article 80 of the Constitution of Pakistan. [Constitution Article 80]",
         ["Identifies Article 80 for the Annual Budget Statement."]),

        # 307 — constitution-90: Federal Government
        (307, "constitution-90", "constitution",
         "Which constitutional article establishes the composition of the Federal Government and the authority of the Prime Minister and Cabinet to exercise executive authority?",
         "Article 90 of the Constitution of Pakistan. [Constitution Article 90]",
         ["Identifies Article 90 for the Federal Government."]),

        # 308 — constitution-105: Governor's advice
        (308, "constitution-105", "constitution",
         "Under the Constitution of Pakistan, which article requires a Provincial Governor to act on and in accordance with the advice of the Provincial Cabinet or the Chief Minister?",
         "Article 105 of the Constitution of Pakistan. [Constitution Article 105]",
         ["Identifies Article 105 requiring the Governor to act on advice."]),

        # 309 — constitution-116: Governor's assent to Bills
        (309, "constitution-116", "constitution",
         "Which article of the Pakistani Constitution governs the procedure for the Governor to grant or withhold assent to a Bill passed by a Provincial Assembly?",
         "Article 116 of the Constitution of Pakistan. [Constitution Article 116]",
         ["Identifies Article 116 for Governor's assent to Bills."]),

        # 310 — constitution-141: Federal vs Provincial law
        (310, "constitution-141", "constitution",
         "Which constitutional article delineates the territorial extent and subject-matter scope of laws made by the federal and provincial legislatures?",
         "Article 141 of the Constitution of Pakistan. [Constitution Article 141]",
         ["Identifies Article 141 for the extent of Federal and Provincial laws."]),
    ]

    for q_num, cid, law, q_text, ans_text, reasoning_pts in const_ret_specs:
        chunk = cmap.get(cid, {})
        add_fn(
            q_id=f"final_ret_{q_num:03d}",
            category="retrieval",
            law=law,
            difficulty="medium",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": law,
                "provision_type": "Article",
                "number": chunk.get("number", ""),
                "title": chunk.get("heading", ""),
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/constitution.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none",
        )

    # =========================================================================
    # 3. PECA RETRIEVAL (10 items) — IDs 311–320
    # =========================================================================
    peca_ret_specs = [
        # 311 — peca-24A: Cyberbullying
        (311, "peca-24A", "peca",
         "Which section of the Prevention of Electronic Crimes Act, 2016 addresses the offence of using electronic communication to repeatedly harass, intimidate, or bully a person online?",
         "Section 24-A of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 24-A]",
         ["Identifies Section 24-A PECA for the offence of cyberbullying."]),

        # 312 — peca-26A: False and fake information
        (312, "peca-26A", "peca",
         "Under PECA 2016, which section penalizes a person who intentionally disseminates false or fabricated information through an electronic medium that is likely to cause fear, panic, or disorder?",
         "Section 26-A of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 26-A]",
         ["Identifies Section 26-A PECA for punishment for false and fake information."]),

        # 313 — peca-36: Seized data handling
        (313, "peca-36", "peca",
         "Which PECA section governs the official procedures and safeguards that law enforcement must follow when dealing with electronic data or information systems seized during a cybercrime investigation?",
         "Section 36 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 36]",
         ["Identifies Section 36 PECA for dealing with seized data or information systems."]),

        # 314 — peca-39: Real-time surveillance
        (314, "peca-39", "peca",
         "Under PECA 2016, which section authorizes the designated agency to conduct real-time collection and recording of traffic data or content data for the purpose of investigating a cybercrime?",
         "Section 39 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 39]",
         ["Identifies Section 39 PECA for real-time collection and recording of information."]),

        # 315 — peca-40: Forensic laboratory
        (315, "peca-40", "peca",
         "Which PECA provision mandates the establishment of a forensic laboratory for the analysis of electronic evidence collected during cybercrime investigations?",
         "Section 40 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 40]",
         ["Identifies Section 40 PECA for the forensic laboratory."]),

        # 316 — peca-42: International cooperation
        (316, "peca-42", "peca",
         "Under PECA 2016, which section enables Pakistan to request or extend mutual legal assistance and international cooperation with foreign states for the investigation and prosecution of cybercrimes?",
         "Section 42 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 42]",
         ["Identifies Section 42 PECA for international cooperation."]),

        # 317 — peca-45: Compensation order
        (317, "peca-45", "peca",
         "Which PECA section empowers a court to order the convicted offender to pay monetary compensation to the victim of a cybercrime?",
         "Section 45 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 45]",
         ["Identifies Section 45 PECA for order for payment of compensation."]),

        # 318 — peca-48: Prevention measures
        (318, "peca-48", "peca",
         "Under PECA 2016, which section addresses the government's obligation to take measures for the prevention of electronic crimes and to promote awareness and capacity building?",
         "Section 48 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 48]",
         ["Identifies Section 48 PECA for prevention of electronic crimes."]),

        # 319 — peca-49: CERT teams
        (319, "peca-49", "peca",
         "Which PECA section provides for the establishment and designation of computer emergency response teams to handle cybersecurity incidents and coordinate national response?",
         "Section 49 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 49]",
         ["Identifies Section 49 PECA for computer emergency response teams."]),

        # 320 — peca-50: Relation with other laws
        (320, "peca-50", "peca",
         "Under PECA 2016, which section establishes that the provisions of this Act shall have an overriding effect over any other law that may be inconsistent with it?",
         "Section 50 of the Prevention of Electronic Crimes Act, 2016 (PECA). [PECA Section 50]",
         ["Identifies Section 50 PECA for the relationship of the Act with other laws."]),
    ]

    for q_num, cid, law, q_text, ans_text, reasoning_pts in peca_ret_specs:
        chunk = cmap.get(cid, {})
        add_fn(
            q_id=f"final_ret_{q_num:03d}",
            category="retrieval",
            law=law,
            difficulty="medium",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": law,
                "provision_type": "Section",
                "number": chunk.get("number", ""),
                "title": chunk.get("heading", ""),
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/peca.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none",
        )
