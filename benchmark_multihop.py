# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
benchmark_multihop.py

Contains definitions for 30 Complex Multi-Hop Inquiries (Free-Text):
- 12 Constitution Multi-Hop (final_mhop_const_181 to final_mhop_const_192)
- 10 PPC Multi-Hop (final_mhop_ppc_193 to final_mhop_ppc_202)
- 8 PECA Multi-Hop (final_mhop_peca_203 to final_mhop_peca_210)
Total: exactly 30 multi-hop questions testing cross-provision statutory interaction.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List


def add_all_multihop(add_fn: Callable[..., None], cmap: Dict[str, Dict[str, Any]]) -> None:
    # -------------------------------------------------------------------------
    # 1. 12 Constitution Multi-Hop Questions (181 - 192)
    # -------------------------------------------------------------------------
    const_mhop_specs = [
        # 181. Art 175A + Art 175B (Judicial Commission & FCC Composition)
        (181, [("constitution-175A", "Article", "175A", "Appointment of Judges to the Federal Constitutional Court, the Supreme Court, High Courts and the Federal Shariat Court"),
               ("constitution-175B", "Article", "175B", "Constitution of Federal Constitutional Court")],
         "constitution",
         "Explain the institutional interaction between the composition of the Federal Constitutional Court under Article 175B and the Judicial Commission of Pakistan under Article 175A for the appointment of its judges.",
         "Under Article 175B(1) of the Constitution (introduced by the 27th Amendment Act, 2025), the Federal Constitutional Court (FCC) consists of a Chief Justice and as many Judges as determined by Parliament, with a mandatory constitutional proviso requiring an equal number of Judges from each Province and at least one Judge from the Islamabad High Court. The appointment of these Judges is regulated through Article 175A, which establishes the Judicial Commission of Pakistan (JCP). For appointments to the FCC, clause (2) of Article 175A includes the Chief Justice of the FCC, the Chief Justice of the Supreme Court, and senior judges of both courts. Thus, the JCP operates as the constitutional nominating body whose selections must adhere to the provincial parity and Islamabad High Court quotas mandated by Article 175B. [Constitution Article 175A, Constitution Article 175B]",
         ["Identifies the Article 175B proviso mandating equal provincial representation and at least one Judge from Islamabad High Court in the FCC.",
          "Synthesizes Article 175A establishing the Judicial Commission of Pakistan as the body nominating FCC Judges."]),

        # 182. Art 175E + Art 175F (Original vs Appellate Jurisdiction of FCC)
        (182, [("constitution-175E", "Article", "175E", "Original jurisdiction of Federal Constitutional Court"),
               ("constitution-175F", "Article", "175F", "Appellate jurisdiction of the Federal Constitutional Court")],
         "constitution",
         "Differentiate the exclusive original jurisdiction of the Federal Constitutional Court under Article 175E from its appellate jurisdiction under Article 175F.",
         "Under Article 175E, the Federal Constitutional Court possesses exclusive original jurisdiction, to the exclusion of every other court in Pakistan, in any dispute between two or more Governments (defined as the Federal Government and Provincial Governments), wherein it pronounces declaratory judgments. In contrast, Article 175F governs the FCC's appellate jurisdiction, empowering it to hear and determine appeals from judgments, decrees, final orders, or sentences of a High Court where an Act of Parliament so provides, where the High Court certifies substantial questions of constitutional interpretation, or involving fundamental rights declarations. While Article 175E resolves inter-governmental disputes at first instance, Article 175F reviews subordinate High Court constitutional decisions on appeal. [Constitution Article 175E, Constitution Article 175F]",
         ["Distinguishes Article 175E exclusive original jurisdiction over inter-governmental disputes between Federation and Provinces.",
          "Analyzes Article 175F appellate jurisdiction over High Court constitutional judgments and fundamental rights questions."]),

        # 183. Art 175G + Art 188 (Review powers of FCC and Supreme Court)
        (183, [("constitution-175G", "Article", "175G", "Review of judgements or orders by the Federal Constitutional Court"),
               ("constitution-188", "Article", "188", "Review of judgments or orders by the Supreme Court")],
         "constitution",
         "Compare the statutory and procedural review powers vested in the Federal Constitutional Court under Article 175G and the Supreme Court under Article 188.",
         "Both Article 175G and Article 188 establish the constitutional power of review for the two apex courts within their respective jurisdictions. Article 175G empowers the Federal Constitutional Court to review any judgment pronounced or order made by it, subject to the provisions of any Act of Parliament and rules made by the FCC. Similarly, Article 188 empowers the Supreme Court to review its own judgments and orders, subject to parliamentary legislation and Supreme Court rules. Neither court exercises review over the other court's decisions under these articles; instead, each exercises internal plenary review over its own judgments, ensuring judicial error correction within their bifurcated jurisdictions. [Constitution Article 175G, Constitution Article 188]",
         ["Identifies Article 175G granting internal review to the Federal Constitutional Court subject to parliamentary Acts and FCC rules.",
          "Compares Article 188 granting internal review to the Supreme Court subject to its rules and Acts of Parliament."]),

        # 184. Art 175H + Art 186 (Advisory jurisdiction of apex courts)
        (184, [("constitution-175H", "Article", "175H", "Advisory jurisdiction"),
               ("constitution-187", "Article", "187", "Issue and execution of processes of Federal Constitutional Court and Supreme Court")],
         "constitution",
         "How does presidential reference under advisory jurisdiction under Article 175H relate to the enforcement of apex court processes under Article 187?",
         "Under Article 175H, the President may refer any question of law of public importance to the Federal Constitutional Court for consideration, whereupon the FCC considers the question and reports its advisory opinion to the President. While advisory opinions under Article 175H are non-adversarial consultations rather than executable decrees, Article 187 complements the judicial function by empowering the Federal Constitutional Court and the Supreme Court to issue such directions, orders, or decrees as may be necessary for doing complete justice in any pending case, including securing the attendance of persons or production of documents. Thus, Article 187 provides the coercive procedural machinery to obtain complete records even when the court considers matters of immense constitutional public importance. [Constitution Article 175H, Constitution Article 187]",
         ["Synthesizes Article 175H presidential advisory references on questions of law of public importance.",
          "Explains Article 187 complete justice powers to issue processes and compel document discovery."]),

        # 185. Art 185 + Art 175F (Appellate jurisdiction split between SC and FCC)
        (185, [("constitution-185", "Article", "185", "Appellate jurisdiction of the Supreme Court"),
               ("constitution-175F", "Article", "175F", "Appellate jurisdiction of the Federal Constitutional Court")],
         "constitution",
         "Analyze how the 27th Constitutional Amendment restructured the appellate jurisdiction of the Supreme Court under Article 185 in relation to Article 175F.",
         "Article 185(1) was amended to open with the restrictive clause: 'Subject to this Article and Article 175F, the Supreme Court shall have jurisdiction to hear and determine appeals from judgments, decrees, final orders or sentences of a High Court.' By subordinating Article 185 to Article 175F, the Constitution carves out constitutional questions, interpretation of constitutional benches under Article 202A, and matters involving fundamental rights declarations for the appellate jurisdiction of the Federal Constitutional Court under Article 175F. Meanwhile, the Supreme Court's appellate jurisdiction under Article 185 continues to govern non-constitutional civil, criminal, and statutory appeals, creating a dual appellate hierarchy. [Constitution Article 185, Constitution Article 175F]",
         ["Explains the subordination of Article 185 to Article 175F following constitutional restructuring.",
          "Delineates constitutional appeals going to the FCC under 175F versus general civil/criminal appeals to the Supreme Court under 185."]),

        # 186. Art 189 + Art 190 (Binding effect and executive assistance)
        (186, [("constitution-189", "Article", "189", "Decisions of Federal Constitutional Court and Supreme Court binding on other courts"),
               ("constitution-190", "Article", "190", "Action in aid of Federal Constitutional Court and Supreme Court")],
         "constitution",
         "Explain the hierarchy of binding judicial precedent under Article 189 and the corresponding obligation of executive authorities under Article 190.",
         "Article 189 establishes a definitive precedent hierarchy: clause (1) enacts that any decision of the Federal Constitutional Court on a question or principle of law is binding on all other courts in Pakistan, including the Supreme Court. Clause (2) provides that any decision of the Supreme Court is binding on all other courts in Pakistan except the Federal Constitutional Court. To give operational force to these binding rulings, Article 190 commands that all executive and judicial authorities throughout Pakistan shall act in aid of the Federal Constitutional Court and the Supreme Court. Disobedience by executive authorities violates Article 190 and constitutes contempt under Article 204. [Constitution Article 189, Constitution Article 190, Constitution Article 204]",
         ["Details Article 189 precedent rules: FCC binds all courts including Supreme Court; Supreme Court binds all courts except FCC.",
          "Synthesizes Article 190 mandating that all executive and judicial authorities act in aid of both apex courts."]),

        # 187. Art 199 + Art 202A (High Court writ jurisdiction and Constitutional Benches)
        (187, [("constitution-199", "Article", "199", "Jurisdiction of High Court"),
               ("constitution-202A", "Article", "202A", "Constitutional Benches of High Courts")],
         "constitution",
         "How do the Constitutional Benches established under Article 202A interface with the writ jurisdiction of a High Court under Article 199?",
         "Under Article 199, High Courts exercise judicial review powers to issue writs of prohibition, mandamus, certiorari, habeas corpus, and quo warranto, and enforce fundamental rights. Following the 26th Constitutional Amendment, Article 202A established Constitutional Benches in each High Court, comprising judges nominated by the Judicial Commission of Pakistan under Article 175A(5). Under Article 202A, matters involving the interpretation of constitutional provisions, challenge to the vires of statutes, or petitions raising substantial questions of constitutional law under Article 199 must be heard exclusively by the Constitutional Benches, rather than ordinary single or division benches. [Constitution Article 199, Constitution Article 202A, Constitution Article 175A]",
         ["Explains High Court judicial review and writ jurisdiction under Article 199.",
          "Analyzes Article 202A segregating constitutional interpretation and statutory vires challenges to Constitutional Benches nominated under Article 175A."]),

        # 188. Art 204 + Art 187 (Contempt of Court and Complete Justice)
        (188, [("constitution-204", "Article", "204", "Contempt of Court"),
               ("constitution-187", "Article", "187", "Issue and execution of processes of Federal Constitutional Court and Supreme Court")],
         "constitution",
         "Analyze how the contempt power under Article 204 reinforces the execution of judicial orders under Article 187.",
         "Article 187 empowers the Federal Constitutional Court and the Supreme Court to issue directions, orders, or decrees for doing complete justice, including compelling attendance or document discovery. If an executive officer, litigant, or authority refuses or fails to comply with such directions, the court invokes Article 204 (Contempt of Court). Under Article 204, the court has the constitutional power to punish any person who abuses its process, disobeys its order, or does anything tending to prejudice judicial proceedings or bring the court into hatred or contempt. Thus, Article 204 provides the coercive penal enforcement arm for orders issued under Article 187. [Constitution Article 204, Constitution Article 187]",
         ["Connects the complete justice and process powers of Article 187 with the punitive contempt jurisdiction of Article 204.",
          "Explains that defiance of Article 187 orders constitutes contempt punishable under Article 204."]),

        # 189. Art 209 + Art 175A (Supreme Judicial Council and Judicial Commission)
        (189, [("constitution-209", "Article", "209", "Supreme Judicial Council"),
               ("constitution-175A", "Article", "175A", "Appointment of Judges to the Federal Constitutional Court, the Supreme Court, High Courts and the Federal Shariat Court")],
         "constitution",
         "Differentiate the constitutional mandates and membership structures of the Judicial Commission of Pakistan under Article 175A and the Supreme Judicial Council under Article 209.",
         "Article 175A and Article 209 govern opposite ends of judicial tenure. Article 175A establishes the Judicial Commission of Pakistan (JCP), which is an appointment and performance evaluation body responsible for nominating judges to the FCC, Supreme Court, High Courts, and Federal Shariat Court. In contrast, Article 209 establishes the Supreme Judicial Council (SJC), which is a disciplinary accountability forum composed of the Chief Justice of the FCC, Chief Justice of the Supreme Court, senior judges of both courts, and senior High Court Chief Justices. While the JCP handles appointments and evaluations (Article 175A), the SJC investigates allegations of physical/mental incapacity or gross misconduct and recommends judicial removal to the President (Article 209). [Constitution Article 175A, Constitution Article 209]",
         ["Distinguishes the appointment/nomination mandate of the JCP under Article 175A from the disciplinary removal mandate of the SJC under Article 209.",
          "Synthesizes the reformed membership under the 27th Amendment including both FCC and Supreme Court leadership."]),

        # 190. Art 232 + Art 233 (Emergency Proclamation and Suspension of Fundamental Rights)
        (190, [("constitution-232", "Article", "232", "Proclamation of emergency on account of war, internal disturbance, etc"),
               ("constitution-233", "Article", "233", "Power to suspend Fundamental Rights, etc., during emergency period")],
         "constitution",
         "Examine the constitutional mechanism by which a Proclamation of Emergency under Article 232 authorizes the suspension of fundamental rights under Article 233.",
         "When the President issues a Proclamation of Emergency under Article 232 due to war, external aggression, or internal disturbance beyond provincial control, Article 233 is activated. Under Article 233(1), the state is automatically freed from the restrictions of Articles 15, 16, 17, 18, 19, and 24 to make laws or take executive actions. Furthermore, under Article 233(2), the President may by Order declare that the right to move any court for the enforcement of specified Fundamental Rights conferred by Chapter 1 of Part II, and all pending proceedings for their enforcement, shall remain suspended during the emergency. Every such Order must be laid before Parliament under Article 233(3). [Constitution Article 232, Constitution Article 233]",
         ["Connects the declaration of emergency under Article 232 to the suspension provisions of Article 233.",
          "Differentiates the automatic lifting of legislative restrictions under 233(1) from presidential orders suspending court access under 233(2)."]),

        # 191. Art 238 + Art 239 (Constitutional Amendment procedure and provincial boundaries)
        (191, [("constitution-238", "Article", "238", "Amendment of Constitution"),
               ("constitution-239", "Article", "239", "Constitution, amendment Bill")],
         "constitution",
         "Detail the multi-stage procedural requirements under Articles 238 and 239 for passing a constitutional amendment, including bills altering provincial boundaries.",
         "Article 238 establishes that the Constitution may be amended by Act of Parliament subject to Part XI. Article 239 specifies the procedure: a Bill may originate in either House, must be passed by not less than two-thirds of the total membership of each House, and if amended by the second House, reconsidered and passed by two-thirds of the originating House before being presented to the President for assent. Crucially, under Article 239(4), if the Bill would have the effect of altering the limits of a Province, it shall not be presented to the President unless it has been passed by the Provincial Assembly of that Province by the votes of not less than two-thirds of its total membership. Clause (5) ousts judicial review over constitutional amendments. [Constitution Article 238, Constitution Article 239]",
         ["Explains the two-thirds total membership voting requirement in both Houses under Article 239.",
          "Highlights the mandatory requirement of a two-thirds resolution from the affected Provincial Assembly under Article 239(4) for boundary changes."]),

        # 192. Art 248 + Art 4 (Constitutional immunity vs Due Process)
        (192, [("constitution-248", "Article", "248", "Protection to President, Governor, Minister, etc"),
               ("constitution-4", "Article", "4", "Right of individuals to be dealt with in accordance with law, etc")],
         "constitution",
         "Analyze how constitutional immunity under Article 248 is reconciled with the inalienable right of citizens to be dealt with in accordance with law under Article 4.",
         "Article 248 provides official immunity to the President, Governors, Prime Minister, and Ministers: clause (1) protects them from personal court answerability for the exercise of powers and performance of functions of their office, clause (2) bars criminal proceedings against the President or Governor during office, and clause (3) bars their arrest. However, this immunity is reconciled with Article 4 (the inalienable right of citizens to be treated in accordance with law) through the established constitutional principle that official immunity shields the person, not the administrative action. Unlawful executive acts, ultra vires statutory notifications, or illegal ministerial orders remain subject to judicial review under Article 199, where the Federation or Province is sued nominally, ensuring that governance remains subject to the rule of law. [Constitution Article 248, Constitution Article 4, Constitution Article 199]",
         ["Explains the personal immunity provisions of Article 248 for constitutional office-holders.",
          "Reconciles immunity with Article 4 by demonstrating that executive actions remain subject to judicial review against the state under Article 199."]),
    ]

    for q_num, cit_tuples, law, q_text, ans_text, reasoning_pts in const_mhop_specs:
        cits = []
        source_refs = []
        for cid, ptype, pnum, ptitle in cit_tuples:
            cits.append({
                "chunk_id": cid,
                "law": "constitution",
                "provision_type": ptype,
                "number": pnum,
                "title": ptitle
            })
            source_refs.append({"file": "raw/constitution.txt", "chunk_id": cid})

        add_fn(
            q_id=f"final_mhop_const_{q_num:03d}",
            category="multi_hop",
            law="constitution",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=cits,
            reasoning_points=reasoning_pts,
            source_refs=source_refs,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # -------------------------------------------------------------------------
    # 2. 10 PPC Multi-Hop Questions (193 - 202)
    # -------------------------------------------------------------------------
    ppc_mhop_specs = [
        # 193. PPC 34 + PPC 302 (Joint Intention and Qatl-e-amd)
        (193, [("ppc-34", "Section", "34", "Acts done by several persons in furtherance of common intention"),
               ("ppc-300", "Section", "300", "Qatl-i-amd"),
               ("ppc-302", "Section", "302", "Punishment of qatl-i-amd")],
         "ppc",
         "Explain how Section 34 PPC operates in conjunction with Section 300 and Section 302 PPC to hold co-accused liable for murder when only one assailant fired the fatal shot.",
         "Under Section 300 PPC, qatl-e-amd requires an intentional act causing death, punishable under Section 302. Where two or more individuals ambush a victim with a pre-arranged plan and shared common intention to kill, and one accused fires the fatal shot while the other blocks the escape route brandishing a weapon, Section 34 applies. Section 34 establishes joint vicarious liability: when a criminal act is done by several persons in furtherance of the common intention of all, each person is liable for that act in the same manner as if it were done by him alone. Consequently, the co-accused who did not fire is constructively guilty of qatl-e-amd under Section 302 read with Section 34 PPC. [PPC Section 34, PPC Section 300, PPC Section 302]",
         ["Applies Section 34 PPC common intention to constructive murder liability.",
          "Synthesizes Section 300 and Section 302 PPC establishing equal capital liability for co-perpetrators."]),

        # 194. PPC 109 + PPC 115 (Abetment of Capital Offences)
        (194, [("ppc-109", "Section", "109", "Punishment of abetment if the act abetted is committed in consequence and where no express provision is made for its punishment"),
               ("ppc-115", "Section", "115", "Abetment of offence punishable with death or imprisonment for life__if offence not committed; if act causing harm be done in consequence")],
         "ppc",
         "Distinguish the punishment of an abettor of a capital crime under Section 109 PPC when the crime is committed, from liability under Section 115 PPC when the offence is not committed.",
         "Under Section 109 PPC, if an abettor instigates or conspires to commit murder and the act abetted is committed in consequence of the abetment, the abettor is punished with the full punishment provided for the offence (death or life imprisonment under Section 302). Conversely, Section 115 PPC governs situations where the abetted capital offence is not committed: the abettor is punished with imprisonment of either description for a term which may extend to seven years, and fine; if an act causing hurt is done in consequence of the abetment, the imprisonment may extend to fourteen years. Thus, consummation under Section 109 triggers full substantive punishment, whereas non-consummation under Section 115 reduces liability. [PPC Section 109, PPC Section 115]",
         ["Contrasts consummated abetment under Section 109 receiving the substantive offence penalty.",
          "Analyzes non-consummated capital abetment under Section 115 capping punishment at seven years (or fourteen years if hurt is caused)."]),

        # 195. PPC 120B + PPC 109 (Criminal conspiracy and abetment penalty equivalence)
        (195, [("ppc-120A", "Section", "120A", "Definition of criminal conspiracy"),
               ("ppc-120B", "Section", "120B", "Punishment of criminal conspiracy"),
               ("ppc-109", "Section", "109", "Punishment of abetment if the act abetted is committed in consequence and where no express provision is made for its punishment")],
         "ppc",
         "Explain how Section 120B(1) PPC borrows the sentencing framework of Section 109 PPC for conspiracies to commit serious offences.",
         "Section 120A defines criminal conspiracy as an agreement between two or more persons to commit an illegal act. When the agreement is to commit an offence punishable with death, imprisonment for life, or rigorous imprisonment for a term of two years or upwards, Section 120B(1) PPC enacts that, where no express provision exists for its punishment, the conspirator shall be punished in the same manner as if he had abetted such offence. This directly incorporates the punitive provisions of Section 109 PPC, making the conspirators liable to the same penalty as an abettor of the substantive target offence. [PPC Section 120A, PPC Section 120B, PPC Section 109]",
         ["Identifies that Section 120B(1) PPC incorporates the punishment of abetment for major criminal conspiracies.",
          "Synthesizes Section 109 PPC as the benchmark for sentencing conspirators."]),

        # 196. PPC 141 + PPC 146 + PPC 149 (Unlawful assembly to Rioting to Vicarious Murder)
        (196, [("ppc-141", "Section", "141", "Unlawful assembly"),
               ("ppc-146", "Section", "146", "Rioting"),
               ("ppc-149", "Section", "149", "Every member of unlawful assembly guilty of offence committed in prosecution of common object")],
         "ppc",
         "Trace the progressive statutory escalation from an 'unlawful assembly' under Section 141, to 'rioting' under Section 146, to constructive felony murder under Section 149 PPC.",
         "The statutory progression begins under Section 141 PPC, which designates an assembly of five or more persons sharing an illegal common object (such as overawing the government, resisting law, or committing an offence) as an unlawful assembly. Under Section 146, the moment force or violence is used by that unlawful assembly or any member thereof in prosecution of the common object, the assembly escalates into the offence of rioting. Finally, under Section 149, if any member of that rioting mob commits an offence (such as homicide) in prosecution of the common object or such as members knew to be likely, every member present at the time becomes constructively guilty of that substantive crime, regardless of who inflicted the fatal blow. [PPC Section 141, PPC Section 146, PPC Section 149]",
         ["Traces the three-tier progression: Section 141 (assembly of 5+ with illegal object), Section 146 (use of force/violence creating rioting), and Section 149 (constructive vicarious guilt for resulting offences).",
          "Explains that vicarious liability attaches to all members without requiring individual lethal acts."]),

        # 197. PPC 300 + PPC 306 + PPC 308 (Qatl-e-amd, Qisas exemptions, and Ta'zir)
        (197, [("ppc-300", "Section", "300", "Qatl-i-amd"),
               ("ppc-306", "Section", "306", "Qatl-i-amd not liable to qisas"),
               ("ppc-308", "Section", "308", "Punishment in qatl-i-amd not liable to qisas, etc")],
         "ppc",
         "Detail the multi-step statutory analysis when an act satisfying qatl-e-amd under Section 300 falls under a Section 306 exemption, leading to punishment under Section 308 PPC.",
         "The analysis proceeds in three stages: First, the prosecution must establish the elements of qatl-e-amd under Section 300 PPC (intentional causing of death). Second, the court examines whether the case falls under Section 306, which provides that qatl-e-amd shall not be liable to qisas if: (a) the offender is a minor or insane; (b) the offender causes the death of his child or grandchild; or (c) any wali of the victim is a direct descendant of the offender. Third, if an exemption under Section 306 applies, the court turns to Section 308 PPC: capital punishment as qisas is barred, but the offender remains liable to diyat and the court may also award imprisonment of either description for a term up to twenty-five years as ta'zir. [PPC Section 300, PPC Section 306, PPC Section 308]",
         ["Identifies the interplay between defining murder under Section 300 and the statutory exemptions to qisas under Section 306.",
          "Explains the application of Section 308 PPC imposing mandatory diyat and up to twenty-five years ta'zir."]),

        # 198. PPC 378 + PPC 390 + PPC 392 (Theft escalating into Robbery)
        (198, [("ppc-378", "Section", "378", "Theft"),
               ("ppc-390", "Section", "390", "Robbery When theft is robbery When extortion is robbery"),
               ("ppc-392", "Section", "392", "Punishment for robbery")],
         "ppc",
         "Explain the statutory threshold under Section 390 PPC that transforms the offence of theft under Section 378 into robbery punishable under Section 392.",
         "Theft under Section 378 PPC consists of dishonestly moving movable property out of a person's possession without consent. Under Section 390 PPC, theft transforms into robbery if, in order to the committing of the theft, or in committing the theft, or in carrying away property obtained by theft, the offender for that end voluntarily causes or attempts to cause to any person death or hurt or wrongful restraint, or fear of instant death, instant hurt, or instant wrongful restraint. The introduction of personal violent force or immediate terror converts property theft into robbery, escalating the penal consequence from three years under Section 379 to rigorous imprisonment up to ten years (or fourteen years on highways) under Section 392 PPC. [PPC Section 378, PPC Section 390, PPC Section 392]",
         ["Analyzes the converting element under Section 390 PPC (causing or threatening instant death, hurt, or wrongful restraint).",
          "Connects the transformation from basic theft under Section 378 to aggravated robbery under Section 392."]),

        # 199. PPC 390 + PPC 391 + PPC 395 (Robbery escalating into Dacoity)
        (199, [("ppc-390", "Section", "390", "Robbery When theft is robbery When extortion is robbery"),
               ("ppc-391", "Section", "391", "Dacoity"),
               ("ppc-395", "Section", "395", "Punishment for dacoity")],
         "ppc",
         "Analyze the numerical and organizational criteria under Section 391 PPC that elevate robbery under Section 390 into dacoity punishable under Section 395.",
         "Section 390 PPC establishes robbery through the application or threat of instant violence during theft or extortion. Section 391 PPC elevates robbery to dacoity strictly based on the numerical strength of co-perpetrators: when five or more persons conjointly commit or attempt to commit a robbery, or where the whole number of persons conjointly committing or attempting robbery and persons present and aiding amounts to five or more, every person is guilty of dacoity. Section 395 PPC reflects the heightened public peril of armed gang banditry by mandating imprisonment for life or rigorous imprisonment of not less than four years nor more than ten years, and fine. [PPC Section 390, PPC Section 391, PPC Section 395]",
         ["Identifies the statutory quorum of five or more persons under Section 391 converting robbery into dacoity.",
          "Synthesizes Section 395 sentencing imposing life imprisonment or 4 to 10 years rigorous imprisonment."]),

        # 200. PPC 463 + PPC 465 + PPC 471 (Forgery and Using Forged Documents)
        (200, [("ppc-463", "Section", "463", "Forgery"),
               ("ppc-465", "Section", "465", "Punishment for forgery"),
               ("ppc-471", "Section", "471", "Using as genuine a forged document")],
         "ppc",
         "How do Section 463 and Section 465 PPC define and punish forgery, and how does Section 471 PPC extend identical punishment to users who did not manufacture the false document?",
         "Section 463 PPC defines forgery as making any false document with intent to cause damage or injury, support any claim or title, cause property transfer, or commit fraud. Section 465 provides the punishment for making a forged document (imprisonment up to two years, or fine, or both). Section 471 PPC bridges the gap between the manufacturer and the beneficiary: whoever fraudulently or dishonestly uses as genuine any document which he knows or has reason to believe to be a forged document, shall be punished in the same manner as if he had forged such document under Section 465. Thus, uttering or presenting a forged instrument carries equal criminal guilt to forging it. [PPC Section 463, PPC Section 465, PPC Section 471]",
         ["Defines forgery under Section 463 and its baseline penalty under Section 465 PPC.",
          "Applies Section 471 PPC demonstrating that using a forged document attracts the exact same punishment as forging it."]),

        # 201. PPC 300 + PPC 304 + PPC 302(a) (Proof standards and execution of Qisas)
        (201, [("ppc-300", "Section", "300", "Qatl-i-amd"),
               ("ppc-304", "Section", "304", "Proof of qatl-i-amd liable to qisas, etc"),
               ("ppc-302", "Section", "302", "Punishment of qatl-i-amd")],
         "ppc",
         "Examine the strict evidentiary gate under Section 304 PPC required before a court can award the sentence of death as qisas under clause (a) of Section 302.",
         "To award death as qisas under Section 302(a) PPC for qatl-e-amd (defined under Section 300), the trial court cannot rely on ordinary circumstantial evidence. Section 304(1) establishes an exclusive two-pronged evidentiary threshold: the proof must consist of either: (a) the voluntary and true confession of the accused before a competent court; or (b) the testimony of at least two male Muslim adult witnesses who meet the religious standards of Tazkiya-al-Shahood (truthfulness and abstention from major sins), examined in the presence of the accused. If this rigorous standard is not met, the court cannot award death as qisas under 302(a), but must proceed to evaluate the evidence for ta'zir under Section 302(b) or 302(c). [PPC Section 300, PPC Section 304, PPC Section 302]",
         ["Identifies the two exclusive proofs under Section 304 PPC (confession before competent court or two male Muslim eyewitnesses passing Tazkiya-al-Shahood).",
          "Explains that failure to satisfy Section 304 precludes capital qisas under Section 302(a) and remits the case to ta'zir under 302(b)."]),

        # 202. PPC 302 + PPC 309 + PPC 311 (Pardon by Walis and Judicial Discretion in Ta'zir)
        (202, [("ppc-302", "Section", "302", "Punishment of qatl-i-amd"),
               ("ppc-309", "Section", "309", "Waiver (Afw) (عفو) of qisas in qatl-i-amd"),
               ("ppc-311", "Section", "311", "Ta'zir after waiver or compounding of right of qisas in qatl-i-amd")],
         "ppc",
         "Analyze the legal effect when the legal heirs (walis) waive qisas under Section 309 PPC, and explain the court's power to award ta'zir under Section 311 PPC.",
         "Under Section 309 PPC, an adult sane wali may waive (afw) his right of qisas in qatl-e-amd without any compensation. However, waiver by the heirs does not result in automatic release of the offender. Under Section 311 PPC, notwithstanding the waiver or compounding of qisas, if the court, having regard to the facts and circumstances of the case, past conduct of the offender, or if the offence was committed in the name of honour, considers the accused a threat to society (fasad-fil-arz), the court retains plenary judicial power to punish the offender with imprisonment for life or up to fourteen years as ta'zir. Thus, Section 311 prevents murderers from exploiting family compromises to evade societal retribution. [PPC Section 302, PPC Section 309, PPC Section 311]",
         ["Explains waiver of qisas by walis under Section 309 PPC.",
          "Synthesizes Section 311 PPC empowering the court to impose life imprisonment or ta'zir for fasad-fil-arz despite family waiver."]),
    ]

    for q_num, cit_tuples, law, q_text, ans_text, reasoning_pts in ppc_mhop_specs:
        cits = []
        source_refs = []
        for cid, ptype, pnum, ptitle in cit_tuples:
            cits.append({
                "chunk_id": cid,
                "law": "ppc",
                "provision_type": ptype,
                "number": pnum,
                "title": ptitle
            })
            source_refs.append({"file": "raw/ppc.txt", "chunk_id": cid})

        add_fn(
            q_id=f"final_mhop_ppc_{q_num:03d}",
            category="multi_hop",
            law="ppc",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=cits,
            reasoning_points=reasoning_pts,
            source_refs=source_refs,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )

    # -------------------------------------------------------------------------
    # 3. 8 PECA Multi-Hop Questions (203 - 210)
    # -------------------------------------------------------------------------
    peca_mhop_specs = [
        # 203. PECA 28 + PPC Provisions (Incorporation of Penal Code)
        (203, [("peca-28", "Section", "28", "Pakistan Penal Code, 1860 (Act XLV of 1860) to apply"),
               ("peca-50", "Section", "50", "Relation of the Act with other laws")],
         "peca",
         "Explain how Section 28 of PECA 2016 incorporates the Pakistan Penal Code, and how Section 50 of PECA regulates conflicts between PECA and other statutes.",
         "Section 28 of PECA 2016 explicitly enacts: 'The provisions of the Pakistan Penal Code, 1860 (Act XLV of 1860) to the extent that they are not inconsistent with anything provided in this Act shall apply to offences provided in this Act.' This establishes the PPC as a supplementary general penal code for cybercrimes (governing general exceptions, joint intention under Section 34, abetment under Section 107, and conspiracy). However, Section 50 of PECA provides that the provisions of PECA shall have overriding effect notwithstanding anything contained in any other law for the time being in force. Therefore, where PECA provides a specific definition, procedural safeguard, or penalty, it overrides the PPC; where PECA is silent, the PPC operates seamlessly via Section 28. [PECA Section 28, PECA Section 50]",
         ["Analyzes Section 28 PECA applying the PPC to electronic crimes to the extent of non-inconsistency.",
          "Synthesizes Section 50 PECA overriding conflicting external laws."]),

        # 204. PECA 43 + PECA 10 + PECA 21 (Bailable vs Non-bailable cyber offences)
        (204, [("peca-43", "Section", "43", "Offences to be compoundable and non-cognizable"),
               ("peca-10", "Section", "10", "Cyber terrorism"),
               ("peca-21", "Section", "21", "Offences against modesty of a natural person and minor")],
         "peca",
         "Analyze the procedural classification of cyber offences under Section 43 of PECA 2016, contrasting routine offences with cyber terrorism (Section 10) and offences against modesty (Section 21).",
         "Section 43 of PECA 2016 establishes a two-tier procedural classification: under subsection (1), the default statutory rule is that all offences under PECA are non-cognizable, bailable, and compoundable. However, subsection (2) creates an express felony exception: offences under sections 10 (Cyber terrorism), 21 (Offences against modesty of a natural person and minor), 13, 14, 20, 22, 22A, 22B, 22C, and 26A, and abetment thereof, are strictly non-bailable, non-compoundable, and cognizable by the investigation agency without a warrant. Thus, while routine cyber offences allow bail and compromise, heinous offences like cyber terrorism and child/female modesty violations are cognizable felonies. [PECA Section 43, PECA Section 10, PECA Section 21]",
         ["Details Section 43(1) default rule of non-cognizable, bailable, and compoundable status.",
          "Identifies Section 43(2) exceptions making Section 10 and Section 21 non-bailable, non-compoundable, and cognizable."]),

        # 205. PECA 44 + PECA 47 (Designation of trial courts and appellate hierarchy)
        (205, [("peca-44", "Section", "44", "Cognizance and trial of offences"),
               ("peca-47", "Section", "47", "Appeal")],
         "peca",
         "Trace the judicial trial and appellate hierarchy established under Section 44 and Section 47 of PECA 2016.",
         "Under Section 44(1) of PECA 2016, the Federal Government, in consultation with the Chief Justice of the respective High Court, designates presiding officers of Courts (Sessions Courts) to try offences under the Act, and subsection (2) arranges specialized training in cyber forensics, electronic transactions, and data protection. Once a final judgment or order is passed, Section 47 governs appeals: within thirty days from the provision of a certified copy, an appeal lies to the High Court concerned if passed by a court of sessions, or to the court of sessions if passed by a magistrate. [PECA Section 44, PECA Section 47]",
         ["Explains the designation and specialized training of trial courts under Section 44 PECA.",
          "Traces the thirty-day appellate path to the High Court or Sessions Court under Section 47 PECA."]),

        # 206. PECA 37 + Constitution Art 19 (Online blocking vs Freedom of Speech)
        (206, [("peca-37", "Section", "37", "Unlawful on-line content"),
               ("constitution-19", "Article", "19", "Freedom of speech, etc")],
         "peca",
         "Examine how the power of the Pakistan Telecommunication Authority to block online content under Section 37 of PECA 2016 directly mirrors the constitutional limitations in Article 19.",
         "Section 37(1) of PECA 2016 empowers the Authority (PTA) to remove, block, or issue directions for blocking access to information through any information system if considered necessary. The statutory grounds enumerated in Section 37 verbatim replicate the constitutional restrictions in Article 19: 'in the interest of the glory of Islam or the integrity, security or defence of Pakistan or any part thereof, public order, decency or morality, or in relation to contempt of court or commission of or incitement to an offence.' Under Section 37(2), the exercise of this blocking power must adhere to transparent rules and oversight safeguards prescribed with Federal Government approval, ensuring that administrative censorship does not infringe the fundamental core of Article 19. [PECA Section 37, Constitution Article 19]",
         ["Demonstrates that Section 37 PECA incorporates the verbatim constitutional grounds of Article 19 of the Constitution.",
          "Emphasizes the requirement for transparent procedural rules and oversight to safeguard freedom of speech."]),

        # 207. PECA 38 + PECA 31 / 34 (Service Provider Liability and Compliance with Warrants)
        (207, [("peca-38", "Section", "38", "Limitation of liability of service providers"),
               ("peca-31", "Section", "31", "Expedited preservation and acquisition of data"),
               ("peca-34", "Section", "34", "Warrant for disclosure of content data")],
         "peca",
         "Explain how the statutory safe-harbour immunity granted to internet service providers under Section 38 of PECA 2016 is conditioned upon compliance with preservation notices and judicial warrants under Sections 31 and 34.",
         "Section 38(1) of PECA 2016 establishes intermediary safe-harbour: no service provider is subject to civil or criminal liability for third-party data or transmission to which they merely provide access, provided they do not initiate transmission, select the receiver, or modify information. However, this immunity is conditional. Under Section 31, service providers must comply with expedited preservation notices issued by authorized officers for up to ninety days. Under Section 34, upon receipt of a judicial warrant, they must disclose content data. Failure to comply with lawful preservation notices or judicial warrants forfeits immunity and exposes the provider or its officers to penal sanctions under Section 32 and contempt under Section 36. [PECA Section 38, PECA Section 31, PECA Section 34]",
         ["Details intermediary safe-harbour immunity under Section 38 PECA.",
          "Explains that immunity requires active compliance with preservation notices (Section 31) and judicial disclosure warrants (Section 34)."]),

        # 208. PECA 30 + PECA 30A (Investigation agency powers and Remand limits)
        (208, [("peca-30", "Section", "30", "Power to investigate"),
               ("peca-30A", "Section", "30A", "Remand")],
         "peca",
         "Analyze the statutory limits placed upon investigating officers under Section 30 and Section 30A of PECA 2016 regarding investigation and physical remand.",
         "Section 30 of PECA 2016 mandates that only an authorized officer of the designated investigation agency (the Federal Investigation Agency) possesses the power to investigate offences under the Act, subject to strict training and procedural compliance. When an accused is arrested, Section 30A strictly regulates remand into custody: physical custody can only be granted by a competent court upon an application recording specific grounds, and the court must balance the necessity of technical investigation against statutory safeguards, avoiding arbitrary prolonged police lockup. [PECA Section 30, PECA Section 30A]",
         ["Identifies Section 30 restricting investigation exclusively to authorized agency officers.",
          "Synthesizes Section 30A governing judicial scrutiny and statutory limitations on remand."]),

        # 209. PECA 41 + PECA 35 (Confidentiality of seized data and officer liability)
        (209, [("peca-41", "Section", "41", "Confidentiality of information"),
               ("peca-35", "Section", "35", "Powers of an authorized officer")],
         "peca",
         "How does Section 41 of PECA 2016 penalize an authorized officer who abuses his search and seizure powers under Section 35 by leaking private electronic data?",
         "While Section 35 of PECA 2016 confers broad powers upon an authorized officer to search, seize, access, and copy electronic information systems and data under a warrant, Section 41 provides an essential counter-weight by enforcing strict confidentiality. Section 41 enacts that any person who has secured access to any material or electronic record under the Act and discloses such material to any other person without the consent of the person concerned or without lawful authority, shall be punished with imprisonment for a term which may extend to three years, or with fine up to one million rupees, or with both. Thus, Section 41 criminalizes official data leaks by investigating personnel. [PECA Section 41, PECA Section 35]",
         ["Connects officer search and seizure access under Section 35 PECA with the confidentiality mandate under Section 41.",
          "Explains that unauthorized disclosure of accessed private records is punishable with up to three years imprisonment and one million rupees fine."]),

        # 210. PECA 3 + PECA 6 + PECA 10 (Access vs Critical Infrastructure vs Cyber Terrorism)
        (210, [("peca-3", "Section", "3", "Unauthorized access to information system or data"),
               ("peca-6", "Section", "6", "Unauthorized access to critical infrastructure information system or data"),
               ("peca-10", "Section", "10", "Cyber terrorism")],
         "peca",
         "Trace the three-tier escalation in PECA 2016 from simple unauthorized access (Section 3), to critical infrastructure intrusion (Section 6), to cyber terrorism (Section 10).",
         "PECA establishes a clear three-tier hierarchy based on target criticality and mens rea: Tier 1 is Section 3, which penalizes gaining unauthorized access to any ordinary computer or data with dishonest intent (punishable with up to three months imprisonment or 50,000 rupees fine). Tier 2 is Section 6, which elevates the offence when the target is a designated 'critical infrastructure' system (vital national security, banking, or energy grids), increasing the punishment to up to three years imprisonment or one million rupees fine. Tier 3 is Section 10 (Cyber terrorism), which applies when unauthorized access or damage under Section 6 is committed with the specific terrorist intent to coerce the Government, create fear in society, advance sectarian hatred, or advance proscribed organizations, escalating punishment to fourteen years imprisonment or fifty million rupees fine. [PECA Section 3, PECA Section 6, PECA Section 10]",
         ["Traces the three-tier severity: Section 3 (basic access, 3 months), Section 6 (critical infrastructure access, 3 years), and Section 10 (cyber terrorism, 14 years).",
          "Explains how mens rea (dishonest intent vs terrorist coercion) and target sensitivity elevate the offence."]),
    ]

    for q_num, cit_tuples, law, q_text, ans_text, reasoning_pts in peca_mhop_specs:
        cits = []
        source_refs = []
        for cid, ptype, pnum, ptitle in cit_tuples:
            cits.append({
                "chunk_id": cid,
                "law": "peca",
                "provision_type": ptype,
                "number": pnum,
                "title": ptitle
            })
            source_refs.append({"file": "raw/peca.txt", "chunk_id": cid})

        add_fn(
            q_id=f"final_mhop_peca_{q_num:03d}",
            category="multi_hop",
            law="peca",
            difficulty="hard",
            question=q_text,
            options=None,
            answer=ans_text,
            citations=cits,
            reasoning_points=reasoning_pts,
            source_refs=source_refs,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )
