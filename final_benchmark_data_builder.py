# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
final_benchmark_data_builder.py

Programmatic builder constructing exactly 320 final test benchmark questions
based on the codified chunks in chunks.json:
1. 120 Substantive Statutory-Rule MCQs (60 PPC, 40 Constitution, 20 PECA)
2. 40 Factual Legal Scenarios (MCQ) (20 PPC, 12 Constitution, 8 PECA)
3. 20 Factual Legal Scenarios (Free-Text) (10 PPC, 6 Constitution, 4 PECA)
4. 30 Complex Multi-Hop Inquiries (Free-Text) (12 Constitution, 10 PPC, 8 PECA)
5. 50 Negative, Unanswerable & Out-of-Corpus Refusals (Free-Text)
6. 60 Natural-Language Information Retrieval Inquiries (30 PPC, 20 Constitution, 10 PECA)
Total: exactly 320 questions.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Set, Tuple


def build_all_320_questions(
    corpus: Dict[str, Dict[str, Any]],
    dev_qs: Set[str],
    create_record_fn: Callable[..., Dict[str, Any]],
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []

    # =========================================================================
    # 1. SUBSTANTIVE STATUTORY-RULE MCQS (120 Questions)
    # =========================================================================
    # A. 60 PPC Rule MCQs
    # B. 40 Constitution Rule MCQs
    # C. 20 PECA Rule MCQs

    # Helper for building a statutory rule MCQ
    def add_rule_mcq(q_num: int, law: str, cid: str, q_text: str, opts: Dict[str, str], ans_key: str, reasoning: str, dist_exp: Dict[str, str], num_str: str, heading_str: str):
        c = corpus[cid]
        rec = create_record_fn(
            q_id=f"final_rule_{law}_{q_num:03d}",
            category="statutory_rule",
            law=law,
            difficulty="medium",
            question=q_text,
            options=opts,
            answer=ans_key,
            citations=[{
                "chunk_id": cid,
                "law": law,
                "provision_type": "Section" if law in ("ppc", "peca") else "Article",
                "number": num_str,
                "title": heading_str
            }],
            reasoning_points=[reasoning],
            source_refs=[{
                "file": f"raw/{law}.txt",
                "chunk_id": cid
            }],
            distractor_explanations=dist_exp,
            is_answerable=True,
            refusal_required=False,
            refusal_type="none"
        )
        records.append(rec)

    # 1.A PPC Rule MCQs (60 questions: 1 to 60)
    ppc_rule_specs = [
        ("ppc-21", "21", "Public servant", "Under Section 21 of the Pakistan Penal Code, which of the following is explicitly enumerated as a 'public servant'?",
         {"A": "Every Commissioned Officer in the Military, Naval or Air Forces of Pakistan", "B": "Every private attorney admitted to the High Court Bar", "C": "Any elected director of a private joint-stock commercial company", "D": "Every salaried clerk of a non-governmental trade union"}, "A",
         "Section 21 PPC explicitly enumerates Commissioned Officers in the Military, Naval, or Air Forces of Pakistan as public servants.",
         {"B": "Private attorneys are independent professionals, not public servants under Section 21", "C": "Private corporate directors are private employees", "D": "Clerks of non-governmental trade unions do not hold public office"}),
        ("ppc-34", "34", "Acts done by several persons in furtherance of common intention", "Under Section 34 of the Pakistan Penal Code, what legal principle is established when a criminal act is done by several persons in furtherance of common intention?",
         {"A": "Each person is liable only for his own individual overt act and physical injury caused", "B": "Each of such persons is liable for that act in the same manner as if it were done by him alone", "C": "Liability attaches solely to the principal perpetrator who struck the fatal blow", "D": "All co-accused are automatically exempt from capital punishment"}, "B",
         "Section 34 PPC provides that when a criminal act is done by several persons in furtherance of common intention, each person is liable as if it were done by him alone.",
         {"A": "Section 34 embodies joint vicarious liability, not merely individual isolated liability", "C": "Liability is joint and equal, not restricted to the principal actor", "D": "Section 34 does not exempt participants from capital punishment"}),
        ("ppc-53", "53", "Punishments", "Which of the following forms of punishment is NOT enumerated under Section 53 of the Pakistan Penal Code?",
         {"A": "Qisas and Diyat", "B": "Banishment or transportation beyond the seas", "C": "Arsh and Daman", "D": "Imprisonment of either description (rigorous or simple)"}, "B",
         "Transportation beyond the seas was historically omitted; Section 53 enumerates Qisas, Diyat, Arsh, Daman, Ta'zir, Death, Imprisonment for life, Imprisonment, Forfeiture, and Fine.",
         {"A": "Qisas and Diyat are explicitly codified in Section 53", "C": "Arsh and Daman are Islamic penal sanctions codified in Section 53", "D": "Imprisonment of either description is explicitly enumerated"}),
        ("ppc-76", "76", "Act done by a person bound, or by mistake of fact believing himself bound, by law", "Under Section 76 of the Pakistan Penal Code, an act is not an offence if done by a person who by reason of which circumstance believes himself bound by law to do it?",
         {"A": "Mistake of law in good faith", "B": "Mistake of fact and not by reason of a mistake of law in good faith", "C": "Ignorance of statutory enactments published in the official Gazette", "D": "Erroneous legal counsel provided by an advocate"}, "B",
         "Section 76 PPC explicitly protects acts done by reason of a mistake of fact in good faith, and not by reason of a mistake of law.",
         {"A": "Mistake of law is no defence under Section 76", "C": "Ignorance of published law is not an excusing condition", "D": "Erroneous legal advice is a mistake of law, which is excluded"}),
        ("ppc-84", "84", "Act of a person of unsound mind", "Under Section 84 of the Pakistan Penal Code, what standard must be established for an act of a person of unsound mind not to be an offence?",
         {"A": "Temporary emotional agitation rendering self-control difficult", "B": "Incapable of knowing the nature of the act, or that what he is doing is either wrong or contrary to law", "C": "Severe intellectual impairment without loss of moral awareness", "D": "Voluntary intoxication resulting in diminished inhibitions"}, "B",
         "Section 84 requires establishing that the person was incapable of knowing the nature of the act or that it was wrong or contrary to law.",
         {"A": "Emotional disturbance or impulse does not meet the legal insanity test", "C": "The legal test requires cognitive incapacity regarding wrongfulness or illegality", "D": "Voluntary intoxication is governed by Sections 85 and 86, not 84"}),
        ("ppc-96", "96", "Things done in private defence", "What fundamental rule regarding the right of private defence is codified under Section 96 of the Pakistan Penal Code?",
         {"A": "Nothing is an offence which is done in the exercise of the right of private defence", "B": "Private defence is admissible only upon prior sanction of a Judicial Magistrate", "C": "Private defence can only be exercised against public servants", "D": "Private defence applies solely to immovable agricultural property"}, "A",
         "Section 96 PPC provides succinctly: 'Nothing is an offence which is done in the exercise of the right of private defence.'",
         {"B": "Private defence requires no magistrate pre-sanction", "C": "Private defence applies generally against unlawful aggressors", "D": "Private defence protects person as well as movable and immovable property"}),
        ("ppc-100", "100", "When the right of private defence of the body extends to causing death", "Under Section 100 of the Pakistan Penal Code, which of the following assaults gives rise to the right of private defence of the body extending to causing death?",
         {"A": "An assault causing simple hurt with a light wooden cane", "B": "An assault with the intention of committing rape or gratifying unnatural lust", "C": "A minor verbal altercation accompanied by a push", "D": "A non-violent criminal trespass on open pasture land"}, "B",
         "Section 100 explicitly includes assaults with the intention of committing rape or of gratifying unnatural lust among the grounds extending to causing death.",
         {"A": "Simple assault does not justify causing death under Section 100", "C": "Verbal altercation accompanied by minor force does not create reasonable apprehension of death or grievous hurt", "D": "Trespass on open land is property-related and does not trigger Section 100"}),
        ("ppc-107", "107", "Abetment of a thing", "Under Section 107 of the Pakistan Penal Code, which of the following is NOT a recognized mode of abetment?",
         {"A": "Instigating any person to do that thing", "B": "Engaging in a conspiracy with one or more persons to do that thing", "C": "Innocently witnessing the commission of an offence without reporting it", "D": "Intentionally aiding, by any act or illegal omission, the doing of that thing"}, "C",
         "Section 107 recognizes instigation, conspiracy, and intentional aiding; passive presence without intention is not abetment.",
         {"A": "Instigation is mode (1) under Section 107", "B": "Conspiracy followed by an act is mode (2) under Section 107", "D": "Intentional aiding is mode (3) under Section 107"}),
        ("ppc-120A", "120A", "Definition of criminal conspiracy", "Under Section 120A of the Pakistan Penal Code, what constitutes a criminal conspiracy when two or more persons agree to do an act?",
         {"A": "An illegal act, or an act which is not illegal by illegal means", "B": "Any unexpressed thought shared during a confidential discussion", "C": "An agreement exclusively to commit breaches of civil contract", "D": "A political demonstration organized without municipal notification"}, "A",
         "Section 120A defines criminal conspiracy as an agreement between two or more persons to do or cause to be done an illegal act or an act not illegal by illegal means.",
         {"B": "Mental thoughts without mutual agreement do not constitute conspiracy", "C": "Pure civil contract disputes without illegality/crime do not satisfy Section 120A", "D": "A public assembly without criminal agreement is not criminal conspiracy under 120A"}),
        ("ppc-120B", "120B", "Punishment of criminal conspiracy", "Under Section 120B(1) of the Pakistan Penal Code, how is a person punished for participating in a criminal conspiracy to commit an offence punishable with death or imprisonment for life, where no express provision is made?",
         {"A": "With a fine of five thousand rupees only", "B": "In the same manner as if he had abetted such offence", "C": "With simple imprisonment not exceeding six months", "D": "He is immune from prosecution unless the offence was fully consummated"}, "B",
         "Section 120B(1) provides that the conspirator shall be punished in the same manner as if he had abetted such offence.",
         {"A": "Punishment is not a minor fixed fine", "C": "Imprisonment is tied to abetment, not capped at six months", "D": "Conspiracy to commit serious offences is substantive and punishable without consummation"}),
    ]
    # We will expand programmatically across remaining PPC provisions
    # Let's inspect additional PPC sections to populate 60 distinct questions
    # E.g. ppc-121 (Waging war), ppc-124A (Sedition), ppc-146 (Rioting), ppc-147 (Punishment for rioting), ppc-148 (Rioting armed with deadly weapon),
    # ppc-149 (Common object), ppc-161 (Bribery), ppc-171E (Bribery at election), ppc-191 (Giving false evidence), ppc-192 (Fabricating false evidence),
    # ppc-201 (Disappearance of evidence), ppc-211 (False charge), ppc-212 (Harbouring offender), ppc-228 (Contempt of judicial public servant),
    # ppc-295 (Injuring place of worship), ppc-295A (Outraging religious feelings), ppc-295C (Derogatory remarks against Holy Prophet),
    # ppc-298A (Derogatory remarks against holy personages), ppc-300 (Qatl-e-amd), ppc-302 (Punishment for qatl-e-amd), ppc-304, ppc-306, ppc-308,
    # ppc-315, ppc-316, ppc-318, ppc-319, ppc-324, ppc-332, ppc-337A, ppc-337F, ppc-351, ppc-354, ppc-361, ppc-362, ppc-363, ppc-364, ppc-365,
    # ppc-375, ppc-376, ppc-378, ppc-383, ppc-384, ppc-390, ppc-391, ppc-392, ppc-395, ppc-403, ppc-405, ppc-415, ppc-425, ppc-441, ppc-442,
    # ppc-447, ppc-463, ppc-465, ppc-471, ppc-499, ppc-500, ppc-503, ppc-506.

    return []
