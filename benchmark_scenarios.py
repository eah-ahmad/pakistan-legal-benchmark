# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
benchmark_scenarios.py

Contains definitions for:
- 40 Factual Legal Scenarios (MCQ) (20 PPC, 12 Constitution, 8 PECA)
  IDs: final_scen_mcq_ppc_121 to final_scen_mcq_ppc_140
       final_scen_mcq_const_141 to final_scen_mcq_const_152
       final_scen_mcq_peca_153 to final_scen_mcq_peca_160
- 20 Factual Legal Scenarios (Free-Text) (10 PPC, 6 Constitution, 4 PECA)
  IDs: final_scen_ft_ppc_161 to final_scen_ft_ppc_170
       final_scen_ft_const_171 to final_scen_ft_const_176
       final_scen_ft_peca_177 to final_scen_ft_peca_180
Total: exactly 60 scenario questions.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List


def add_all_scenarios(add_fn: Callable[..., None], cmap: Dict[str, Dict[str, Any]]) -> None:
    # =========================================================================
    # PART 1: 40 FACTUAL LEGAL SCENARIOS - MCQ (121 - 160)
    # =========================================================================

    # 1.A 20 PPC Scenario MCQs (121 - 140)
    ppc_scen_mcq_specs = [
        # 121. ppc-148
        (121, "ppc-148", "148", "Rioting, armed with deadly weapon",
         "A mob of six armed individuals carrying firearms and axes forcibly storms a commercial plaza to evict tenants, firing shots in the air and breaking display windows. Which specific provision of the Pakistan Penal Code directly penalizes their conduct?",
         {"A": "Section 148 PPC (Rioting, armed with deadly weapon)",
          "B": "Section 379 PPC (Simple theft)",
          "C": "Section 403 PPC (Dishonest misappropriation)",
          "D": "Section 489-F PPC (Dishonestly issuing a cheque)"},
         "A",
         "Under Section 148 PPC, members of an unlawful assembly of five or more persons who use force or violence while armed with deadly weapons are guilty of rioting armed with deadly weapon.",
         {"B": "Theft involves secretly moving movable property without consent, not violent armed mob rioting.",
          "C": "Misappropriation involves converting property innocently acquired into one's own use.",
          "D": "Section 489-F concerns bounced bank cheques."}),

        # 122. ppc-161
        (122, "ppc-161", "161", "Public servant taking gratification other than legal remuneration in respect of an official act",
         "A municipal building inspector demands and receives Rs. 150,000 cash from a shop owner under the table to approve an otherwise lawful commercial renovation permit. What offence has the inspector committed under the Pakistan Penal Code?",
         {"A": "Section 161 PPC (Public servant taking illegal gratification)",
          "B": "Section 302 PPC (Qatl-e-amd)",
          "C": "Section 365 PPC (Abduction for secret confinement)",
          "D": "Section 295 PPC (Defiling a place of worship)"},
         "A",
         "A public servant demanding or accepting remuneration other than legal salary for performing an official duty commits the offence of bribery under Section 161 PPC.",
         {"B": "Section 302 deals with intentional murder.",
          "C": "Section 365 deals with abduction and kidnapping.",
          "D": "Section 295 deals with defiling religious places of worship."}),

        # 123. ppc-193
        (123, "ppc-193", "193", "Punishment for false evidence",
         "During a murder trial before a Sessions Court, an eyewitness knowingly swears a false affidavit and testifies that he saw the accused in another province, knowing full well the accused was at the murder scene. Under which provision is he punishable?",
         {"A": "Section 193 PPC (Punishment for intentionally giving false evidence in a judicial proceeding)",
          "B": "Section 337A PPC (Shajjah hurt)",
          "C": "Section 415 PPC (Commercial cheating)",
          "D": "Section 378 PPC (Theft of movable goods)"},
         "A",
         "Intentionally giving false testimony on oath in a court proceeding constitutes perjury punishable with imprisonment up to seven years under Section 193 PPC.",
         {"B": "Shajjah hurt refers to bodily physical injuries on the head or face.",
          "C": "Cheating involves deceiving a person to induce property delivery.",
          "D": "Theft involves taking movable property out of possession."}),

        # 124. ppc-201
        (124, "ppc-201", "201", "Causing disappearance of evidence of offence, or giving false information to screen offender",
         "After an offender commits premeditated murder, his brother burns the blood-stained clothes, washes the crime scene floor, and throws the murder weapon into a river to protect the murderer from police detection. What offence has the brother committed?",
         {"A": "Section 201 PPC (Causing disappearance of evidence to screen offender)",
          "B": "Section 141 PPC (Unlawful assembly)",
          "C": "Section 383 PPC (Extortion)",
          "D": "Section 425 PPC (Mischief to personal goods)"},
         "A",
         "Destroying physical evidence or concealing weapons with the intention of screening an offender from legal punishment for a capital offence falls squarely under Section 201 PPC.",
         {"B": "The brother acted alone; an unlawful assembly requires at least five persons.",
          "C": "Extortion requires inducing delivery of property by putting someone in fear.",
          "D": "Mischief requires destruction of property with intent to cause wrongful loss to the owner."}),

        # 125. ppc-211
        (125, "ppc-211", "211", "False charge of offence made with intent to injure",
         "To take revenge over a personal civil boundary dispute, a man lodges a formal FIR falsely accusing his neighbor of committing gang robbery and treason, knowing there is no just or lawful ground for the charge. Under which section can he be prosecuted?",
         {"A": "Section 211 PPC (False charge of offence made with intent to injure)",
          "B": "Section 324 PPC (Attempted murder)",
          "C": "Section 351 PPC (Assault)",
          "D": "Section 441 PPC (Criminal trespass)"},
         "A",
         "Instituting criminal proceedings with intent to cause injury, knowing there is no just or lawful ground, is penalized under Section 211 PPC.",
         {"B": "Attempted murder requires an overt act towards causing death.",
          "C": "Assault involves a physical gesture causing apprehension of immediate force.",
          "D": "Criminal trespass involves unauthorized physical entry into property."}),

        # 126. ppc-228
        (126, "ppc-228", "228", "Intentional insult or interruption to public servant sitting in judicial proceeding",
         "A litigant stands up during the pronouncement of a civil judgment by a Senior Civil Judge, hurls abuses at the judge, and bangs on the courtroom podium, halting proceedings. What summary offence has he committed?",
         {"A": "Section 228 PPC (Intentional insult or interruption to public servant sitting in judicial proceeding)",
          "B": "Section 121 PPC (Waging war against Pakistan)",
          "C": "Section 395 PPC (Dacoity)",
          "D": "Section 306 PPC (Homicide not liable to qisas)"},
         "A",
         "Offering intentional insult or causing interruption to a judge presiding in judicial proceedings is punishable under Section 228 PPC.",
         {"B": "Waging war against the state involves armed insurrection.",
          "C": "Dacoity requires conjoint robbery by five or more persons.",
          "D": "Section 306 governs exceptions to qisas in murder."}),

        # 127. ppc-295A
        (127, "ppc-295A", "295A", "Deliberate and malicious acts intended to outrage religious feelings of any class by insulting its religion or religious beliefs",
         "A speaker publishes and distributes inflammatory booklets deliberately insulting religious beliefs to incite sectarian clashes between different religious communities in a city. What section applies?",
         {"A": "Section 295A PPC (Deliberate and malicious acts intended to outrage religious feelings)",
          "B": "Section 378 PPC (Theft)",
          "C": "Section 447 PPC (Criminal trespass)",
          "D": "Section 405 PPC (Criminal breach of trust)"},
         "A",
         "Deliberately outraging the religious feelings of any class of citizens by words or writings is penalized with up to ten years imprisonment under Section 295A PPC.",
         {"B": "Theft deals with unauthorized taking of movable property.",
          "C": "Criminal trespass deals with entering into another's property.",
          "D": "Breach of trust deals with misappropriation of entrusted property."}),

        # 128. ppc-308
        (128, "ppc-308", "308", "Punishment in qatl-i-amd not liable to qisas, etc",
         "A father in a fit of rage intentionally shoots and kills his own adult son. Because Section 306(b) exempts an ascendant from qisas for killing his child, what punishment does the court award under Section 308 PPC?",
         {"A": "Liability to diyat, and the court may also award imprisonment up to twenty-five years as ta'zir",
          "B": "Mandatory death penalty by hanging",
          "C": "Complete unconditional acquittal without any financial compensation",
          "D": "Simple imprisonment for six months only"},
         "A",
         "Under Section 308 PPC, when qatl-e-amd is not liable to qisas due to Section 306, the offender is liable to diyat and may be sentenced to up to 25 years imprisonment as ta'zir.",
         {"B": "Capital qisas is barred by operation of Section 306(b).",
          "C": "Homicide is not exempt from criminal sanction; diyat and ta'zir apply.",
          "D": "Six months is trivial for murder."}),

        # 129. ppc-316
        (129, "ppc-316", "316", "Punishment for qatl shibh-i-amd",
         "During a heated neighborhood argument, a man intentionally strikes another on the shoulder with a light wooden ruler (an act not ordinarily likely to cause death). Unbeknownst to him, the victim suffers from an internal arterial aneurism which bursts, resulting in death. What is his liability under Section 316 PPC?",
         {"A": "Liable to diyat and imprisonment up to twenty-five years as ta'zir for qatl shibh-i-amd",
          "B": "Mandatory execution under qisas",
          "C": "Exemption from all civil and criminal liability",
          "D": "Fine of five hundred rupees only"},
         "A",
         "Inflicting harm with a weapon or act not ordinarily likely to cause death which results in death constitutes qatl shibh-i-amd under Section 315, punishable under Section 316 PPC with diyat and up to 25 years ta'zir.",
         {"B": "Qisas applies exclusively to qatl-e-amd.",
          "C": "Culpable homicide carries liability to diyat.",
          "D": "Diyat is a substantial statutory compensation, not a 500-rupee fine."}),

        # 130. ppc-319
        (130, "ppc-319", "319", "Punishment for qatl-i-khata",
         "A hunter shooting at what he genuinely mistakes for a wild boar in dense bushes accidentally shoots and kills an unseen villager collecting firewood. What is the hunter's liability under Section 319 PPC?",
         {"A": "Liable to pay diyat to the legal heirs of the deceased for qatl-i-khata",
          "B": "Punished with death as qisas under Section 302(a)",
          "C": "Rigorous imprisonment for life without compensation",
          "D": "Subject to trial before a military court-martial"},
         "A",
         "Causing death without intention to cause death or harm by mistake of fact constitutes qatl-i-khata under Section 318, punishable under Section 319 PPC with payment of diyat.",
         {"B": "Qisas requires intentional murder (qatl-e-amd), which is absent in mistake of fact.",
          "C": "Life imprisonment is not the baseline penalty for hunting accidents without gross recklessness.",
          "D": "Civilians hunting are tried by regular criminal courts, not military courts."}),

        # 131. ppc-324
        (131, "ppc-324", "324", "Attempt to commit qatl-i-amd",
         "An accused ambushes his rival, aims a loaded rifle directly at his heart, and pulls the trigger. The bullet hits the victim in the arm, causing a severe bleeding wound, but the victim survives after emergency surgery. Under what section is the shooter charged?",
         {"A": "Section 324 PPC (Attempt to commit qatl-e-amd) along with punishment for hurt caused",
          "B": "Section 379 PPC (Theft)",
          "C": "Section 406 PPC (Criminal breach of trust)",
          "D": "Section 171E PPC (Bribery at election)"},
         "A",
         "Doing an act with such intention and knowledge that if death had occurred it would be qatl-e-amd constitutes attempted murder under Section 324 PPC, carrying imprisonment up to ten years plus hurt punishment.",
         {"B": "Theft deals with taking personal property.",
          "C": "Breach of trust deals with fiduciary property conversion.",
          "D": "Section 171E deals with electoral bribery."}),

        # 132. ppc-337A
        (132, "ppc-337A", "337A", "Punishment of shajjah",
         "During a fight, an assailant strikes a victim's forehead with an iron rod, cutting through the flesh and exposing the frontal bone, but without fracturing or displacing the skull bone. Under Section 337A(ii) PPC, what hurt has he caused?",
         {"A": "Shajjah-i-mudihah (exposure of bone without fracture), liable to arsh of 5% of diyat and imprisonment up to five years",
          "B": "Shajjah-i-khafifah with no visible bone exposure",
          "C": "Jaifah (penetrating wound into the body cavity)",
          "D": "Itlaf-i-udw (complete amputation of a limb)"},
         "A",
         "Exposing bone of the head or face without fracture constitutes shajjah-i-mudihah under Section 337(3)(ii), penalized under Section 337A(ii) PPC with 5% arsh and up to five years ta'zir.",
         {"B": "Khafifah does not expose the bone.",
          "C": "Jaifah applies to wounds penetrating the body cavity (trunk/chest/abdomen), not the skull.",
          "D": "Itlaf-i-udw is amputation of an entire organ or limb."}),

        # 133. ppc-337F
        (133, "ppc-337F", "337F", "Punishment of ghayr-jaifah",
         "An attacker strikes a victim on the thigh with a knife, creating a laceration where the skin is ruptured and active bleeding occurs, but without exposing bone or piercing the abdominal cavity. What hurt is this under Section 337F(i) PPC?",
         {"A": "Damiyah (ghayr-jaifah where skin is ruptured with bleeding), liable to daman and imprisonment up to one year",
          "B": "Qatl-e-amd capital liability",
          "C": "Shajjah-i-hashimah (fracture of skull bone)",
          "D": "Itlaf-i-salahiyyat-i-udw (permanent disability of hearing)"},
         "A",
         "A non-head, non-cavity wound where skin is ruptured and blood flows is damiyah under Section 337E(a), punishable under Section 337F(i) PPC with daman and up to one year ta'zir.",
         {"B": "The victim did not die; homicide provisions are inapplicable.",
          "C": "Shajjah applies exclusively to head and face injuries.",
          "D": "The injury is a thigh laceration, not loss of hearing."}),

        # 134. ppc-354
        (134, "ppc-354", "354", "Assault or criminal force to woman with intent to outrage her modesty",
         "A man grabs a female colleague by her wrist in an office corridor, pulls her toward him against her will, and uses physical force while making vulgar comments, intending to outrage her modesty. Under which provision is he liable?",
         {"A": "Section 354 PPC (Assault or criminal force to woman with intent to outrage her modesty)",
          "B": "Section 378 PPC (Theft of movable property)",
          "C": "Section 420 PPC (Cheating and inducing property delivery)",
          "D": "Section 489-F PPC (Dishonestly issuing a cheque)"},
         "A",
         "Assaulting or using criminal force upon a woman with intent to outrage her modesty is punishable under Section 354 PPC with imprisonment up to two years or fine.",
         {"B": "Theft deals with taking personal property.",
          "C": "Cheating deals with fraudulent property delivery.",
          "D": "Section 489-F deals with bounced bank cheques."}),

        # 135. ppc-364
        (135, "ppc-364", "364", "Kidnapping or abducting in order to murder",
         "An accused forcibly bundles an eyewitness into a van at gunpoint, drives him to an abandoned brick kiln, and tells his accomplices that they must eliminate the witness before the trial tomorrow. Under which section is the kidnapping punishable?",
         {"A": "Section 364 PPC (Kidnapping or abducting in order to murder)",
          "B": "Section 447 PPC (Criminal trespass)",
          "C": "Section 268 PPC (Public nuisance)",
          "D": "Section 403 PPC (Dishonest misappropriation)"},
         "A",
         "Abducting a person with the intention that such person may be murdered is punishable with imprisonment for life or rigorous imprisonment up to ten years under Section 364 PPC.",
         {"B": "Criminal trespass involves entering property without permission.",
          "C": "Public nuisance deals with causing annoyance to the general public.",
          "D": "Misappropriation deals with property, not abduction."}),

        # 136. ppc-365
        (136, "ppc-365", "365", "Kidnapping or abducting with intent secretly and wrongfully to confine person",
         "A landlord abducts a tenant who refused to vacate farm land, locks him in a windowless basement in a distant village, and posts armed guards so nobody can locate him. Under which section is the landlord prosecuted?",
         {"A": "Section 365 PPC (Kidnapping or abducting with intent secretly and wrongfully to confine)",
          "B": "Section 302 PPC (Qatl-e-amd)",
          "C": "Section 121 PPC (Waging war against Pakistan)",
          "D": "Section 228 PPC (Contempt of judicial officer)"},
         "A",
         "Abducting any person with intent secretly and wrongfully to confine that person is punishable with imprisonment up to seven years and fine under Section 365 PPC.",
         {"B": "The victim is alive; homicide charges do not apply.",
          "C": "Waging war against Pakistan requires insurrection against state authority.",
          "D": "Section 228 applies to interrupting judicial proceedings in court."}),

        # 137. ppc-392
        (137, "ppc-392", "392", "Punishment for robbery",
         "At night, two armed assailants intercept a motorcyclist on a dark rural highway, hold a pistol to his head, and forcibly take his motorcycle and cash under threat of instant death. What specific offence have they committed?",
         {"A": "Section 392 PPC (Punishment for robbery committed on the highway between sunset and sunrise)",
          "B": "Section 395 PPC (Dacoity)",
          "C": "Section 379 PPC (Simple daytime theft)",
          "D": "Section 405 PPC (Criminal breach of trust)"},
         "A",
         "Forcibly taking property by putting a person in fear of instant death is robbery (Section 390), punishable under Section 392 PPC (with up to 14 years imprisonment if committed on the highway between sunset and sunrise).",
         {"B": "Dacoity requires at least five persons; here only two perpetrators were involved.",
          "C": "Armed holdup with threat of instant death is robbery, not simple theft.",
          "D": "No fiduciary relationship existed between highway robbers and the victim."}),

        # 138. ppc-395
        (138, "ppc-395", "395", "Punishment for dacoity",
         "A gang of six masked men armed with automatic rifles enters a jewelry store, holds customers at gunpoint, fires warning shots, and loots gold ornaments worth fifty million rupees. What offence is committed under the Pakistan Penal Code?",
         {"A": "Section 395 PPC (Punishment for dacoity)",
          "B": "Section 403 PPC (Dishonest misappropriation)",
          "C": "Section 415 PPC (Cheating)",
          "D": "Section 341 PPC (Simple wrongful restraint)"},
         "A",
         "When robbery is committed conjointly by five or more persons, every participant commits dacoity under Section 391, punishable under Section 395 PPC with imprisonment for life or rigorous imprisonment of 4 to 10 years.",
         {"B": "Misappropriation lacks the element of armed robbery by five or more persons.",
          "C": "Cheating involves deception, not violent armed looting.",
          "D": "Wrongful restraint is subsumed under armed gang dacoity."}),

        # 139. ppc-447
        (139, "ppc-447", "447", "Punishment for criminal trespass",
         "Despite repeated written warnings, an individual intentionally climbs the boundary wall of a private residential farmhouse with the intention of intimidating the lawful owner and disrupting his family gathering. What offence is committed?",
         {"A": "Section 447 PPC (Punishment for criminal trespass)",
          "B": "Section 302 PPC (Qatl-e-amd)",
          "C": "Section 124A PPC (Sedition)",
          "D": "Section 171E PPC (Bribery at election)"},
         "A",
         "Entering upon property in the possession of another with intent to intimidate, insult, or annoy is criminal trespass under Section 441, punishable under Section 447 PPC with imprisonment up to three months or fine.",
         {"B": "No killing occurred; Section 302 is completely irrelevant.",
          "C": "Sedition deals with exciting hatred against the Government established by law.",
          "D": "Section 171E deals with electoral bribery."}),

        # 140. ppc-471
        (140, "ppc-471", "471", "Using as genuine a forged document",
         "An applicant submits a fabricated university degree with forged signatures and university seals to a provincial public service commission to secure appointment as an Assistant Commissioner, knowing the document is fake. Under which section is he prosecuted?",
         {"A": "Section 471 PPC (Using as genuine a forged document)",
          "B": "Section 148 PPC (Rioting with deadly weapons)",
          "C": "Section 392 PPC (Robbery)",
          "D": "Section 295 PPC (Injuring a place of worship)"},
         "A",
         "Fraudulently using as genuine any document known to be forged is penalized under Section 471 PPC in the same manner as if the person had forged the document.",
         {"B": "Rioting involves violent mobs using force.",
          "C": "Robbery involves taking property by violent threats.",
          "D": "Section 295 deals with places of religious worship."}),
    ]

    for q_num, cid, sec_num, heading, q_text, opts, ans_key, reasoning, dist_exp in ppc_scen_mcq_specs:
        add_fn(
            q_id=f"final_scen_mcq_ppc_{q_num:03d}",
            category="factual_scenario",
            law="ppc",
            difficulty="hard",
            question=q_text,
            options=opts,
            answer=ans_key,
            citations=[{
                "chunk_id": cid,
                "law": "ppc",
                "provision_type": "Section",
                "number": sec_num,
                "title": heading
            }],
            reasoning_points=[reasoning],
            source_refs=[{"file": "raw/ppc.txt", "chunk_id": cid}],
            distractor_exp=dist_exp,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # 1.B 12 Constitution Scenario MCQs (141 - 152)
    const_scen_mcq_specs = [
        # 141. constitution-4
        (141, "constitution-4", "4", "Right of individuals to be dealt with in accordance with law, etc",
         "A municipal deputy commissioner seals a private warehouse and freezes the owner's bank accounts by verbal executive order, without issuing a show-cause notice or citing any enabling statutory authority. Which fundamental constitutional provision does this administrative action directly violate?",
         {"A": "Article 4 of the Constitution (Right of individuals to be dealt with in accordance with law)",
          "B": "Article 50 of the Constitution (Composition of Parliament)",
          "C": "Article 89 of the Constitution (Promulgation of Ordinances)",
          "D": "Article 239 of the Constitution (Constitutional amendment bills)"},
         "A",
         "Article 4 guarantees that no action detrimental to life, liberty, body, reputation, or property shall be taken except in accordance with law; arbitrary verbal executive actions violate Article 4.",
         {"B": "Article 50 defines Parliament's composition, not individual rights against executive overreach.",
          "C": "Article 89 governs presidential legislative ordinances.",
          "D": "Article 239 governs constitutional amendment bills."}),

        # 142. constitution-10
        (142, "constitution-10", "10", "Safeguards as to arrest and detention",
         "Police officers arrest a political activist at his home and detain him in a police lockup for 72 consecutive hours without producing him before a judicial magistrate or disclosing the grounds of his arrest. Which constitutional right is infringed?",
         {"A": "Article 10 of the Constitution (Safeguards as to arrest and detention, including 24-hour magistrate production)",
          "B": "Article 73 of the Constitution (Money Bill procedure)",
          "C": "Article 153 of the Constitution (Council of Common Interests)",
          "D": "Article 209 of the Constitution (Supreme Judicial Council)"},
         "A",
         "Article 10(2) mandates that every person arrested must be produced before a magistrate within 24 hours of arrest, and informed of the grounds of arrest under 10(1).",
         {"B": "Article 73 governs legislative budgetary procedures in the National Assembly.",
          "C": "Article 153 governs inter-provincial dispute coordination.",
          "D": "Article 209 governs judicial misconduct inquiries."}),

        # 143. constitution-12
        (143, "constitution-12", "12", "Protection against retrospective punishment",
         "In 2026, the legislature passes a penal amendment criminalizing certain digital trading activities and explicitly mandates that all individuals who traded between 2021 and 2024 shall be sentenced to five years rigorous imprisonment. What constitutional barrier invalidates this law?",
         {"A": "Article 12 of the Constitution (Protection against retrospective punishment)",
          "B": "Article 6 of the Constitution (High treason)",
          "C": "Article 101 of the Constitution (Appointment of Governors)",
          "D": "Article 160 of the Constitution (National Finance Commission)"},
         "A",
         "Article 12(1)(a) prohibits ex post facto criminal laws, establishing that no law shall authorize punishment for an act or omission that was not punishable when committed.",
         {"B": "High treason under Article 6 concerns subversion of the Constitution.",
          "C": "Article 101 governs gubernatorial qualifications.",
          "D": "Article 160 governs fiscal resource distribution."}),

        # 144. constitution-13
        (144, "constitution-13", "13", "Protection against double punishment and self-incrimination",
         "An accused is formally tried for embezzlement by a Special Judge (Anti-Corruption), convicted, and serves a two-year sentence. Upon release, the department files a second criminal complaint on the exact same facts and charges. What constitutional right protects him?",
         {"A": "Article 13(a) of the Constitution (Protection against double jeopardy)",
          "B": "Article 58 of the Constitution (Dissolution of National Assembly)",
          "C": "Article 142 of the Constitution (Legislative lists division)",
          "D": "Article 175 of the Constitution (Establishment of courts)"},
         "A",
         "Article 13(a) codifies the fundamental protection against double jeopardy: 'No person shall be prosecuted or punished for the same offence more than once.'",
         {"B": "Article 58 deals with parliamentary dissolutions.",
          "C": "Article 142 deals with legislative competence.",
          "D": "Article 175 deals with the establishment of superior courts."}),

        # 145. constitution-14
        (145, "constitution-14", "14", "Inviolability of dignity of man, etc",
         "During a criminal interrogation, police investigators subject an accused suspect to physical beatings and electric shocks in order to extract a confession and recover stolen goods. What constitutional guarantee is violated?",
         {"A": "Article 14(2) of the Constitution (No person shall be subjected to torture for the purpose of extracting evidence)",
          "B": "Article 2A of the Constitution (Objectives Resolution)",
          "C": "Article 64 of the Constitution (Vacation of parliamentary seats)",
          "D": "Article 91 of the Constitution (The Federal Cabinet)"},
         "A",
         "Article 14(2) contains an absolute constitutional prohibition: 'No person shall be subjected to torture for the purpose of extracting evidence.'",
         {"B": "Article 2A incorporates the Objectives Resolution into substantive provisions.",
          "C": "Article 64 deals with legislative absence for forty days.",
          "D": "Article 91 deals with the executive Cabinet."}),

        # 146. constitution-15
        (146, "constitution-15", "15", "Freedom of movement, etc",
         "A provincial home department issues an executive ban preventing all residents of an adjacent province from entering its territory for lawful employment, without demonstrating any public order or security threat. Which fundamental right does this ban violate?",
         {"A": "Article 15 of the Constitution (Freedom of movement, right to enter and move freely throughout Pakistan)",
          "B": "Article 204 of the Constitution (Contempt of Court)",
          "C": "Article 89 of the Constitution (Ordinance promulgation)",
          "D": "Article 232 of the Constitution (Emergency proclamation)"},
         "A",
         "Article 15 guarantees every citizen the right to enter, move freely throughout, and reside in any part of Pakistan, subject only to reasonable restrictions in the public interest.",
         {"B": "Article 204 deals with court contempt.",
          "C": "Article 89 deals with legislative presidential ordinances.",
          "D": "Article 232 deals with emergency proclamations on war or internal disturbance."}),

        # 147. constitution-16
        (147, "constitution-16", "16", "Freedom of assembly",
         "A group of citizens organizes an unarmed, peaceful sit-in outside a press club to protest local water shortages. The district administration arrests the organizers solely on the ground that all public gatherings are forbidden by unwritten policy. Which fundamental right is breached?",
         {"A": "Article 16 of the Constitution (Freedom of assembly peacefully and without arms)",
          "B": "Article 45 of the Constitution (President's power to grant pardon)",
          "C": "Article 62 of the Constitution (Parliamentary qualifications)",
          "D": "Article 106 of the Constitution (Provincial Assemblies composition)"},
         "A",
         "Article 16 guarantees the right to assemble peacefully and without arms; arbitrary bans on peaceful unarmed gatherings violate this fundamental right.",
         {"B": "Article 45 governs executive clemency.",
          "C": "Article 62 governs election criteria for members of Parliament.",
          "D": "Article 106 defines seats in Provincial Assemblies."}),

        # 148. constitution-17
        (148, "constitution-17", "17", "Freedom of association",
         "Factory workers form a trade union to negotiate fair wages. The factory management persuades local police to arrest the union leaders, claiming that forming any labor union is illegal. Which constitutional right protects the workers' right to organize?",
         {"A": "Article 17(1) of the Constitution (Freedom of association and right to form unions)",
          "B": "Article 50 of the Constitution (Majlis-e-Shoora)",
          "C": "Article 75 of the Constitution (President's assent to Bills)",
          "D": "Article 209 of the Constitution (Supreme Judicial Council)"},
         "A",
         "Article 17(1) provides: 'Every citizen shall have the right to form associations or unions, subject to any reasonable restrictions imposed by law...'",
         {"B": "Article 50 defines the structure of Parliament.",
          "C": "Article 75 governs presidential legislative assent within 10 days.",
          "D": "Article 209 governs judicial misconduct inquiries."}),

        # 149. constitution-18
        (149, "constitution-18", "18", "Freedom of trade, business or profession",
         "A qualified pharmacist with a valid regulatory license applies to open a pharmacy in a town. The district officer denies the license solely to protect his cousin's pharmacy across the street from commercial competition. What constitutional right is violated?",
         {"A": "Article 18 of the Constitution (Freedom of trade, business or profession, and free competition)",
          "B": "Article 6 of the Constitution (High treason)",
          "C": "Article 112 of the Constitution (Dissolution of Provincial Assembly)",
          "D": "Article 160 of the Constitution (National Finance Commission)"},
         "A",
         "Article 18 guarantees citizens the right to enter upon any lawful profession or trade; administrative monopolies designed to stifle competition violate Article 18.",
         {"B": "High treason deals with constitutional overthrow.",
          "C": "Article 112 governs provincial assembly dissolution.",
          "D": "Article 160 deals with federal-provincial tax allocation."}),

        # 150. constitution-19
        (150, "constitution-19", "19", "Freedom of speech, etc",
         "A newspaper publishes a factual, documented investigative article revealing administrative corruption in municipal procurement contracts. The district magistrate cancels the newspaper's publishing declaration without citing any statutory ground. Which constitutional right is breached?",
         {"A": "Article 19 of the Constitution (Freedom of speech and expression, and freedom of the press)",
          "B": "Article 48 of the Constitution (President acting on Prime Minister's advice)",
          "C": "Article 54 of the Constitution (Summoning of Parliament)",
          "D": "Article 238 of the Constitution (Amendment of Constitution)"},
         "A",
         "Article 19 explicitly guarantees freedom of speech and expression, and freedom of the press; shutting down critical press reports without statutory grounds violates Article 19.",
         {"B": "Article 48 deals with federal executive advice.",
          "C": "Article 54 deals with parliamentary sessions.",
          "D": "Article 238 deals with amending constitutional text."}),

        # 151. constitution-20
        (151, "constitution-20", "20", "Freedom to profess religion and to manage religious institutions",
         "A minority religious community purchases private land and applies to construct a place of worship. The local administration rejects the plan solely because the community's religion is not the majority faith in the district. What constitutional right is infringed?",
         {"A": "Article 20 of the Constitution (Freedom to profess religion and manage religious institutions)",
          "B": "Article 70 of the Constitution (Introduction of Bills in Parliament)",
          "C": "Article 105 of the Constitution (Governor to act on advice)",
          "D": "Article 175E of the Constitution (Original jurisdiction of Federal Constitutional Court)"},
         "A",
         "Article 20 guarantees that every religious denomination has the right to establish, maintain, and manage its religious institutions, subject to law, public order, and morality.",
         {"B": "Article 70 governs parliamentary bill introductions.",
          "C": "Article 105 governs gubernatorial actions on Chief Minister's advice.",
          "D": "Article 175E governs inter-governmental disputes between Federation and Provinces."}),

        # 152. constitution-25
        (152, "constitution-25", "25", "Equality of citizens",
         "A provincial education department issues a recruitment policy for civil service lecturers that automatically awards a 20% bonus mark to male candidates while denying it to equally qualified female applicants. Which constitutional provision is violated?",
         {"A": "Article 25 of the Constitution (Equality of citizens and non-discrimination on the basis of sex)",
          "B": "Article 80 of the Constitution (Annual Budget Statement)",
          "C": "Article 143 of the Constitution (Repugnancy between federal and provincial law)",
          "D": "Article 248 of the Constitution (Protection to President and Ministers)"},
         "A",
         "Article 25(1) guarantees equality before law, and Article 25(2) mandates: 'There shall be no discrimination on the basis of sex.'",
         {"B": "Article 80 governs annual budget estimates.",
          "C": "Article 143 governs legislative repugnancy between federal and provincial Acts.",
          "D": "Article 248 governs official immunity for constitutional heads."}),
    ]

    for q_num, cid, art_num, heading, q_text, opts, ans_key, reasoning, dist_exp in const_scen_mcq_specs:
        add_fn(
            q_id=f"final_scen_mcq_const_{q_num:03d}",
            category="factual_scenario",
            law="constitution",
            difficulty="hard",
            question=q_text,
            options=opts,
            answer=ans_key,
            citations=[{
                "chunk_id": cid,
                "law": "constitution",
                "provision_type": "Article",
                "number": art_num,
                "title": heading
            }],
            reasoning_points=[reasoning],
            source_refs=[{"file": "raw/constitution.txt", "chunk_id": cid}],
            distractor_exp=dist_exp,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # 1.C 8 PECA Scenario MCQs (153 - 160)
    peca_scen_mcq_specs = [
        # 153. peca-21
        (153, "peca-21", "21", "Offences against modesty of a natural person and minor",
         "An offender superimposes the facial photograph of an adult woman over an explicit adult video and uploads it to public social media groups to blackmail her for money. What offence has he committed under PECA 2016?",
         {"A": "Section 21 of PECA 2016 (Offences against modesty of a natural person)",
          "B": "Section 379 PPC (Theft of motor vehicles)",
          "C": "Section 141 PPC (Unlawful assembly)",
          "D": "Section 295 PPC (Injuring a place of worship)"},
         "A",
         "Superimposing a natural person's photograph over sexually explicit media to harm reputation or blackmail constitutes an offence against modesty under Section 21(1) PECA 2016.",
         {"B": "Theft deals with taking physical movable property.",
          "C": "Unlawful assembly requires five persons acting with a shared illegal object.",
          "D": "Section 295 deals with defiling religious places of worship."}),

        # 154. peca-22
        (154, "peca-22", "22", "Child pornography",
         "An individual creates, distributes, and trades digital video files through cloud storage services depicting minors engaged in sexually explicit conduct. Under which severe provision of PECA 2016 is he prosecuted?",
         {"A": "Section 22 of PECA 2016 (Child pornography)",
          "B": "Section 403 PPC (Dishonest misappropriation)",
          "C": "Section 420 PPC (Cheating and inducing property delivery)",
          "D": "Section 489-F PPC (Dishonestly issuing a cheque)"},
         "A",
         "Section 22 PECA 2016 penalizes producing, distributing, or transmitting material depicting minors engaged in sexually explicit conduct with severe imprisonment.",
         {"B": "Misappropriation deals with converting personal property.",
          "C": "Cheating deals with fraudulent property delivery.",
          "D": "Section 489-F deals with bounced bank cheques."}),

        # 155. peca-24
        (155, "peca-24", "24", "Cyber stalking",
         "An individual creates dozens of fake email and social media profiles to send hundreds of threatening, monitoring messages to an ex-colleague daily despite her explicit demands to stop, creating serious alarm and distress. What offence is committed under PECA?",
         {"A": "Section 24 of PECA 2016 (Cyber stalking)",
          "B": "Section 324 PPC (Attempt to commit murder)",
          "C": "Section 148 PPC (Rioting with deadly weapons)",
          "D": "Section 171E PPC (Bribery at election)"},
         "A",
         "Repeatedly contacting a person to foster interaction despite clear indication of disinterest, or monitoring communications causing distress, constitutes cyber stalking under Section 24 PECA 2016.",
         {"B": "Attempted murder requires an overt lethal act towards causing death.",
          "C": "Rioting requires mob violence by an unlawful assembly.",
          "D": "Section 171E deals with electoral bribery."}),

        # 156. peca-25
        (156, "peca-25", "25", "Spamming",
         "A marketing company transmits millions of unsolicited, fraudulent bulk messages containing deceitful lottery prize links to mobile subscribers without their consent or an unsubscribe mechanism. Under which PECA provision is the company liable?",
         {"A": "Section 25 of PECA 2016 (Spamming)",
          "B": "Section 302 PPC (Qatl-e-amd)",
          "C": "Section 121 PPC (Waging war against Pakistan)",
          "D": "Section 395 PPC (Dacoity)"},
         "A",
         "Transmitting unsolicited, fraudulent, or illegal information in bulk without permission or an unsubscribe option constitutes spamming under Section 25 PECA 2016.",
         {"B": "Homicide provisions are completely inapplicable.",
          "C": "Waging war against the state involves armed insurrection.",
          "D": "Dacoity involves violent gang armed robbery."}),

        # 157. peca-26
        (157, "peca-26", "26", "Spoofing",
         "A cyber criminal sets up a counterfeit bank login portal resembling an authentic commercial bank's website to deceive customers into entering their account credentials. What offence is committed under PECA 2016?",
         {"A": "Section 26 of PECA 2016 (Spoofing)",
          "B": "Section 141 PPC (Unlawful assembly)",
          "C": "Section 365 PPC (Abduction for secret confinement)",
          "D": "Section 228 PPC (Contempt of court officer)"},
         "A",
         "Establishing a website with a counterfeit source intended to be believed as an authentic source constitutes spoofing under Section 26 PECA 2016, punishable with up to three years imprisonment.",
         {"B": "Unlawful assembly requires five persons acting with violent common object.",
          "C": "Abduction deals with physical kidnapping.",
          "D": "Contempt deals with judicial courtroom interruptions."}),

        # 158. peca-31
        (158, "peca-31", "31", "Expedited preservation and acquisition of data",
         "During a financial fraud inquiry, an authorized cybercrime officer discovers that server logs stored with an internet service provider are scheduled for automated deletion in 48 hours. What legal power under Section 31 PECA 2016 can the officer invoke?",
         {"A": "Issue a written notice requiring the service provider to preserve the integrity of the data for a period not exceeding ninety days",
          "B": "Direct the immediate permanent confiscation of the provider's physical real estate",
          "C": "Sentence the network administrator to five years imprisonment without trial",
          "D": "Block all nationwide internet traffic across Pakistan indefinitely"},
         "A",
         "Section 31(1) PECA authorizes an officer to require by written notice that specified data be preserved for a period not exceeding ninety days where there is risk of modification or loss.",
         {"B": "Confiscation of real estate without trial violates constitutional property rights.",
          "C": "Investigating officers have no judicial sentencing powers.",
          "D": "Nationwide internet blackouts exceed Section 31 data preservation powers."}),

        # 159. peca-32
        (159, "peca-32", "32", "Retention of traffic data",
         "A telecom licensee refuses to retain customer traffic data, asserting that retaining logs for more than thirty days is a burden. What is the statutory minimum period for which a service provider must retain traffic data under Section 32 of PECA 2016?",
         {"A": "A minimum period of one year (or such period as notified by the Authority)",
          "B": "A maximum period of twenty-four hours only",
          "C": "Thirty days",
          "D": "Ten years in all cases"},
         "A",
         "Section 32(1) PECA explicitly mandates that a service provider shall retain its specified traffic data for a minimum period of one year, or such period as notified by the Authority.",
         {"B": "Twenty-four hours is contrary to Section 32.",
          "C": "Thirty days violates the statutory one-year minimum.",
          "D": "Ten years exceeds the statutory requirement."}),

        # 160. peca-33
        (160, "peca-33", "33", "Warrant for search or seizure",
         "An investigating officer needs to enter a suspect's commercial IT facility to seize physical hard drives and server racks containing evidence of digital embezzlement. From which authority must the officer obtain a warrant under Section 33 of PECA 2016?",
         {"A": "From the competent Court upon an application demonstrating reasonable grounds",
          "B": "From the local municipal union council chairman",
          "C": "From a private commercial arbitration tribunal",
          "D": "From the suspect's internet service provider"},
         "A",
         "Section 33(1) PECA requires an application by an authorized officer demonstrating to the satisfaction of the Court that reasonable grounds exist, whereupon the Court may issue a search and seizure warrant.",
         {"B": "Union councils have no judicial warrant jurisdiction under PECA.",
          "C": "Private arbitrations lack criminal warrant powers.",
          "D": "Service providers cannot issue judicial search warrants upon themselves."}),
    ]

    for q_num, cid, sec_num, heading, q_text, opts, ans_key, reasoning, dist_exp in peca_scen_mcq_specs:
        add_fn(
            q_id=f"final_scen_mcq_peca_{q_num:03d}",
            category="factual_scenario",
            law="peca",
            difficulty="hard",
            question=q_text,
            options=opts,
            answer=ans_key,
            citations=[{
                "chunk_id": cid,
                "law": "peca",
                "provision_type": "Section",
                "number": sec_num,
                "title": heading
            }],
            reasoning_points=[reasoning],
            source_refs=[{"file": "raw/peca.txt", "chunk_id": cid}],
            distractor_exp=dist_exp,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # =========================================================================
    # PART 2: 20 FACTUAL LEGAL SCENARIOS - FREE-TEXT (161 - 180)
    # =========================================================================

    # 2.A 10 PPC Scenario Free-Text (161 - 170)
    ppc_scen_ft_specs = [
        # 161. ppc-100
        (161, "ppc-100", "100", "When the right of private defence of the body extends to causing death",
         "A woman walking home at night is ambushed by an armed assailant who corners her in a dark alley, brandishes a knife, tears her clothing, and attempts to rape her. Finding an iron pipe on the ground, she strikes the assailant on the head, causing his immediate death. Analyze her criminal liability under the Pakistan Penal Code.",
         "The woman is completely exonerated from criminal liability under Section 96 and Section 100 of the Pakistan Penal Code. Section 100 explicitly provides that the right of private defence of the body extends to voluntarily causing death if the assault is committed with the intention of committing rape or of gratifying unnatural lust, or causes reasonable apprehension of death or grievous hurt. Since she acted in necessary defence against an attempted rape and grievous bodily harm, her act was fully justified in law. [PPC Section 100, PPC Section 96]",
         ["Identifies that Section 100 PPC extends private defence of the body to causing death in assaults with intent to commit rape.",
          "Concludes that the woman incurred zero criminal liability under Section 96 PPC."]),

        # 162. ppc-103
        (162, "ppc-103", "103", "When the right of private defence of property extends to causing death",
         "In the middle of the night, a homeowner awakens to find two armed burglars breaking through his residential bedroom window with crowbars and firearms. Believing his family is in mortal danger, the homeowner fires a licensed shotgun, killing one burglar. Evaluate whether the right of private defence of property shields the homeowner under Section 103 PPC.",
         "The homeowner is shielded from criminal liability under Section 103 of the Pakistan Penal Code. Section 103 explicitly enacts that the right of private defence of property extends to voluntarily causing death in cases of house-breaking by night, robbery, or mischief by fire committed on any building used as a human dwelling. Because the intruders committed house-breaking by night armed with lethal weapons, the homeowner's defensive force was lawful. [PPC Section 103, PPC Section 96]",
         ["Cites Section 103 PPC recognizing house-breaking by night as a ground extending private defence of property to causing death.",
          "Explains that lethal defensive force was legally justified within statutory limits."]),

        # 163. ppc-107
        (163, "ppc-107", "107", "Abetment of a thing",
         "A factory supervisor provides the duplicate master keys of the company vault to an outsider, points out the blind spots in security cameras, and advises him on the best time to enter. The outsider uses the keys and successfully steals thirty million rupees. Analyze the supervisor's liability under the Pakistan Penal Code.",
         "The factory supervisor is guilty of abetment of theft under Section 107 and Section 109 of the Pakistan Penal Code. Under Section 107 (clause 'Thirdly'), a person abets an offence who intentionally aids, by any act or illegal omission, the doing of that thing. By providing master keys and guidance on camera blind spots, the supervisor intentionally facilitated the crime. Because the substantive theft was consummated in consequence of his abetment, he is punishable under Section 109 with the same punishment provided for theft. [PPC Section 107, PPC Section 109, PPC Section 379]",
         ["Identifies intentional aiding under Section 107 PPC as a recognized mode of abetment.",
          "Applies Section 109 PPC establishing that the abettor receives the punishment of the substantive offence."]),

        # 164. ppc-120B
        (164, "ppc-120B", "120B", "Punishment of criminal conspiracy",
         "Three individuals hold secret meetings in a hotel room and formally agree to assassinate a public official using an explosive device. Before they can purchase explosives or take any overt action towards the target, police raid the room and seize written signed plans detailing their agreement. Determine whether they can be prosecuted for criminal conspiracy under Section 120B PPC.",
         "Yes, all three individuals can be prosecuted for criminal conspiracy under Section 120A and Section 120B of the Pakistan Penal Code. Under Section 120A, an agreement between two or more persons to commit an illegal act constitutes criminal conspiracy; where the agreement is to commit an offence, no overt act besides the agreement itself is required. Under Section 120B(1), because the conspiracy was to commit an offence punishable with death (murder), they are punishable in the same manner as if they had abetted the offence. [PPC Section 120A, PPC Section 120B]",
         ["Identifies that under Section 120A PPC, an agreement to commit an offence constitutes conspiracy without requiring an overt act.",
          "Applies Section 120B(1) PPC punishing conspirators to capital offences as abettors."]),

        # 165. ppc-149
        (165, "ppc-149", "149", "Every member of unlawful assembly guilty of offence committed in prosecution of common object",
         "Seven armed men assemble outside a rival's farmhouse with the declared common object of forcibly seizing land. During the confrontation, one of the members suddenly pulls out a pistol and shoots the landowner dead. The other six members argue that they did not fire the weapon and had not agreed to murder. Determine their legal liability under Section 149 PPC.",
         "Under Section 149 of the Pakistan Penal Code, all seven members are constructively guilty of murder. Section 149 provides that if an offence is committed by any member of an unlawful assembly in prosecution of the common object, or such as members knew to be likely to be committed, every person who is a member at the time is guilty of that offence. Because an armed mob seizing land naturally contemplates that fatal resistance may occur, the homicide was committed in prosecution of the common object or was known to be likely. [PPC Section 149, PPC Section 302]",
         ["Applies Section 149 PPC constructive liability to members of an unlawful assembly of five or more persons.",
          "Explains that knowledge of likelihood or prosecution of common object binds all co-members vicariously."]),

        # 166. ppc-300
        (166, "ppc-300", "300", "Qatl-i-amd",
         "Following a verbal dispute over a cricket match, the accused retrieves a heavy iron crowbar, waits behind a wall, and strikes the victim directly on the skull with full force, crushing his brain tissue and causing instant death. Explain how the prosecution establishes the mens rea and actus reus of qatl-e-amd under Section 300 PPC.",
         "To establish qatl-e-amd under Section 300 PPC, the prosecution must prove either: (1) intention of causing death; or (2) intention of causing bodily injury by doing an act which in the ordinary course of nature is likely to cause death; or (3) knowledge that the act is so imminently dangerous that it must in all probability cause death. Striking a victim on a vital organ (the skull) with a lethal iron crowbar with maximum force in the ordinary course of nature is likely to cause death, fulfilling the statutory definition of qatl-e-amd punishable under Section 302 PPC. [PPC Section 300, PPC Section 302]",
         ["Cites the statutory mental elements under Section 300 PPC (intention of causing death or bodily injury likely to cause death in ordinary course of nature).",
          "Connects the fatal blow on a vital organ to statutory qatl-e-amd."]),

        # 167. ppc-378
        (167, "ppc-378", "378", "Theft",
         "A guest visiting a friend's house notices a valuable diamond ring on a bedside table. Intending to take it permanently without the host's knowledge, the guest picks up the ring and slips it into his pocket, but is caught by the host before walking out the front door. The guest argues that because he never left the house, the theft was incomplete. Analyze this defence under Section 378 PPC.",
         "The guest's defence is legally invalid under Section 378 of the Pakistan Penal Code. Section 378 defines theft as intending to take dishonestly any moveable property out of the possession of any person without consent, and moving that property in order to such taking. Explanation 2 and the statutory text make it clear that the moment the property is moved in order to such taking, the offence of theft is legally complete. Leaving the premises is not an ingredient; slipping the ring into his pocket constituted completed theft punishable under Section 379 PPC. [PPC Section 378, PPC Section 379]",
         ["Explains that moving movable property with dishonest intention out of possession completes theft under Section 378 PPC.",
          "Refutes the misconception that leaving the premises is necessary to consummate theft."]),

        # 168. ppc-383
        (168, "ppc-383", "383", "Extortion",
         "An accused sends letters to a wealthy businessman threatening that unless Rs. 5,000,000 is delivered to a specified location, the accused will kidnap and poison the businessman's daughter. Put in severe terror of injury to his child, the businessman delivers the money. Analyze the offence under the Pakistan Penal Code.",
         "The accused has committed extortion under Section 383 of the Pakistan Penal Code. Section 383 defines extortion as intentionally putting any person in fear of any injury to that person or to any other, and thereby dishonestly inducing the person so put in fear to deliver any property. Threatening to kidnap and poison the businessman's daughter put him in fear of grievous injury to another, inducing delivery of five million rupees, punishable under Section 384 or aggravated Section 387 PPC. [PPC Section 383, PPC Section 384]",
         ["Identifies that putting a person in fear of injury to his daughter induces property delivery under Section 383 PPC.",
          "Distinguishes extortion from theft based on fear-induced delivery."]),

        # 169. ppc-405
        (169, "ppc-405", "405", "Criminal breach of trust",
         "A company appoints a chief cashier who is entrusted with Rs. 10,000,000 in cash exclusively for payroll disbursements. Instead of paying employees, the cashier takes the money and gambles it away on personal stock speculations. Differentiate criminal breach of trust from theft in this scenario.",
         "The cashier has committed criminal breach of trust under Section 405 PPC, punishable under Section 408 or Section 406 PPC. The essential distinction between theft and criminal breach of trust is that in theft, the initial taking of property is unlawful and out of possession without consent (Section 378). In criminal breach of trust, the offender is lawfully entrusted with property or dominion over property, and subsequently dishonestly misappropriates or converts it to his own use in violation of legal direction (Section 405). Here, lawful entrustment of payroll funds followed by dishonest gambling conversion constitutes criminal breach of trust. [PPC Section 405, PPC Section 406, PPC Section 408]",
         ["Explains the distinction between initial unlawful taking in theft versus lawful entrustment in criminal breach of trust under Section 405 PPC.",
          "Applies Section 405/408 PPC to the dishonest conversion of entrusted company payroll."]),

        # 170. ppc-415
        (170, "ppc-415", "415", "Cheating",
         "An individual falsely represents himself as an authorized customs clearing agent with government clearance, presents fake credentials, and fraudulently convinces an importer to advance Rs. 2,000,000 for clearing cargo, which the impostor pockets without performing any service. Detail the ingredients of cheating satisfied under Section 415 PPC.",
         "The individual's conduct satisfies all elements of cheating under Section 415 and Section 420 of the Pakistan Penal Code. Section 415 requires: (1) deceiving any person; (2) fraudulently or dishonestly inducing the person deceived to deliver property or consent to retain property; and (3) an act or omission causing damage or harm in body, mind, reputation, or property. By falsely impersonating a licensed agent with fake credentials, the impostor deceived the importer and dishonestly induced the transfer of two million rupees, punishable under Section 420 PPC. [PPC Section 415, PPC Section 420]",
         ["Identifies the elements of deception, fraudulent inducement, and property delivery under Section 415 PPC.",
          "Applies Section 420 PPC for cheating and dishonestly inducing delivery of property."]),
    ]

    for q_num, cid, sec_num, heading, q_text, ans_text, reasoning_pts in ppc_scen_ft_specs:
        add_fn(
            q_id=f"final_scen_ft_ppc_{q_num:03d}",
            category="factual_scenario",
            law="ppc",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": "ppc",
                "provision_type": "Section",
                "number": sec_num,
                "title": heading
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/ppc.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # 2.B 6 Constitution Scenario Free-Text (171 - 176)
    const_scen_ft_specs = [
        # 171. constitution-10A
        (171, "constitution-10A", "10A", "Right to fair trial",
         "A criminal court conducts a murder trial in secret in the judge's private chambers, denies the accused access to defence counsel, refuses to permit cross-examination of prosecution witnesses, and pronounces a capital conviction. Evaluate the constitutionality of this trial under Article 10A.",
         "The trial is unconstitutional and void for violating Article 10A of the Constitution of Pakistan. Article 10A guarantees that for the determination of any criminal charge against him, a person shall be entitled to a fair trial and due process. Due process fundamentally encompasses the right to be defended by counsel of choice, public proceedings, and the right to cross-examine adverse witnesses. Conducting a secret trial and denying cross-examination destroys the very essence of a fair trial under Article 10A. [Constitution Article 10A]",
         ["Cites Article 10A guaranteeing fair trial and due process in criminal charges.",
          "Identifies that denial of counsel and cross-examination vitiates the conviction as unconstitutional."]),

        # 172. constitution-19A
        (172, "constitution-19A", "19A", "Right to information",
         "A citizen files a formal application requesting copies of public procurement contracts, bidding evaluations, and expenditure audits for a publicly funded highway project. The ministry refuses, stating that internal government expenditures are strictly private matters. Assess the legality of the ministry's refusal under Article 19A.",
         "The ministry's refusal is unconstitutional under Article 19A of the Constitution of Pakistan. Article 19A establishes that every citizen has the right to access information in all matters of public importance, subject only to regulation and reasonable restrictions imposed by law. Public highway contracts involving state treasury funds are indisputably matters of public importance. A blanket refusal treating public expenditure as 'private' directly violates Article 19A. [Constitution Article 19A]",
         ["Applies Article 19A guaranteeing access to information in matters of public importance.",
          "Explains that public procurement and taxpayer expenditures are not private and must be disclosed subject to lawful regulations."]),

        # 173. constitution-25A
        (173, "constitution-25A", "25A", "Right to education",
         "A provincial government closes down all primary schools in an underprivileged rural district to divert education funds to luxury municipal beautification projects in the capital, leaving eight thousand children aged six to twelve without any school. Examine the state's constitutional obligation under Article 25A.",
         "The provincial government's action violates the mandatory constitutional duty codified in Article 25A of the Constitution of Pakistan. Article 25A explicitly mandates: 'The State shall provide free and compulsory education to all children of the age of five to sixteen years in such manner as may be determined by law.' This creates an enforceable positive constitutional right for children aged 5 to 16. Shutting down schools to divert funds to luxury projects directly breaches the State's fundamental obligation. [Constitution Article 25A]",
         ["Cites Article 25A mandating free and compulsory education for children aged 5 to 16.",
          "Explains that diverting funds and closing public schools violates an affirmative constitutional right."]),

        # 174. constitution-48
        (174, "constitution-48", "48", "President to act on advice, etc",
         "The Prime Minister advises the President to appoint a federal ambassador. The President personally dislikes the candidate, sends the advice back for reconsideration, and after the Prime Minister reiterates the advice without change, the President refuses to sign the appointment indefinitely. Determine the legal status of the President's refusal under Article 48.",
         "The President's indefinite refusal is unconstitutional under Article 48(1) of the Constitution of Pakistan. Under Article 48(1), the President is constitutionally bound to act in accordance with the advice of the Prime Minister. While the President may within fifteen days require reconsideration, once the advice is reiterated after reconsideration, the President 'shall, within ten days, act in accordance with the advice tendered after such reconsideration.' The President possesses no permanent pocket veto. [Constitution Article 48]",
         ["Applies Article 48(1) establishing that the President must act on advice of the Prime Minister.",
          "Explains that following reconsideration, the President must act within ten days and has no pocket veto."]),

        # 175. constitution-58
        (175, "constitution-58", "58", "Dissolution of the National Assembly",
         "The Prime Minister sends written advice to the President to dissolve the National Assembly. The President refuses to sign the dissolution order, stating that he believes the Assembly should serve its full term. What is the constitutional consequence after 48 hours under Article 58(1)?",
         "Under Article 58(1) of the Constitution of Pakistan, the National Assembly stands dissolved automatically by operation of the Constitution at the expiration of forty-eight hours after the Prime Minister has so advised, notwithstanding the President's refusal to sign the proclamation. The Prime Minister's advice triggers a self-executing constitutional clock that the President cannot veto. [Constitution Article 58]",
         ["Explains the self-executing 48-hour rule under Article 58(1) of the Constitution.",
          "Concludes that the National Assembly stands dissolved automatically regardless of presidential refusal."]),

        # 176. constitution-89
        (176, "constitution-89", "89", "Power of President to promulgate Ordinances",
         "While both the National Assembly and the Senate are in active session, the President promulgates an emergency tax Ordinance to circumvent anticipated parliamentary debate. Evaluate the legal validity of the Ordinance under Article 89(1).",
         "The Ordinance is ultra vires the Constitution and void ab initio under Article 89(1) of the Constitution of Pakistan. Article 89(1) explicitly restricts the President's ordinance-making power to circumstances 'except when the Senate or National Assembly is in session.' The non-session of both Houses is an indispensable jurisdictional prerequisite. Promulgating an ordinance while either House is in session is a patent constitutional usurpation of parliamentary authority. [Constitution Article 89]",
         ["Identifies that Article 89(1) limits ordinance promulgation strictly to times when Parliament is not in session.",
          "Concludes that an ordinance promulgated during an active legislative session is void ab initio."]),
    ]

    for q_num, cid, art_num, heading, q_text, ans_text, reasoning_pts in const_scen_ft_specs:
        add_fn(
            q_id=f"final_scen_ft_const_{q_num:03d}",
            category="factual_scenario",
            law="constitution",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": "constitution",
                "provision_type": "Article",
                "number": art_num,
                "title": heading
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/constitution.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # 2.C 4 PECA Scenario Free-Text (177 - 180)
    peca_scen_ft_specs = [
        # 177. peca-22A
        (177, "peca-22A", "22A", "Online grooming, solicitation and cyber enticement",
         "An adult creates a fictitious teenage gaming profile, contacts an eleven-year-old child online, builds trust over several weeks, and entices the minor to send explicit photographs and agree to meet in person for sexual acts. Analyze the offender's liability under PECA 2016.",
         "The offender is liable under Section 22A of the Prevention of Electronic Crimes Act, 2016 (PECA) for online grooming, solicitation, and cyber enticement of a minor. Section 22A penalizes anyone who intentionally communicates with a person who is, or is believed to be, a minor, to facilitate or entice sexual conduct or solicit explicit material. The offence carries rigorous imprisonment up to seven years and fine, or up to ten years if previously convicted. [PECA Section 22A]",
         ["Identifies Section 22A PECA 2016 governing online grooming, solicitation, and cyber enticement of minors.",
          "Notes the statutory imprisonment and child protection framework under PECA."]),

        # 178. peca-22B
        (178, "peca-22B", "22B", "Commercial sexual exploitation of children",
         "An organized syndicate operates a paid subscription website where users pay cryptocurrency to view live-streamed explicit sexual abuse and exploitation of minors. Under which provision of PECA 2016 are the operators prosecuted?",
         "The syndicate operators are prosecuted under Section 22B of PECA 2016 for commercial sexual exploitation of children. Section 22B specifically criminalizes using, procuring, or offering a minor for commercial sexual exploitation, or operating platforms for commercial child sexual abuse material. It carries severe imprisonment which may extend to fourteen years and fine not less than one million rupees. [PECA Section 22B]",
         ["Cites Section 22B PECA 2016 covering commercial sexual exploitation of children.",
          "Specifies the severe penal sanctions of up to fourteen years imprisonment and mandatory fines."]),

        # 179. peca-34
        (179, "peca-34", "34", "Warrant for disclosure of content data",
         "An authorized cybercrime investigator requires real-time stored email communications and chat transcripts of a cyber fraud syndicate from an electronic service provider. Explain the procedure and judicial oversight mandated under Section 34 PECA 2016.",
         "Under Section 34 of PECA 2016, an authorized officer cannot unilaterally seize content data; he must submit a formal application to the Court demonstrating reasonable grounds to believe that content data stored in an information system is reasonably required for criminal investigation of an identified PECA offence. The Court, after recording written reasons, may issue a warrant ordering disclosure. The warrant is initially limited to seven days unless formally extended by the Court. [PECA Section 34]",
         ["Explains that Section 34 PECA 2016 requires an application to the Court demonstrating reasonable grounds.",
          "Highlights the mandatory requirement for judicial oversight, written reasons, and the seven-day warrant limit."]),

        # 180. peca-35
        (180, "peca-35", "35", "Powers of an authorized officer",
         "During the execution of a lawful search warrant at an IT facility, an authorized officer encounters encrypted hard drives and password-protected databases. What statutory powers and limitations does Section 35 PECA 2016 confer on the officer regarding access and obtaining assistance?",
         "Under Section 35 of PECA 2016, an authorized officer executing a warrant has the power to: (1) inspect and operate any specified information system; (2) search specified data; (3) secure hardware and make forensic copies; and (4) require any person in control of the system to provide access, passwords, or technical assistance necessary to unencrypt and decrypt data. The exercise of these powers must strictly adhere to the scope of the judicial warrant and procedural safeguards. [PECA Section 35]",
         ["Enumerates powers under Section 35 PECA to access, inspect, copy data, and require decryption assistance.",
          "Emphasizes that powers must be exercised subject to statutory procedural safeguards and judicial warrants."]),
    ]

    for q_num, cid, sec_num, heading, q_text, ans_text, reasoning_pts in peca_scen_ft_specs:
        add_fn(
            q_id=f"final_scen_ft_peca_{q_num:03d}",
            category="factual_scenario",
            law="peca",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=[{
                "chunk_id": cid,
                "law": "peca",
                "provision_type": "Section",
                "number": sec_num,
                "title": heading
            }],
            reasoning_points=reasoning_pts,
            source_refs=[{"file": "raw/peca.txt", "chunk_id": cid}],
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )
