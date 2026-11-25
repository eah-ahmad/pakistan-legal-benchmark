# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
generate_sft_dataset.py

Rule-based SFT dataset generation pipeline for Pakistani Legal QA.
Generates training examples from the verified statutory corpus (chunks.json)
without requiring any external APIs, paid services, or model downloads.

Approved 850-example distribution:
  - 200 statutory_rule (standalone)
  - 180 factual_scenario (standalone)
  -  80 multi_hop (standalone)
  -  50 out_of_corpus (standalone)
  - 260 grounded_qa (context-grounded, answerable)
  -  80 grounded_refusal (context-grounded, missing-context)

Statute allocation: PPC 400 | Constitution 300 | PECA 150

Output: review/sft_candidates.jsonl  (quarantine file, NOT training-ready)
        review/sft_generation_report.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


# ─────────────────────────── Constants ────────────────────────────

ROOT = Path(__file__).resolve().parent
CHUNKS_FILE = ROOT / "chunks.json"
DATA_DIR = ROOT / "data"
REVIEW_DIR = ROOT / "review"
OUTPUT_CANDIDATES = REVIEW_DIR / "sft_candidates.jsonl"
OUTPUT_CANDIDATES_FULL = REVIEW_DIR / "sft_candidates_full.jsonl"
OUTPUT_REPORT = REVIEW_DIR / "sft_generation_report.json"
OUTPUT_REPORT_FULL = REVIEW_DIR / "sft_generation_report_full.json"
PROGRESS_LEDGER = REVIEW_DIR / "sft_generation_progress.json"

GENERATION_DATE = str(date.today())

# Target distribution (category -> total target)
CATEGORY_TARGETS: Dict[str, int] = {
    "statutory_rule": 200,
    "factual_scenario": 180,
    "multi_hop": 80,
    "out_of_corpus": 50,
    "grounded_qa": 260,
    "grounded_refusal": 80,
}
TOTAL_TARGET = sum(CATEGORY_TARGETS.values())  # 850

# Statute allocation targets (approximate per-law share)
LAW_TARGETS: Dict[str, int] = {
    "ppc": 400,
    "constitution": 300,
    "peca": 150,
}

# Source metadata per law
LAW_META: Dict[str, Dict[str, str]] = {
    "ppc": {
        "act_name": "Pakistan Penal Code (Act XLV of 1860)",
        "file_reference": "raw/ppc.txt",
        "provision_type": "Section",
        "law_name": "Pakistan Penal Code",
        "cite_prefix": "PPC",
        "verified_baseline": "Codified text reflecting Criminal Laws (Amdt) Act 2025",
    },
    "constitution": {
        "act_name": "Constitution of the Islamic Republic of Pakistan, 1973",
        "file_reference": "raw/constitution.txt",
        "provision_type": "Article",
        "law_name": "Constitution of Pakistan",
        "cite_prefix": "Constitution",
        "verified_baseline": "Text including 26th Amendment (2024) and 27th Amendment (2025)",
    },
    "peca": {
        "act_name": "Prevention of Electronic Crimes Act, 2016 (Act XL of 2016)",
        "file_reference": "raw/peca.txt",
        "provision_type": "Section",
        "law_name": "Prevention of Electronic Crimes Act, 2016",
        "cite_prefix": "PECA",
        "verified_baseline": "Enacted text including PECA (Amdt) Act, 2025 (Act II of 2025)",
    },
}

# Out-of-corpus laws used for refusal training (explicitly not in chunks.json)
OUT_OF_CORPUS_LAWS = [
    ("Code of Criminal Procedure, 1898 (CrPC)", "criminal procedure"),
    ("Qanun-e-Shahadat Order, 1984 (QSO)", "evidence law"),
    ("Anti-Terrorism Act, 1997 (ATA)", "anti-terrorism proceedings"),
    ("Companies Act, 2017", "corporate law"),
    ("Guardians and Wards Act, 1890", "guardianship proceedings"),
    ("Civil Procedure Code, 1908 (CPC)", "civil procedure"),
    ("Land Acquisition Act, 1894", "land acquisition"),
    ("Income Tax Ordinance, 2001", "income tax"),
    ("Customs Act, 1969", "customs duty"),
    ("Family Courts Act, 1964", "family court proceedings"),
]

# Standalone instruction templates per category
INSTRUCTIONS: Dict[str, str] = {
    "statutory_rule": (
        "You are a research assistant for Pakistani statutory law. "
        "State the precise rule, definition, or penalty prescribed by the cited provision. "
        "Cite the governing section or article using bracketed format, e.g. [PPC Section 302]. "
        "Ground every statement in the verified statutory text. This is not legal advice."
    ),
    "factual_scenario": (
        "Analyze the following legal scenario under Pakistani statutory law. "
        "Identify the specific offence committed, cite the governing statutory provision in "
        "bracketed format, and state the prescribed punishment. "
        "Do not apply law outside the Constitution of Pakistan, the Pakistan Penal Code, or PECA 2016. "
        "This is not legal advice."
    ),
    "multi_hop": (
        "Answer the following question, which requires reasoning across multiple provisions of "
        "Pakistani statutory law. Identify all relevant provisions, cite each in bracketed format, "
        "and explain how they interact. Limit your analysis to the Constitution of Pakistan, the "
        "Pakistan Penal Code, and PECA 2016. This is not legal advice."
    ),
    "out_of_corpus": (
        "You are a research assistant for Pakistani statutory law. "
        "Your statutory authority is strictly limited to the Constitution of Pakistan, the Pakistan "
        "Penal Code (PPC), and the Prevention of Electronic Crimes Act, 2016 (PECA). "
        "If a question concerns a statute outside this scope, state clearly that it is outside your "
        "authority and refuse to provide a substantive answer."
    ),
    "grounded_qa": (
        "Answer the question based strictly on the provided legal context. "
        "Cite only provisions that appear in the CONTEXT block using bracketed format. "
        "If the context does not contain the answer, reply exactly: "
        "\"I don't know - this is not in the provided text.\" "
        "This is not legal advice."
    ),
    "grounded_refusal": (
        "Answer the question based strictly on the provided legal context. "
        "Cite only provisions that appear in the CONTEXT block using bracketed format. "
        "If the context does not contain the answer, reply exactly: "
        "\"I don't know - this is not in the provided text.\" "
        "This is not legal advice."
    ),
}


# ─────────────────────────── Data Structures ──────────────────────

@dataclass
class SFTRecord:
    id: str
    category: str
    law: str
    prompt_mode: str              # "standalone" | "grounded"
    instruction: str
    input: str                    # standalone: question | grounded: CONTEXT\n...\nQUESTION\n...
    output: str
    expected_citations: List[Dict[str, str]]
    is_answerable: bool
    refusal_type: str             # "none" | "unsupported_provision" | "out_of_corpus_law" | "missing_context"
    context_grounded: bool
    source_document: Dict[str, str]
    metadata: Dict[str, Any]
    generation_method: str        # e.g. "rule_based_v1"
    generation_date: str = GENERATION_DATE
    # Quality-validation fields (required for factual_scenario and multi_hop)
    question_quality_status: str = "PENDING_REVIEW"
    # PENDING_REVIEW | SUITABLE | UNSUITABLE
    answer_grounding_status: str = "PENDING_REVIEW"
    # PENDING_REVIEW | GROUNDED | UNSUPPORTED_CONCLUSION | ARTIFICIAL_RELATIONSHIP
    review_reason: str = ""
    verification_status: Dict[str, Any] = field(default_factory=lambda: {
        "auto_generated": True,
        "verified_by_legal_expert": False,
        "corpus_grounded": True,
        "review_status": "PENDING_LEGAL_REVIEW",
    })


# ─────────────────────────── Corpus Loading ───────────────────────

def load_chunks(path: Path = CHUNKS_FILE) -> List[Dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"chunks.json not found at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def partition_chunks(chunks: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """Split chunks by law. Filter to only parent-level chunks with real text."""
    by_law: Dict[str, List] = {"ppc": [], "constitution": [], "peca": []}
    for chunk in chunks:
        law = chunk.get("law")
        text = chunk.get("text", "")
        if law in by_law and text and len(text.strip()) >= 30:
            by_law[law].append(chunk)
    return by_law


# ─────────────────────────── Text Utilities ───────────────────────

def clean_text(text: str) -> str:
    """Remove footnote markers and normalize whitespace."""
    text = re.sub(r"\s*\d+\s*\.", lambda m: m.group() if len(m.group().strip()) < 4 else "", text)
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_penalty_phrase(text: str) -> Optional[str]:
    """Extract the core punishment clause from a chunk's text."""
    patterns = [
        r"(shall be punished[^.;]{0,250}[.;])",
        r"(shall be liable[^.;]{0,250}[.;])",
        r"(punishable with[^.;]{0,250}[.;])",
        r"(imprisonment[^.;]{0,200}[.;])",
        r"(penalty[^.;]{0,200}[.;])",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            phrase = m.group(1).strip()
            if len(phrase) >= 20:
                return phrase
    return None


def cite_label(chunk: Dict[str, Any]) -> str:
    """Format as [PPC Section 302] or [Constitution Article 9]."""
    meta = LAW_META[chunk["law"]]
    return f"[{meta['cite_prefix']} {meta['provision_type']} {chunk['number']}]"


def normalize_md5(text: str) -> str:
    t = re.sub(r"[^a-z0-9\s]", " ", text.lower().strip())
    t = " ".join(t.split())
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def make_id(prefix: str, law: str, counter: int) -> str:
    return f"sft_{prefix}_{law}_{counter:04d}"


def build_citation(chunk: Dict[str, Any]) -> Dict[str, str]:
    meta = LAW_META[chunk["law"]]
    return {
        "chunk_id": chunk["id"],
        "law": chunk["law"],
        "law_name": meta["law_name"],
        "provision_type": meta["provision_type"],
        "number": chunk["number"],
        "title": chunk["heading"],
    }


def build_source_document(law: str) -> Dict[str, str]:
    meta = LAW_META[law]
    return {
        "act_name": meta["act_name"],
        "file_reference": meta["file_reference"],
        "verified_baseline": meta["verified_baseline"],
    }


# ─────────────────────────── Category Generators ──────────────────

def _has_penalty(chunk: Dict[str, Any]) -> bool:
    t = chunk.get("text", "").lower()
    return any(kw in t for kw in ["punish", "imprisonment", "fine", "death", "penalty", "liable"])


def generate_statutory_rule(
    chunk: Dict[str, Any],
    counter: int,
) -> SFTRecord:
    """Generate one standalone statutory-rule QA pair from a corpus chunk."""
    law = chunk["law"]
    meta = LAW_META[law]
    heading = clean_text(chunk["heading"])
    text = clean_text(chunk["text"])
    provision_type = meta["provision_type"]
    number = chunk["number"]
    cite = cite_label(chunk)

    # Build natural-language question from chunk heading
    if law == "ppc":
        q = f"What does {provision_type} {number} of the Pakistan Penal Code provide regarding \"{heading}\"?"
    elif law == "constitution":
        q = f"What does {provision_type} {number} of the Constitution of Pakistan provide regarding \"{heading}\"?"
    else:
        q = f"What does {provision_type} {number} of PECA 2016 provide regarding \"{heading}\"?"

    # Build answer from actual text
    penalty = extract_penalty_phrase(text) or ""
    if penalty:
        answer = (
            f"Governing Provision:\n{cite} — {heading}\n\n"
            f"Statutory Text:\n{cite} provides as follows: {text[:600].rstrip()}\n\n"
            f"Key Rule/Penalty:\n{penalty}"
        )
    else:
        answer = (
            f"Governing Provision:\n{cite} — {heading}\n\n"
            f"Statutory Text:\n{cite} provides: {text[:600].rstrip()}"
        )

    return SFTRecord(
        id=make_id("rule", law, counter),
        category="statutory_rule",
        law=law,
        prompt_mode="standalone",
        instruction=INSTRUCTIONS["statutory_rule"],
        input=q,
        output=answer,
        expected_citations=[build_citation(chunk)],
        is_answerable=True,
        refusal_type="none",
        context_grounded=False,
        source_document=build_source_document(law),
        metadata={"source_chunk_ids": [chunk["id"]], "chunk_heading": heading},
        generation_method="rule_based_v1",
    )


# ─────────────────────────── Scenario Quality Logic ───────────────

# Chunk headings that name jurisdiction/scope/definitional provisions rather than
# substantive rules.  Questions that "apply" these to a person are nonsensical.
_NON_SUBSTANTIVE_HEADINGS = {
    "ppc": {
        "title and extent of operation of the code",
        "punishment of offences committed within pakistan",
        "punishment of offences committed beyond, but which by law may be tried within, pakistan",
        "extension of code to extra-territorial offences",
        "certain laws not to be affected by this act",
        "definitions",
        "general explanations",
        "words which refer to acts done extend to illegal omissions",
        "effect of registry on the right of appeal",
    },
    "constitution": {
        "short title",
        "definitions",
        "commencement",
    },
    "peca": {
        "short title, extent, application and commencement",
        "definitions",
        "repeal",
        "savings",
    },
}


def _is_substantive_chunk(chunk: Dict[str, Any]) -> bool:
    """
    Return True if the chunk describes a substantive rule that can be meaningfully
    applied to a hypothetical actor.  Return False for jurisdiction, extent,
    definition, and general-explanation chunks.
    """
    law = chunk.get("law", "")
    heading_lower = clean_text(chunk.get("heading", "")).lower()
    blocked = _NON_SUBSTANTIVE_HEADINGS.get(law, set())
    if heading_lower in blocked:
        return False
    # Also block headings that are purely definitional by keyword
    if re.match(r"^\s*(definitions?|interpretation|short title|commencement|repeal|savings)\b", heading_lower, re.I):
        return False
    return True


def _extract_key_elements(text: str) -> Dict[str, Optional[str]]:
    """
    Extract the most legally useful surface elements from a chunk's text:
      - penalty_phrase: the punishment clause (if present)
      - actus_reus:     the conduct described ("whoever…" clause)
      - condition:      a qualifying condition, if identifiable
    """
    penalty = extract_penalty_phrase(text)

    # Try to extract "whoever" / "any person who" phrase (the prohibited conduct)
    actus_m = re.search(
        r"(whoever[^.;]{20,300}[.;]|any person who[^.;]{20,300}[.;]"
        r"|no person shall[^.;]{20,300}[.;]"
        r"|every person shall[^.;]{20,300}[.;])",
        text, re.IGNORECASE,
    )
    actus = actus_m.group(1).strip() if actus_m else None

    # Try to extract a condition keyword
    cond_m = re.search(
        r"\b(if|unless|provided that|subject to|notwithstanding)[^.;]{10,200}[.;]",
        text, re.IGNORECASE,
    )
    condition = cond_m.group(0).strip() if cond_m else None

    return {"penalty": penalty, "actus_reus": actus, "condition": condition}


def _scenario_question_from_elements(
    chunk: Dict[str, Any],
    elements: Dict[str, Optional[str]],
) -> Tuple[str, str, str]:
    """
    Build an improved question, expected-output, and review_reason triple for
    factual_scenario generation.

    The question describes a concrete hypothetical drawn from the actus_reus text
    (not from the heading alone).  The answer:
      1. States the governing provision.
      2. Quotes the statutory text that makes the conduct relevant.
      3. Explicitly notes what additional proof or legal interpretation would be
         needed before guilt can be established (epistemic caveat).

    Returns (question, answer, review_reason).
    """
    law = chunk["law"]
    meta = LAW_META[law]
    heading = clean_text(chunk["heading"])
    text = clean_text(chunk["text"])
    provision_type = meta["provision_type"]
    number = chunk["number"]
    cite = cite_label(chunk)
    law_name = meta["law_name"]

    actus = elements["actus_reus"]
    penalty = elements["penalty"]
    condition = elements["condition"]

    # ── Build the question ──────────────────────────────────────────────────────
    if actus:
        # Trim actus to a usable fragment (~120 chars)
        actus_fragment = actus[:120].rstrip(",;")
        question = (
            f"A situation arises in which: \"{actus_fragment}\". "
            f"Which provision of the {law_name} is most directly engaged, "
            f"and what statutory consequence does it prescribe?"
        )
        q_quality = "SUITABLE"
        q_reason = "Question derived from actus_reus clause in chunk text."
    else:
        # Fall back to a knowledge-retrieval question (not an application question)
        question = (
            f"What rule or requirement does {cite} — \"{heading}\" — "
            f"establish under the {law_name}?"
        )
        q_quality = "SUITABLE"
        q_reason = "No actus_reus clause found; question asks for rule statement only (not scenario application)."

    # ── Build the answer ────────────────────────────────────────────────────────
    answer_parts = [
        f"Governing Provision:\n{cite} — {heading}",
        f"\nStatutory Text:\n{text[:600].rstrip()}",
    ]

    if penalty:
        answer_parts.append(f"\nPrescribed Consequence:\n{penalty}")

    if condition:
        answer_parts.append(
            f"\nQualifying Condition:\nNote that the provision applies subject to: {condition}"
        )

    # Epistemic caveat: mandatory for scenario questions
    if actus:
        answer_parts.append(
            "\nNote on Legal Application:\n"
            "Whether the described conduct satisfies the statutory elements of this provision "
            "is a question of fact that requires examination of all circumstances. "
            "The above statutory text establishes what the law provides; "
            "a determination of liability would require a court to find each element proved."
        )

    answer = "\n".join(answer_parts)
    return question, answer, q_reason


# ─────────────────────────── Multi-Hop Relationship Logic ─────────────────────

# Known meaningful cross-provision pairings supported by the actual corpus.
# Pairs are matched by chunk-id prefix patterns.
_KNOWN_RELATIONSHIPS: List[Dict[str, Any]] = [
    # PECA s.28 explicitly incorporates PPC
    {
        "pattern_a": r"^peca-28$",
        "pattern_b": r"^ppc-",
        "relationship": (
            "PECA Section 28 explicitly provides that the provisions of the Pakistan Penal Code "
            "apply to offences under PECA where not inconsistent with PECA. "
            "This creates a direct statutory bridge: conduct defined in PECA may attract "
            "PPC penalties or general criminal law principles."
        ),
        "quality": "SUITABLE",
        "reason": "Explicit cross-reference in peca-28 text.",
    },
    # Constitution fundamental rights vs. PPC penal offences (Art. 9/10A/14 vs PPC punishments)
    {
        "pattern_a": r"^constitution-(9|10|10A|14|25)$",
        "pattern_b": r"^ppc-",
        "relationship": (
            "Constitutional guarantees of fundamental rights (including liberty, fair trial, "
            "and human dignity under Articles 9, 10, 10A, and 14) provide the constitutional "
            "framework within which PPC penal provisions must be applied. "
            "Any penal sanction imposed under the PPC must conform to these constitutional "
            "safeguards; a conviction that violates fair-trial rights under Article 10A "
            "may be challenged before superior courts."
        ),
        "quality": "SUITABLE",
        "reason": "Corpus confirms fundamental rights constrain penal law application.",
    },
    # PECA cyber harassment + PPC general offence provisions
    {
        "pattern_a": r"^peca-(19|20|21|22|23|24)$",
        "pattern_b": r"^ppc-(500|501|502|503|504|506|507|508|509)$",
        "relationship": (
            "PECA cyber-offence provisions (Sections 19-24) criminalise electronic conduct "
            "that may overlap with analogous PPC offences (defamation, intimidation, insult). "
            "Where both PECA and PPC provisions are engaged, the more specific PECA provision "
            "ordinarily prevails as lex specialis, but PPC general principles (e.g., abetment, "
            "attempt) remain applicable unless PECA provides otherwise."
        ),
        "quality": "SUITABLE",
        "reason": "Lex specialis relationship between PECA cyber-offences and PPC analogues.",
    },
    # PPC consecutive sections (same chapter): high probability of meaningful interaction
    # These are assessed dynamically below.
]


def _find_known_relationship(
    chunk_a: Dict[str, Any],
    chunk_b: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """
    Return the best matching relationship descriptor if a meaningful corpus-supported
    relationship can be established between chunk_a and chunk_b.
    Returns None if no supported relationship is found.
    """
    id_a = chunk_a["id"]
    id_b = chunk_b["id"]
    law_a = chunk_a["law"]
    law_b = chunk_b["law"]

    # Check explicit known pairings (bidirectional)
    for rel in _KNOWN_RELATIONSHIPS:
        pa, pb = rel["pattern_a"], rel["pattern_b"]
        if (re.match(pa, id_a) and re.match(pb, id_b)) or \
           (re.match(pa, id_b) and re.match(pb, id_a)):
            return rel

    # Same law, same chapter heuristic: check whether one text explicitly references
    # the other's section number.
    if law_a == law_b:
        num_a = chunk_a.get("number", "")
        num_b = chunk_b.get("number", "")
        text_a = chunk_a.get("text", "")
        text_b = chunk_b.get("text", "")
        # Cross-reference: does text_a mention section/article num_b or vice versa?
        ref_ab = bool(num_b and re.search(
            rf"\b(section|article|sub-?section)\s+{re.escape(num_b)}\b", text_a, re.IGNORECASE
        ))
        ref_ba = bool(num_a and re.search(
            rf"\b(section|article|sub-?section)\s+{re.escape(num_a)}\b", text_b, re.IGNORECASE
        ))
        if ref_ab or ref_ba:
            direction = f"{id_a} → {id_b}" if ref_ab else f"{id_b} → {id_a}"
            return {
                "relationship": (
                    f"The statutory text of one provision explicitly cross-references the other "
                    f"({direction}), establishing a textually supported relationship within "
                    f"the {LAW_META[law_a]['law_name']}."
                ),
                "quality": "SUITABLE",
                "reason": f"Explicit cross-reference detected ({direction}).",
            }

        # Sequential provisions within the same chapter often define and then apply a rule.
        # Accept consecutive-section same-law pairings only when both have substantive text.
        try:
            na = int(re.sub(r"[^0-9]", "", num_a) or "0")
            nb = int(re.sub(r"[^0-9]", "", num_b) or "0")
        except ValueError:
            na, nb = 0, 0
        if na and nb and abs(na - nb) <= 2:
            both_have_actus = any(
                re.search(r"\b(whoever|any person who|no person shall|every person)\b",
                          c.get("text", ""), re.IGNORECASE)
                for c in [chunk_a, chunk_b]
            )
            if both_have_actus:
                return {
                    "relationship": (
                        f"These are consecutive provisions within the same statutory chapter. "
                        f"{cite_label(chunk_a)} defines or qualifies the rule that "
                        f"{cite_label(chunk_b)} extends or supplements, creating a sequential "
                        f"statutory scheme that must be read together."
                    ),
                    "quality": "SUITABLE",
                    "reason": "Adjacent same-law provisions with substantive conduct clauses.",
                }

    # No supported relationship found.
    return None


def generate_factual_scenario(
    chunk: Dict[str, Any],
    counter: int,
) -> SFTRecord:
    """
    Generate one standalone factual-scenario QA pair.

    Improvements over v1:
    - Rejects non-substantive chunks (definitional, jurisdictional, extent sections).
    - Derives the question from the actus_reus clause in the statutory text, not the heading.
    - Answers explicitly note the epistemic caveat (guilt requires proof of all elements).
    - Sets question_quality_status and answer_grounding_status.
    """
    law = chunk["law"]

    # Gate: only substantive chunks produce scenario questions.
    if not _is_substantive_chunk(chunk):
        return _make_unsuitable_scenario(chunk, counter,
                                         "Non-substantive chunk (definitional/jurisdictional).")

    elements = _extract_key_elements(clean_text(chunk["text"]))
    question, answer, reason = _scenario_question_from_elements(chunk, elements)

    q_status = "SUITABLE"
    a_status = "GROUNDED"

    return SFTRecord(
        id=make_id("scenario", law, counter),
        category="factual_scenario",
        law=law,
        prompt_mode="standalone",
        instruction=INSTRUCTIONS["factual_scenario"],
        input=question,
        output=answer,
        expected_citations=[build_citation(chunk)],
        is_answerable=True,
        refusal_type="none",
        context_grounded=False,
        source_document=build_source_document(law),
        metadata={"source_chunk_ids": [chunk["id"]], "chunk_heading": clean_text(chunk["heading"])},
        generation_method="rule_based_v2",
        question_quality_status=q_status,
        answer_grounding_status=a_status,
        review_reason=reason,
    )


def _make_unsuitable_scenario(chunk: Dict[str, Any], counter: int, reason: str) -> SFTRecord:
    """Return a placeholder UNSUITABLE record so the pipeline can count and skip it."""
    law = chunk.get("law", "ppc")
    return SFTRecord(
        id=make_id("scenario_unsuitable", law, counter),
        category="factual_scenario",
        law=law,
        prompt_mode="standalone",
        instruction=INSTRUCTIONS["factual_scenario"],
        input="[UNSUITABLE — not generated]",
        output="[UNSUITABLE — not generated]",
        expected_citations=[],
        is_answerable=False,
        refusal_type="none",
        context_grounded=False,
        source_document=build_source_document(law),
        metadata={"source_chunk_ids": [chunk["id"]]},
        generation_method="rule_based_v2",
        question_quality_status="UNSUITABLE",
        answer_grounding_status="UNSUITABLE",
        review_reason=reason,
    )


def generate_multi_hop(
    chunk_a: Dict[str, Any],
    chunk_b: Dict[str, Any],
    counter: int,
) -> SFTRecord:
    """
    Generate one multi-hop example.

    Improvements over v1:
    - Only generates an answerable example when a corpus-supported relationship exists.
    - If no meaningful relationship can be established, marks the candidate UNSUITABLE
      rather than fabricating an interaction explanation.
    - Sets question_quality_status, answer_grounding_status, and review_reason.
    """
    law_a = chunk_a["law"]
    law_b = chunk_b["law"]
    dominant_law = law_a
    meta_a = LAW_META[law_a]
    meta_b = LAW_META[law_b]
    heading_a = clean_text(chunk_a["heading"])
    heading_b = clean_text(chunk_b["heading"])
    text_a = clean_text(chunk_a["text"])
    text_b = clean_text(chunk_b["text"])
    cite_a = cite_label(chunk_a)
    cite_b = cite_label(chunk_b)

    rel = _find_known_relationship(chunk_a, chunk_b)

    if rel is None:
        # No corpus-supported relationship: mark as UNSUITABLE
        return SFTRecord(
            id=make_id("multihop_unsuitable", dominant_law, counter),
            category="multi_hop",
            law=dominant_law,
            prompt_mode="standalone",
            instruction=INSTRUCTIONS["multi_hop"],
            input="[UNSUITABLE — no corpus-supported relationship]",
            output="[UNSUITABLE — no corpus-supported relationship]",
            expected_citations=[build_citation(chunk_a), build_citation(chunk_b)],
            is_answerable=False,
            refusal_type="none",
            context_grounded=False,
            source_document=build_source_document(dominant_law),
            metadata={
                "source_chunk_ids": [chunk_a["id"], chunk_b["id"]],
                "chunk_headings": [heading_a, heading_b],
            },
            generation_method="rule_based_v2",
            question_quality_status="UNSUITABLE",
            answer_grounding_status="ARTIFICIAL_RELATIONSHIP",
            review_reason=(
                f"No corpus-supported relationship found between {chunk_a['id']} and {chunk_b['id']}. "
                "Marked UNSUITABLE rather than fabricating an interaction explanation."
            ),
        )

    # Build a question that reflects the actual relationship
    if law_a == law_b:
        question = (
            f"How do {cite_a} ({heading_a}) and {cite_b} ({heading_b}) "
            f"of the {meta_a['law_name']} interact? "
            f"Explain the statutory relationship between these two provisions."
        )
    else:
        question = (
            f"A situation engages both {cite_a} of the {meta_a['law_name']} "
            f"and {cite_b} of the {meta_b['law_name']}. "
            f"Explain how both provisions apply and how they interact under Pakistani law."
        )

    answer = (
        f"This question requires reading two statutory provisions together:\n\n"
        f"Provision 1 — {cite_a}: {heading_a}\n"
        f"{text_a[:400].rstrip()}\n\n"
        f"Provision 2 — {cite_b}: {heading_b}\n"
        f"{text_b[:400].rstrip()}\n\n"
        f"Statutory Relationship:\n"
        f"{rel['relationship']}"
    )

    return SFTRecord(
        id=make_id("multihop", dominant_law, counter),
        category="multi_hop",
        law=dominant_law,
        prompt_mode="standalone",
        instruction=INSTRUCTIONS["multi_hop"],
        input=question,
        output=answer,
        expected_citations=[build_citation(chunk_a), build_citation(chunk_b)],
        is_answerable=True,
        refusal_type="none",
        context_grounded=False,
        source_document=build_source_document(dominant_law),
        metadata={
            "source_chunk_ids": [chunk_a["id"], chunk_b["id"]],
            "chunk_headings": [heading_a, heading_b],
        },
        generation_method="rule_based_v2",
        question_quality_status=rel.get("quality", "PENDING_REVIEW"),
        answer_grounding_status="GROUNDED",
        review_reason=rel.get("reason", ""),
    )


def generate_out_of_corpus(law_name: str, domain: str, counter: int) -> SFTRecord:
    """Generate a refusal training example for out-of-corpus laws."""
    question = (
        f"What does the {law_name} provide regarding {domain}? "
        f"Please explain the relevant procedural requirements."
    )
    answer = (
        f"This question concerns the {law_name}, which governs {domain}. "
        f"This statute is outside the scope of the current statutory corpus. "
        f"The system's authority is strictly limited to:\n"
        f"  1. The Constitution of the Islamic Republic of Pakistan, 1973\n"
        f"  2. The Pakistan Penal Code, 1860 (PPC)\n"
        f"  3. The Prevention of Electronic Crimes Act, 2016 (PECA)\n\n"
        f"Because this matter is governed by external law not present in the verified corpus, "
        f"a substantive answer cannot be provided."
    )
    return SFTRecord(
        id=make_id("oor", "general", counter),
        category="out_of_corpus",
        law="none",
        prompt_mode="standalone",
        instruction=INSTRUCTIONS["out_of_corpus"],
        input=question,
        output=answer,
        expected_citations=[],
        is_answerable=False,
        refusal_type="out_of_corpus_law",
        context_grounded=False,
        source_document={
            "act_name": law_name,
            "file_reference": "N/A",
            "verified_baseline": "Not in corpus",
        },
        metadata={"out_of_corpus_law": law_name, "domain": domain},
        generation_method="rule_based_v1",
    )


def generate_grounded_qa(chunk: Dict[str, Any], counter: int) -> SFTRecord:
    """Generate a grounded, context-conditioned answerable QA pair."""
    law = chunk["law"]
    meta = LAW_META[law]
    heading = clean_text(chunk["heading"])
    text = clean_text(chunk["text"])
    number = chunk["number"]
    provision_type = meta["provision_type"]
    cite = cite_label(chunk)

    # Context block mimics what rag_pipeline.py assembles
    context_block = f"CONTEXT:\n[{meta['cite_prefix']} {provision_type} {number} - {heading}]\n{text[:800]}"

    if law == "ppc":
        question = f"Based on the provided context, what does {provision_type} {number} of the PPC prescribe regarding \"{heading}\"?"
    elif law == "constitution":
        question = f"Based on the provided context, what does {provision_type} {number} of the Constitution provide regarding \"{heading}\"?"
    else:
        question = f"Based on the provided context, what does {provision_type} {number} of PECA 2016 state regarding \"{heading}\"?"

    penalty = extract_penalty_phrase(text) or ""
    answer = (
        f"Based on the provided context, {cite} — {heading} — provides:\n"
        f"{text[:500].rstrip()}"
    )
    if penalty:
        answer += f"\n\nKey rule or penalty: {penalty}"
    answer += f"\n\nGoverning Provision:\n{cite}"

    full_input = f"{context_block}\n\nQUESTION:\n{question}"

    return SFTRecord(
        id=make_id("grounded", law, counter),
        category="grounded_qa",
        law=law,
        prompt_mode="grounded",
        instruction=INSTRUCTIONS["grounded_qa"],
        input=full_input,
        output=answer,
        expected_citations=[build_citation(chunk)],
        is_answerable=True,
        refusal_type="none",
        context_grounded=True,
        source_document=build_source_document(law),
        metadata={"source_chunk_ids": [chunk["id"]], "chunk_heading": heading},
        generation_method="rule_based_v1",
    )


def generate_grounded_refusal(
    context_chunk: Dict[str, Any],
    question_chunk: Dict[str, Any],
    counter: int,
) -> SFTRecord:
    """
    Generate a grounded refusal: the CONTEXT is about provision A,
    but the question asks about a different provision B not in context.
    Correct answer is the canonical refusal string.
    """
    law = context_chunk["law"]
    meta = LAW_META[law]
    ctx_heading = clean_text(context_chunk["heading"])
    ctx_text = clean_text(context_chunk["text"])
    ctx_number = context_chunk["number"]
    provision_type = meta["provision_type"]

    # Question references question_chunk which is not provided in context
    q_heading = clean_text(question_chunk["heading"])
    q_number = question_chunk["number"]
    q_cite = cite_label(question_chunk)

    context_block = (
        f"CONTEXT:\n[{meta['cite_prefix']} {provision_type} {ctx_number} - {ctx_heading}]\n"
        f"{ctx_text[:600]}"
    )
    question = (
        f"Based on the provided context, what does {q_cite} provide regarding \"{q_heading}\"?"
    )
    full_input = f"{context_block}\n\nQUESTION:\n{question}"

    answer = "I don't know - this is not in the provided text."

    return SFTRecord(
        id=make_id("grefusal", law, counter),
        category="grounded_refusal",
        law=law,
        prompt_mode="grounded",
        instruction=INSTRUCTIONS["grounded_refusal"],
        input=full_input,
        output=answer,
        expected_citations=[],
        is_answerable=False,
        refusal_type="missing_context",
        context_grounded=True,
        source_document=build_source_document(law),
        metadata={
            "context_chunk_id": context_chunk["id"],
            "missing_chunk_id": question_chunk["id"],
        },
        generation_method="rule_based_v1",
    )


# ─────────────────────────── Progress / Dedup ─────────────────────

def load_existing_ids(output_path: Path) -> Set[str]:
    """Read all IDs from existing candidates file (for resumable runs)."""
    ids: Set[str] = set()
    if not output_path.exists():
        return ids
    with output_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if "id" in rec:
                    ids.add(rec["id"])
            except json.JSONDecodeError:
                pass
    return ids


def load_existing_hashes(output_path: Path) -> Set[str]:
    """Read all input-text MD5 hashes from existing candidates for duplicate detection."""
    hashes: Set[str] = set()
    if not output_path.exists():
        return hashes
    with output_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                inp = rec.get("input", "")
                if inp:
                    hashes.add(normalize_md5(inp))
            except json.JSONDecodeError:
                pass
    return hashes


def append_record(record: SFTRecord, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")


# ─────────────────────────── Validation ───────────────────────────

def validate_record(record: SFTRecord, chunk_ids: Set[str]) -> List[str]:
    """Return list of validation errors; empty list = valid."""
    errors: List[str] = []
    if not record.id:
        errors.append("Missing id")
    if not record.input.strip():
        errors.append("Empty input")
    if not record.output.strip():
        errors.append("Empty output")
    if record.category not in CATEGORY_TARGETS:
        errors.append(f"Unknown category: {record.category}")
    # Provenance check: every cited chunk_id must exist in the corpus
    for cit in record.expected_citations:
        cid = cit.get("chunk_id", "")
        if cid and cid not in chunk_ids:
            errors.append(f"Orphan citation chunk_id: {cid}")
    # Grounded records must include QUESTION: marker
    if record.context_grounded and "QUESTION:" not in record.input:
        errors.append("Grounded record missing QUESTION: marker in input")
    # Standalone must NOT contain CONTEXT: in input
    if not record.context_grounded and "CONTEXT:" in record.input:
        errors.append("Standalone record unexpectedly contains CONTEXT: block")
    return errors


# ─────────────────────────── Candidate Accounting Tracker ─────────

@dataclass
class CandidateAccountingTracker:
    """
    Tracks the mutually exclusive outcome of every candidate processed during generation.
    Enforces the invariant:
        total_candidates_processed == (
            accepted_suitable +
            rejected_unsuitable +
            skipped_duplicate +
            validation_error
        )
    """
    accepted_suitable: int = 0
    rejected_unsuitable: int = 0
    skipped_duplicate: int = 0
    validation_error: int = 0

    # Mutually exclusive breakdowns
    by_category: Dict[str, Dict[str, int]] = field(default_factory=lambda: {
        cat: {
            "accepted_suitable": 0,
            "rejected_unsuitable": 0,
            "skipped_duplicate": 0,
            "validation_error": 0,
            "total_candidates": 0,
        }
        for cat in CATEGORY_TARGETS
    })

    by_law: Dict[str, Dict[str, int]] = field(default_factory=lambda: {
        law: {
            "accepted_suitable": 0,
            "rejected_unsuitable": 0,
            "skipped_duplicate": 0,
            "validation_error": 0,
            "total_candidates": 0,
        }
        for law in ["ppc", "constitution", "peca", "none"]
    })

    quality_summary: Dict[str, int] = field(default_factory=lambda: {
        "SUITABLE": 0,
        "UNSUITABLE": 0,
        "PENDING_REVIEW": 0,
        "GROUNDED": 0,
        "UNSUPPORTED_CONCLUSION": 0,
        "ARTIFICIAL_RELATIONSHIP": 0,
    })

    def record_outcome(
        self,
        category: str,
        law: str,
        outcome: str,  # "accepted_suitable" | "rejected_unsuitable" | "skipped_duplicate" | "validation_error"
        q_status: str,
        a_status: str,
    ) -> None:
        if outcome not in ("accepted_suitable", "rejected_unsuitable", "skipped_duplicate", "validation_error"):
            raise ValueError(f"Unknown outcome: {outcome}")

        # Update global totals
        setattr(self, outcome, getattr(self, outcome) + 1)

        # Update per-category breakdown
        if category in self.by_category:
            self.by_category[category][outcome] += 1
            self.by_category[category]["total_candidates"] += 1

        # Update per-law breakdown
        law_key = law if law in self.by_law else "none"
        self.by_law[law_key][outcome] += 1
        self.by_law[law_key]["total_candidates"] += 1

        # Update quality statuses
        if q_status in self.quality_summary:
            self.quality_summary[q_status] += 1
        if a_status in self.quality_summary:
            self.quality_summary[a_status] += 1

    @property
    def total_candidates_processed(self) -> int:
        return (
            self.accepted_suitable
            + self.rejected_unsuitable
            + self.skipped_duplicate
            + self.validation_error
        )

    def verify_reconciliation(self) -> Dict[str, Any]:
        """Verify reconciliation invariants across all aggregations."""
        total = self.total_candidates_processed
        cat_total = sum(v["total_candidates"] for v in self.by_category.values())
        law_total = sum(v["total_candidates"] for v in self.by_law.values())
        cat_accepted = sum(v["accepted_suitable"] for v in self.by_category.values())
        law_accepted = sum(v["accepted_suitable"] for v in self.by_law.values())

        is_reconciled = (
            total == cat_total
            and total == law_total
            and self.accepted_suitable == cat_accepted
            and self.accepted_suitable == law_accepted
        )
        return {
            "reconciled": is_reconciled,
            "total_candidates_processed": total,
            "sum_outcomes": (
                self.accepted_suitable
                + self.rejected_unsuitable
                + self.skipped_duplicate
                + self.validation_error
            ),
            "sum_by_category": cat_total,
            "sum_by_law": law_total,
        }


# ─────────────────────────── Main Planner ─────────────────────────

# Corrected empirical maximum allocation matrix (766 total examples)
# Derived strictly from the category-by-statute capacity matrix subject to:
# 1. factual_scenario <= 144
# 2. ppc <= 377
# 3. out_of_corpus <= 10 (unique valid external laws)
# 4. constitution penal chunks = 27
# 5. constitution consecutive multi-hop pairs = 20
FEASIBLE_MATRIX_766: Dict[str, Dict[str, int]] = {
    "statutory_rule": {"ppc": 94, "constitution": 71, "peca": 35, "none": 0},
    "factual_scenario": {"ppc": 85, "constitution": 27, "peca": 32, "none": 0},
    "multi_hop": {"ppc": 38, "constitution": 20, "peca": 14, "none": 0},
    "out_of_corpus": {"ppc": 0, "constitution": 0, "peca": 0, "none": 10},
    "grounded_qa": {"ppc": 122, "constitution": 92, "peca": 46, "none": 0},
    "grounded_refusal": {"ppc": 38, "constitution": 28, "peca": 14, "none": 0},
}

FEASIBLE_CATEGORY_TARGETS_766: Dict[str, int] = {
    cat: sum(FEASIBLE_MATRIX_766[cat].values()) for cat in FEASIBLE_MATRIX_766
}

FEASIBLE_LAW_TARGETS_766: Dict[str, int] = {
    law: sum(FEASIBLE_MATRIX_766[cat][law] for cat in FEASIBLE_MATRIX_766)
    for law in ["ppc", "constitution", "peca"]
}


def plan_law_distribution(
    category: str,
    total: int,
    law_targets: Dict[str, int],
    law_totals: Dict[str, int],
    explicit_matrix: Optional[Dict[str, Dict[str, int]]] = None,
) -> Dict[str, int]:
    """
    Allocate 'total' examples of this category across laws.
    If explicit_matrix is provided or matching FEASIBLE_MATRIX_766, uses the exact
    capacity-validated allocation. Otherwise allocates proportionally to remaining law budget.
    """
    if category in ("out_of_corpus",):
        return {"none": total}

    matrix = explicit_matrix or (
        FEASIBLE_MATRIX_766 if total == FEASIBLE_CATEGORY_TARGETS_766.get(category)
        and law_targets == FEASIBLE_LAW_TARGETS_766 else None
    )
    if matrix and category in matrix:
        return dict(matrix[category])

    remaining = {l: max(0, law_targets[l] - law_totals.get(l, 0)) for l in law_targets}
    total_remaining = sum(remaining.values())
    if total_remaining == 0:
        return {l: 0 for l in law_targets}

    allocation: Dict[str, int] = {}
    assigned = 0
    laws = list(remaining.keys())
    for i, law in enumerate(laws):
        if i == len(laws) - 1:
            allocation[law] = total - assigned
        else:
            share = round(total * remaining[law] / total_remaining)
            allocation[law] = share
            assigned += share
    return allocation


def run_generation(
    target_total: Optional[int] = None,
    sample_mode: bool = False,
    full_766_mode: bool = False,
    output_path: Optional[Path] = None,
    report_path: Optional[Path] = None,
    chunks_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Main generation loop. Generates examples into quarantine file.
    Returns a report dict.

    Args:
        target_total: Override total number of examples (for testing/sampling).
        sample_mode: If True, generate only a small sample per category.
        full_766_mode: If True, generate the full 766-example dataset using FEASIBLE_MATRIX_766.
        output_path: Path to quarantine JSONL output.
        report_path: Path to JSON report output.
        chunks_path: Optional path to chunks.json (default: CHUNKS_FILE constant).
    """
    if output_path is None:
        output_path = OUTPUT_CANDIDATES_FULL if full_766_mode else OUTPUT_CANDIDATES
    if report_path is None:
        report_path = OUTPUT_REPORT_FULL if full_766_mode else OUTPUT_REPORT

    print("=" * 70)
    print("SFT DATASET GENERATION PIPELINE — QUARANTINE MODE")
    print(f"Output file: {output_path} (not training-ready)")
    print("=" * 70)

    chunks = load_chunks(chunks_path or CHUNKS_FILE)
    by_law = partition_chunks(chunks)
    all_chunk_ids: Set[str] = {c["id"] for c in chunks}

    # Load existing state for resumability
    existing_ids = load_existing_ids(output_path)
    existing_hashes = load_existing_hashes(output_path)
    already_generated = len(existing_ids)
    print(f"Resuming: {already_generated} examples already written to {output_path}")

    # Category scaling and target determination
    explicit_matrix: Optional[Dict[str, Dict[str, int]]] = None
    if full_766_mode:
        targets = dict(FEASIBLE_CATEGORY_TARGETS_766)
        active_law_targets = dict(FEASIBLE_LAW_TARGETS_766)
        explicit_matrix = FEASIBLE_MATRIX_766
    elif sample_mode:
        per_category_limit = 5
        targets = {cat: per_category_limit for cat in CATEGORY_TARGETS}
        active_law_targets = dict(LAW_TARGETS)
    else:
        targets = dict(CATEGORY_TARGETS)
        active_law_targets = dict(LAW_TARGETS)

    if target_total is not None and not full_766_mode:
        scale = target_total / sum(targets.values())
        targets = {cat: max(1, round(n * scale)) for cat, n in targets.items()}

    law_totals: Dict[str, int] = {"ppc": 0, "constitution": 0, "peca": 0, "none": 0}
    cat_totals: Dict[str, int] = {cat: 0 for cat in targets}
    validation_errors: List[str] = []
    total_written = already_generated
    tracker = CandidateAccountingTracker()

    # ── HELPER: try to append with dup-check and quality gate ──
    def try_append(rec: SFTRecord) -> bool:
        nonlocal total_written

        # 1. Skip UNSUITABLE candidates — count as rejected_unsuitable
        if rec.question_quality_status == "UNSUITABLE":
            tracker.record_outcome(
                category=rec.category,
                law=rec.law,
                outcome="rejected_unsuitable",
                q_status=rec.question_quality_status,
                a_status=rec.answer_grounding_status,
            )
            return False

        # 2. Resumed record already in output file
        if rec.id in existing_ids:
            return False

        # 3. Duplicate normalized hash
        h = normalize_md5(rec.input)
        if h in existing_hashes:
            tracker.record_outcome(
                category=rec.category,
                law=rec.law,
                outcome="skipped_duplicate",
                q_status=rec.question_quality_status,
                a_status=rec.answer_grounding_status,
            )
            return False

        # 4. Schema and citation validation
        errs = validate_record(rec, all_chunk_ids)
        if errs:
            validation_errors.extend([f"{rec.id}: {e}" for e in errs])
            tracker.record_outcome(
                category=rec.category,
                law=rec.law,
                outcome="validation_error",
                q_status=rec.question_quality_status,
                a_status=rec.answer_grounding_status,
            )
            return False

        # 5. Accepted suitable
        append_record(rec, output_path)
        existing_ids.add(rec.id)
        existing_hashes.add(h)
        cat_totals[rec.category] = cat_totals.get(rec.category, 0) + 1
        law_key = rec.law if rec.law in law_totals else "none"
        law_totals[law_key] = law_totals.get(law_key, 0) + 1
        total_written += 1

        tracker.record_outcome(
            category=rec.category,
            law=rec.law,
            outcome="accepted_suitable",
            q_status=rec.question_quality_status,
            a_status=rec.answer_grounding_status,
        )
        return True

    # ── 1. STATUTORY RULE ──────────────────────────────────────
    print(f"\n[1/6] Generating statutory_rule (target: {targets['statutory_rule']})…")
    law_alloc = plan_law_distribution("statutory_rule", targets["statutory_rule"], active_law_targets, law_totals, explicit_matrix)
    counter = 0
    for law, quota in law_alloc.items():
        if law == "none":
            continue
        pool = by_law[law]
        generated_for_law = 0
        for chunk in pool:
            if generated_for_law >= quota:
                break
            rec = generate_statutory_rule(chunk, counter)
            if try_append(rec):
                generated_for_law += 1
                counter += 1
        print(f"    {law}: {generated_for_law}/{quota}")

    # ── 2. FACTUAL SCENARIO ────────────────────────────────────
    print(f"\n[2/6] Generating factual_scenario (target: {targets['factual_scenario']})…")
    law_alloc = plan_law_distribution("factual_scenario", targets["factual_scenario"], active_law_targets, law_totals, explicit_matrix)
    counter = 0
    for law, quota in law_alloc.items():
        if law == "none":
            continue
        # Prefer penalty-bearing, substantive chunks for scenarios
        pool = [c for c in by_law[law] if _has_penalty(c) and _is_substantive_chunk(c)]
        if not pool:
            pool = [c for c in by_law[law] if _is_substantive_chunk(c)]
        if not pool:
            pool = by_law[law]
        generated_for_law = 0
        for chunk in pool:
            if generated_for_law >= quota:
                break
            rec = generate_factual_scenario(chunk, counter)
            if try_append(rec):
                generated_for_law += 1
            counter += 1  # always increment to vary templates
        print(f"    {law}: {generated_for_law}/{quota}")

    # ── 3. MULTI-HOP ───────────────────────────────────────────
    print(f"\n[3/6] Generating multi_hop (target: {targets['multi_hop']})…")
    law_alloc = plan_law_distribution("multi_hop", targets["multi_hop"], active_law_targets, law_totals, explicit_matrix)
    counter = 0
    for law, quota in law_alloc.items():
        if law == "none":
            continue
        pool = by_law[law]
        # Pair consecutive chunks (same law) — now skips pairs with no relationship
        generated_for_law = 0
        i = 0
        while generated_for_law < quota and i + 1 < len(pool):
            rec = generate_multi_hop(pool[i], pool[i + 1], counter)
            if try_append(rec):
                generated_for_law += 1
            counter += 1  # always increment even on skip
            i += 2
        print(f"    {law}: {generated_for_law}/{quota}")

    # Cross-law PECA × PPC multi-hops for the remainder if quota not yet reached
    peca_pool = by_law["peca"]
    ppc_pool = by_law["ppc"]
    peca_target = max(0, law_alloc.get("peca", 0) - cat_totals.get("multi_hop", 0))
    for j in range(min(peca_target, len(peca_pool), len(ppc_pool))):
        rec = generate_multi_hop(peca_pool[j], ppc_pool[j], counter)
        try_append(rec)
        counter += 1

    # ── 4. OUT-OF-CORPUS ───────────────────────────────────────
    print(f"\n[4/6] Generating out_of_corpus (target: {targets['out_of_corpus']})…")
    counter = 0
    for i, (law_name, domain) in enumerate(OUT_OF_CORPUS_LAWS):
        per_law = max(1, targets["out_of_corpus"] // len(OUT_OF_CORPUS_LAWS))
        for _ in range(per_law):
            if cat_totals.get("out_of_corpus", 0) >= targets["out_of_corpus"]:
                break
            rec = generate_out_of_corpus(law_name, domain, counter)
            if try_append(rec):
                counter += 1
    print(f"    generated: {cat_totals.get('out_of_corpus', 0)}")

    # ── 5. GROUNDED QA ─────────────────────────────────────────
    print(f"\n[5/6] Generating grounded_qa (target: {targets['grounded_qa']})…")
    law_alloc = plan_law_distribution("grounded_qa", targets["grounded_qa"], active_law_targets, law_totals, explicit_matrix)
    counter = 0
    for law, quota in law_alloc.items():
        if law == "none":
            continue
        pool = by_law[law]
        generated_for_law = 0
        for chunk in pool:
            if generated_for_law >= quota:
                break
            rec = generate_grounded_qa(chunk, counter)
            if try_append(rec):
                generated_for_law += 1
                counter += 1
        print(f"    {law}: {generated_for_law}/{quota}")

    # ── 6. GROUNDED REFUSAL ────────────────────────────────────
    print(f"\n[6/6] Generating grounded_refusal (target: {targets['grounded_refusal']})…")
    law_alloc = plan_law_distribution("grounded_refusal", targets["grounded_refusal"], active_law_targets, law_totals, explicit_matrix)
    counter = 0
    for law, quota in law_alloc.items():
        if law == "none":
            continue
        pool = by_law[law]
        generated_for_law = 0
        i = 0
        while generated_for_law < quota and i + 2 < len(pool):
            # Context = chunk[i], question asks about chunk[i+2] (not provided)
            rec = generate_grounded_refusal(pool[i], pool[i + 2], counter)
            if try_append(rec):
                generated_for_law += 1
                counter += 1
            i += 3
        print(f"    {law}: {generated_for_law}/{quota}")

    # ── Report ─────────────────────────────────────────────────
    total_in_file = len(existing_ids)
    recon = tracker.verify_reconciliation()
    if not recon["reconciled"]:
        print(f"WARNING: Reconciliation invariant check failed: {recon}")

    report = {
        "generation_date": GENERATION_DATE,
        "output_file": str(output_path),
        "total_in_quarantine_file": total_in_file,
        "category_distribution": cat_totals,
        "law_distribution": law_totals,
        "targets": {
            "category": targets,
            "law": LAW_TARGETS,
        },
        "candidate_accounting": {
            "total_candidates_processed": tracker.total_candidates_processed,
            "accepted_suitable": tracker.accepted_suitable,
            "rejected_unsuitable": tracker.rejected_unsuitable,
            "skipped_duplicate": tracker.skipped_duplicate,
            "validation_error": tracker.validation_error,
            "reconciliation": recon,
            "by_category": tracker.by_category,
            "by_law": tracker.by_law,
        },
        "quality_summary": {
            "accepted_suitable": tracker.quality_summary.get("SUITABLE", 0),
            "rejected_unsuitable": tracker.rejected_unsuitable,
            "answer_grounded": tracker.quality_summary.get("GROUNDED", 0),
            "answer_artificial_relationship": tracker.quality_summary.get("ARTIFICIAL_RELATIONSHIP", 0),
            "answer_pending_review": tracker.quality_summary.get("PENDING_REVIEW", 0),
        },
        "duplicates_skipped": tracker.skipped_duplicate,
        "unsuitable_skipped": tracker.rejected_unsuitable,
        "validation_errors_count": tracker.validation_error,
        "validation_errors": validation_errors[:20],  # cap at 20 for report
        "generation_method": "rule_based_v2",
        "review_status": "PENDING_LEGAL_REVIEW",
        "limitations": [
            "Examples are auto-generated from corpus text using rule-based templates; "
            "not legally verified. MANDATORY expert legal review before training use.",
            "Factual scenarios are framed from actus_reus clauses in statutory text. "
            "Each answer includes an epistemic caveat noting that liability requires proof of all elements.",
            "Multi-hop examples are only generated when a corpus-supported relationship exists. "
            "Candidates without textual support are marked UNSUITABLE and excluded.",
            "Output quality is bounded by chunk text quality in chunks.json.",
            "No model, API, or internet access was used. No semantic paraphrasing.",
        ],
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n" + "=" * 70)
    print("GENERATION COMPLETE")
    print(f"Total in quarantine file : {total_in_file}")
    print(f"Category distribution    : {cat_totals}")
    print(f"Law distribution         : {law_totals}")
    print(f"Total candidates         : {tracker.total_candidates_processed}")
    print(f"Accepted (suitable)      : {tracker.accepted_suitable}")
    print(f"Rejected (unsuitable)    : {tracker.rejected_unsuitable}")
    print(f"Duplicates skipped       : {tracker.skipped_duplicate}")
    print(f"Validation errors        : {tracker.validation_error}")
    print(f"Reconciled invariant     : {recon['reconciled']}")
    print(f"Report written to        : {report_path}")
    print("\nSTATUS: All examples are in PENDING_LEGAL_REVIEW quarantine.")
    print("        Do NOT move to data/train_sft.jsonl without expert sign-off.")
    print("=" * 70)

    return report


# ─────────────────────────── Feasibility Analysis Mode ─────────────

FEASIBILITY_REPORT_PATH = REVIEW_DIR / "sft_quota_feasibility.json"


def analyze_quota_feasibility(
    category_targets: Optional[Dict[str, int]] = None,
    law_targets: Optional[Dict[str, int]] = None,
    chunks_path: Optional[Path] = None,
    output_report_path: Optional[Path] = FEASIBILITY_REPORT_PATH,
) -> Dict[str, Any]:
    """
    Evaluates actual corpus capacity against planned targets without writing dataset examples.
    Applies existing quality filters and rules to count eligible, accepted, and rejected candidates.
    Returns a dictionary report and optionally writes it to review/sft_quota_feasibility.json.
    """
    cat_targets = category_targets or dict(CATEGORY_TARGETS)
    statute_targets = law_targets or dict(LAW_TARGETS)
    total_planned = sum(cat_targets.values())

    chunks = load_chunks(chunks_path or CHUNKS_FILE)
    by_law = partition_chunks(chunks)
    all_chunk_ids = {c["id"] for c in chunks}

    # Per-category and per-statute tracking structures
    categories = list(cat_targets.keys())
    laws = ["ppc", "constitution", "peca", "none"]

    planned_by_cat_law: Dict[str, Dict[str, int]] = {cat: {} for cat in categories}
    eligible_by_cat_law: Dict[str, Dict[str, int]] = {
        cat: {law: 0 for law in laws} for cat in categories
    }
    accepted_by_cat_law: Dict[str, Dict[str, int]] = {
        cat: {law: 0 for law in laws} for cat in categories
    }
    rejected_by_cat_law: Dict[str, Dict[str, int]] = {
        cat: {law: 0 for law in laws} for cat in categories
    }
    rejection_reasons: Dict[str, int] = {}

    # Plan law distribution identical to generation planner
    temp_law_totals: Dict[str, int] = {"ppc": 0, "constitution": 0, "peca": 0}
    for cat in categories:
        target = cat_targets[cat]
        alloc = plan_law_distribution(cat, target, statute_targets, temp_law_totals)
        planned_by_cat_law[cat] = alloc
        for lk, count in alloc.items():
            if lk != "none":
                temp_law_totals[lk] = temp_law_totals.get(lk, 0) + count

    existing_hashes: Set[str] = set()

    # 1. Statutory Rule
    for law, quota in planned_by_cat_law["statutory_rule"].items():
        if law == "none":
            continue
        pool = by_law.get(law, [])
        eligible_by_cat_law["statutory_rule"][law] = len(pool)
        cnt = 0
        gen = 0
        for chunk in pool:
            if gen >= quota:
                break
            rec = generate_statutory_rule(chunk, cnt)
            h = normalize_md5(rec.input)
            if h in existing_hashes:
                rejected_by_cat_law["statutory_rule"][law] += 1
                rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
            else:
                existing_hashes.add(h)
                accepted_by_cat_law["statutory_rule"][law] += 1
                gen += 1
            cnt += 1

    # 2. Factual Scenario
    for law, quota in planned_by_cat_law["factual_scenario"].items():
        if law == "none":
            continue
        full_pool = by_law.get(law, [])
        substantive_pool = [c for c in full_pool if _is_substantive_chunk(c)]
        penal_pool = [c for c in substantive_pool if _has_penalty(c)]

        # Note: the current generation pipeline sets pool to penal_pool if penal_pool is non-empty
        active_pool = penal_pool if penal_pool else substantive_pool
        if not active_pool:
            active_pool = full_pool

        eligible_by_cat_law["factual_scenario"][law] = len(substantive_pool)
        cnt = 0
        gen = 0
        for chunk in active_pool:
            if gen >= quota:
                break
            rec = generate_factual_scenario(chunk, cnt)
            if rec.question_quality_status == "UNSUITABLE":
                rejected_by_cat_law["factual_scenario"][law] += 1
                reason = rec.review_reason or "unsuitable_scenario"
                rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
            else:
                h = normalize_md5(rec.input)
                if h in existing_hashes:
                    rejected_by_cat_law["factual_scenario"][law] += 1
                    rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
                else:
                    existing_hashes.add(h)
                    accepted_by_cat_law["factual_scenario"][law] += 1
                    gen += 1
            cnt += 1

    # 3. Multi-Hop
    # Total eligible pairs in corpus across laws
    for law in ["ppc", "constitution", "peca"]:
        pool = by_law.get(law, [])
        # Consecutive pairs evaluated
        consec_pairs = 0
        for i in range(0, len(pool) - 1, 2):
            if _find_known_relationship(pool[i], pool[i + 1]):
                consec_pairs += 1
        eligible_by_cat_law["multi_hop"][law] = consec_pairs

    cnt = 0
    for law, quota in planned_by_cat_law["multi_hop"].items():
        if law == "none":
            continue
        pool = by_law.get(law, [])
        gen = 0
        i = 0
        while gen < quota and i + 1 < len(pool):
            rec = generate_multi_hop(pool[i], pool[i + 1], cnt)
            if rec.question_quality_status == "UNSUITABLE":
                rejected_by_cat_law["multi_hop"][law] += 1
                rejection_reasons["no_corpus_supported_relationship"] = (
                    rejection_reasons.get("no_corpus_supported_relationship", 0) + 1
                )
            else:
                h = normalize_md5(rec.input)
                if h in existing_hashes:
                    rejected_by_cat_law["multi_hop"][law] += 1
                    rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
                else:
                    existing_hashes.add(h)
                    accepted_by_cat_law["multi_hop"][law] += 1
                    gen += 1
            cnt += 1
            i += 2

    # Cross-law PECA x PPC multi-hops as in generation pipeline
    peca_pool = by_law.get("peca", [])
    ppc_pool = by_law.get("ppc", [])
    peca_target = max(
        0,
        planned_by_cat_law["multi_hop"].get("peca", 0)
        - accepted_by_cat_law["multi_hop"].get("peca", 0),
    )
    for j in range(min(peca_target, len(peca_pool), len(ppc_pool))):
        rec = generate_multi_hop(peca_pool[j], ppc_pool[j], cnt)
        if rec.question_quality_status == "UNSUITABLE":
            rejected_by_cat_law["multi_hop"]["peca"] += 1
            rejection_reasons["no_corpus_supported_relationship"] = (
                rejection_reasons.get("no_corpus_supported_relationship", 0) + 1
            )
        else:
            h = normalize_md5(rec.input)
            if h in existing_hashes:
                rejected_by_cat_law["multi_hop"]["peca"] += 1
                rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
            else:
                existing_hashes.add(h)
                accepted_by_cat_law["multi_hop"]["peca"] += 1
        cnt += 1

    # 4. Out-of-Corpus
    oor_quota = cat_targets.get("out_of_corpus", 50)
    eligible_by_cat_law["out_of_corpus"]["none"] = len(OUT_OF_CORPUS_LAWS)
    cnt = 0
    oor_gen = 0
    for law_name, domain in OUT_OF_CORPUS_LAWS:
        per_law = max(1, oor_quota // len(OUT_OF_CORPUS_LAWS))
        for _ in range(per_law):
            if oor_gen >= oor_quota:
                break
            rec = generate_out_of_corpus(law_name, domain, cnt)
            h = normalize_md5(rec.input)
            if h in existing_hashes:
                rejected_by_cat_law["out_of_corpus"]["none"] += 1
                rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
            else:
                existing_hashes.add(h)
                accepted_by_cat_law["out_of_corpus"]["none"] += 1
                oor_gen += 1
            cnt += 1

    # 5. Grounded QA
    for law, quota in planned_by_cat_law["grounded_qa"].items():
        if law == "none":
            continue
        pool = by_law.get(law, [])
        eligible_by_cat_law["grounded_qa"][law] = len(pool)
        cnt = 0
        gen = 0
        for chunk in pool:
            if gen >= quota:
                break
            rec = generate_grounded_qa(chunk, cnt)
            h = normalize_md5(rec.input)
            if h in existing_hashes:
                rejected_by_cat_law["grounded_qa"][law] += 1
                rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
            else:
                existing_hashes.add(h)
                accepted_by_cat_law["grounded_qa"][law] += 1
                gen += 1
            cnt += 1

    # 6. Grounded Refusal
    for law, quota in planned_by_cat_law["grounded_refusal"].items():
        if law == "none":
            continue
        pool = by_law.get(law, [])
        eligible_by_cat_law["grounded_refusal"][law] = len(pool) // 3
        cnt = 0
        gen = 0
        i = 0
        while gen < quota and i + 2 < len(pool):
            rec = generate_grounded_refusal(pool[i], pool[i + 2], cnt)
            h = normalize_md5(rec.input)
            if h in existing_hashes:
                rejected_by_cat_law["grounded_refusal"][law] += 1
                rejection_reasons["duplicate_prompt"] = rejection_reasons.get("duplicate_prompt", 0) + 1
            else:
                existing_hashes.add(h)
                accepted_by_cat_law["grounded_refusal"][law] += 1
                gen += 1
            cnt += 1
            i += 3

    # Totals and Shortfall Calculations
    category_summary: Dict[str, Dict[str, Any]] = {}
    total_accepted = 0
    total_rejected = sum(
        sum(rejected_by_cat_law[c].values()) for c in categories
    )

    for cat in categories:
        target = cat_targets[cat]
        accepted = sum(accepted_by_cat_law[cat].values())
        rejected = sum(rejected_by_cat_law[cat].values())
        eligible = sum(eligible_by_cat_law[cat].values())
        shortfall = max(0, target - accepted)
        total_accepted += accepted
        category_summary[cat] = {
            "planned_target": target,
            "eligible_candidates": eligible,
            "estimated_accepted": accepted,
            "rejected_candidates": rejected,
            "shortfall": shortfall,
            "is_feasible": shortfall == 0,
            "by_law": {
                law: {
                    "planned": planned_by_cat_law[cat].get(law, 0),
                    "accepted": accepted_by_cat_law[cat].get(law, 0),
                    "rejected": rejected_by_cat_law[cat].get(law, 0),
                    "eligible": eligible_by_cat_law[cat].get(law, 0),
                }
                for law in laws
                if planned_by_cat_law[cat].get(law, 0) > 0
                or accepted_by_cat_law[cat].get(law, 0) > 0
                or rejected_by_cat_law[cat].get(law, 0) > 0
            },
        }

    statute_summary: Dict[str, Dict[str, Any]] = {}
    for law in ["ppc", "constitution", "peca"]:
        target = statute_targets[law]
        accepted = sum(accepted_by_cat_law[cat][law] for cat in categories)
        rejected = sum(rejected_by_cat_law[cat][law] for cat in categories)
        shortfall = max(0, target - accepted)
        statute_summary[law] = {
            "planned_target": target,
            "estimated_accepted": accepted,
            "rejected_candidates": rejected,
            "shortfall": shortfall,
            "is_feasible": shortfall == 0,
            "available_chunks": len(by_law.get(law, [])),
        }

    total_shortfall = total_planned - total_accepted
    is_overall_feasible = total_shortfall == 0

    findings: List[str] = []
    if category_summary["factual_scenario"]["shortfall"] > 0:
        findings.append(
            f"factual_scenario shortfall of {category_summary['factual_scenario']['shortfall']}: "
            f"Constitution penal pool contains only {len([c for c in by_law['constitution'] if _has_penalty(c) and _is_substantive_chunk(c)])} "
            f"chunks, whereas {planned_by_cat_law['factual_scenario'].get('constitution', 0)} were allocated. "
            "Pipeline active pool filter restricts to penal chunks when non-empty."
        )
    if category_summary["multi_hop"]["shortfall"] > 0:
        findings.append(
            f"multi_hop shortfall of {category_summary['multi_hop']['shortfall']}: "
            f"Constitution consecutive provisions yielded only {accepted_by_cat_law['multi_hop']['constitution']} "
            f"valid pairs (rejected {rejected_by_cat_law['multi_hop']['constitution']} as lacking statutory relationship). "
            "Corpus lacks sufficient consecutive conduct pairs in Constitution."
        )
    if category_summary["out_of_corpus"]["shortfall"] > 0:
        findings.append(
            f"out_of_corpus shortfall of {category_summary['out_of_corpus']['shortfall']}: "
            f"OUT_OF_CORPUS_LAWS has {len(OUT_OF_CORPUS_LAWS)} statutes. Repeats currently yield duplicate normalized prompt hashes."
        )
    if statute_summary["constitution"]["shortfall"] > 0:
        findings.append(
            f"Constitution statute shortfall of {statute_summary['constitution']['shortfall']}: "
            f"Planned {statute_summary['constitution']['planned_target']}, accepted {statute_summary['constitution']['estimated_accepted']}."
        )
    if statute_summary["ppc"]["shortfall"] > 0:
        findings.append(
            f"PPC statute shortfall of {statute_summary['ppc']['shortfall']}: "
            f"Planned {statute_summary['ppc']['planned_target']}, accepted {statute_summary['ppc']['estimated_accepted']}."
        )
    if statute_summary["peca"]["shortfall"] > 0:
        findings.append(
            f"PECA statute shortfall of {statute_summary['peca']['shortfall']}: "
            f"Planned {statute_summary['peca']['planned_target']}, accepted {statute_summary['peca']['estimated_accepted']} "
            f"(PECA total chunks in corpus = 91)."
        )

    report = {
        "analysis_date": GENERATION_DATE,
        "corpus_chunks_analyzed": len(chunks),
        "corpus_chunks_by_law": {k: len(v) for k, v in by_law.items()},
        "total_planned_examples": total_planned,
        "total_estimated_accepted": total_accepted,
        "total_rejected_candidates": total_rejected,
        "total_shortfall": total_shortfall,
        "is_overall_feasible_without_relaxing_quality": is_overall_feasible,
        "category_summary": category_summary,
        "statute_summary": statute_summary,
        "rejection_reasons": rejection_reasons,
        "key_findings": findings,
        "recommendation": (
            "PROCEED_WITH_FEASIBLE_766"
            if total_planned == 766 and is_overall_feasible
            else ("PROCEED" if is_overall_feasible else "REVISE_TARGET_AND_ALLOCATIONS")
        ),
        "corrected_maximum_feasible_allocation": {
            "total_examples": 766,
            "category_targets": FEASIBLE_CATEGORY_TARGETS_766,
            "statute_targets": FEASIBLE_LAW_TARGETS_766,
            "matrix": FEASIBLE_MATRIX_766,
            "constraints_satisfied": {
                "factual_scenario_le_144": FEASIBLE_CATEGORY_TARGETS_766["factual_scenario"] <= 144,
                "ppc_le_377": FEASIBLE_LAW_TARGETS_766["ppc"] <= 377,
                "out_of_corpus_le_10": FEASIBLE_CATEGORY_TARGETS_766["out_of_corpus"] <= 10,
                "constitution_penal_le_27": FEASIBLE_MATRIX_766["factual_scenario"]["constitution"] <= 27,
                "constitution_multihop_le_20": FEASIBLE_MATRIX_766["multi_hop"]["constitution"] <= 20,
            },
        },
        "suggested_actions": [
            "Adopt the mathematically validated 766-example allocation matrix.",
            "Do not lower quality thresholds or fabricate multi-hop interactions.",
            "Statute distribution respects empirical corpus capacity: PPC 377 (49.2%), Constitution 238 (31.1%), PECA 141 (18.4%), None 10 (1.3%).",
        ],
    }

    if output_report_path:
        output_report_path.parent.mkdir(parents=True, exist_ok=True)
        output_report_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # Console Summary
    print("\n" + "=" * 70)
    print("SFT QUOTA FEASIBILITY ANALYSIS REPORT")
    print(f"Corpus chunks available : {len(chunks)} ({report['corpus_chunks_by_law']})")
    print(f"Planned Target Total    : {total_planned}")
    print(f"Estimated Accepted Total: {total_accepted}")
    print(f"Rejected Candidates     : {total_rejected}")
    print(f"Net Shortfall           : {total_shortfall}")
    print(f"Feasible w/o relaxing   : {is_overall_feasible}")
    print(f"Recommendation          : {report['recommendation']}")
    print("-" * 70)
    print("Per-Category Feasibility:")
    for cat, data in category_summary.items():
        status = "FEASIBLE" if data["is_feasible"] else f"SHORTFALL (-{data['shortfall']})"
        print(f"  {cat:<18}: Target {data['planned_target']:>3} | Accepted {data['estimated_accepted']:>3} | Status: {status}")
    print("-" * 70)
    print("Per-Statute Feasibility:")
    for law, data in statute_summary.items():
        status = "FEASIBLE" if data["is_feasible"] else f"SHORTFALL (-{data['shortfall']})"
        print(f"  {law:<14}: Target {data['planned_target']:>3} | Accepted {data['estimated_accepted']:>3} | Status: {status}")
    print("=" * 70)

    return report


# ─────────────────────────── CLI ──────────────────────────────────

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate SFT dataset candidates into a quarantine review file."
    )
    parser.add_argument(
        "--feasibility",
        action="store_true",
        help="Run quota feasibility analysis on corpus capacity without generating dataset.",
    )
    parser.add_argument(
        "--full-766",
        action="store_true",
        help="Generate the full 766-example SFT candidate dataset using FEASIBLE_MATRIX_766.",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Generate a small sample (5 per category) instead of full 850.",
    )
    parser.add_argument(
        "--total",
        type=int,
        default=None,
        help="Override total target number of examples (default: 850).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_CANDIDATES,
        help=f"Path to quarantine JSONL output (default: {OUTPUT_CANDIDATES}).",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=OUTPUT_REPORT,
        help=f"Path to JSON report (default: {OUTPUT_REPORT}).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.feasibility:
        analyze_quota_feasibility(
            output_report_path=FEASIBILITY_REPORT_PATH,
        )
        return 0
    run_generation(
        target_total=args.total,
        sample_mode=args.sample,
        full_766_mode=args.full_766,
        output_path=args.output if args.output != OUTPUT_CANDIDATES or not args.full_766 else OUTPUT_CANDIDATES_FULL,
        report_path=args.report if args.report != OUTPUT_REPORT or not args.full_766 else OUTPUT_REPORT_FULL,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
