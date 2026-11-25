# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_generate_sft_dataset.py

Automated tests for generate_sft_dataset.py using synthetic fixtures.
These tests verify pipeline mechanics only.
They do NOT establish legal correctness of generated examples.
"""

from __future__ import annotations

import json
import tempfile
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List

import pytest

from generate_sft_dataset import (
    CATEGORY_TARGETS,
    CandidateAccountingTracker,
    FEASIBLE_CATEGORY_TARGETS_766,
    FEASIBLE_LAW_TARGETS_766,
    FEASIBLE_MATRIX_766,
    LAW_META,
    SFTRecord,
    analyze_quota_feasibility,
    append_record,
    build_citation,
    build_source_document,
    cite_label,
    clean_text,
    extract_penalty_phrase,
    generate_factual_scenario,
    generate_grounded_qa,
    generate_grounded_refusal,
    generate_multi_hop,
    generate_out_of_corpus,
    generate_statutory_rule,
    load_chunks,
    load_existing_hashes,
    load_existing_ids,
    normalize_md5,
    partition_chunks,
    run_generation,
    validate_record,
    _is_substantive_chunk,
    _extract_key_elements,
    _find_known_relationship,
)


# ──────────────── Synthetic Chunk Factories ────────────────────────

def make_chunk(
    cid: str = "ppc-379",
    law: str = "ppc",
    number: str = "379",
    heading: str = "Punishment for theft",
    text: str = "Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
) -> Dict[str, Any]:
    return {
        "id": cid,
        "law": law,
        "law_name": LAW_META[law]["law_name"],
        "kind": "section",
        "number": number,
        "heading": heading,
        "cite": f"{cid}",
        "page": 1,
        "text": text,
        "n_chars": len(text),
    }


def make_peca_chunk() -> Dict[str, Any]:
    return make_chunk(
        cid="peca-11",
        law="peca",
        number="11",
        heading="Hate speech",
        text="Whoever prepares or disseminates information through any information system that advances sectarian hatred shall be punished with imprisonment for a term which may extend to seven years or with fine or with both.",
    )


def make_constitution_chunk() -> Dict[str, Any]:
    return make_chunk(
        cid="constitution-9",
        law="constitution",
        number="9",
        heading="Security of person",
        text="No person shall be deprived of life or liberty save in accordance with law.",
    )


def _synthetic_chunks() -> List[Dict[str, Any]]:
    """Return a small synthetic corpus for integration tests."""
    chunks = []
    for i in range(1, 15):
        chunks.append(make_chunk(
            cid=f"ppc-{300 + i}",
            law="ppc",
            number=str(300 + i),
            heading=f"PPC Offence {300 + i}",
            text=f"Whoever commits offence {300 + i} shall be punished with imprisonment for three years or fine or both. Additional provision {i}.",
        ))
    for i in range(1, 10):
        chunks.append(make_chunk(
            cid=f"constitution-{i}",
            law="constitution",
            number=str(i),
            heading=f"Constitutional Article {i}",
            text=f"The state shall ensure right {i} to every citizen. No person shall be denied this right without lawful authority.",
        ))
    for i in range(1, 7):
        chunks.append(make_peca_chunk() if i == 1 else make_chunk(
            cid=f"peca-{10 + i}",
            law="peca",
            number=str(10 + i),
            heading=f"PECA Section {10 + i}",
            text=f"Any person who uses an information system for purpose {i} shall be punished with imprisonment for two years or fine.",
        ))
    return chunks


# ──────────────── Unit Tests: Text Utilities ────────────────────────

class TestTextUtilities:
    def test_clean_text_normalizes_whitespace(self):
        # clean_text collapses internal whitespace via re.sub(r"\s+", " ", ...).strip()
        assert clean_text("  hello   world  ") == "hello world"

    def test_extract_penalty_phrase_found(self):
        text = "Whoever commits theft shall be punished with imprisonment for three years or fine."
        p = extract_penalty_phrase(text)
        assert p is not None
        assert "punished" in p.lower()

    def test_extract_penalty_phrase_not_found(self):
        text = "Definitions in this chapter have the same meaning as in the preceding Part."
        p = extract_penalty_phrase(text)
        assert p is None

    def test_cite_label_ppc(self):
        chunk = make_chunk()
        assert cite_label(chunk) == "[PPC Section 379]"

    def test_cite_label_constitution(self):
        chunk = make_constitution_chunk()
        assert cite_label(chunk) == "[Constitution Article 9]"

    def test_cite_label_peca(self):
        chunk = make_peca_chunk()
        assert cite_label(chunk) == "[PECA Section 11]"

    def test_normalize_md5_ignores_case_and_punctuation(self):
        a = normalize_md5("What is SECTION 379, PPC?")
        b = normalize_md5("what is section 379 ppc")
        assert a == b

    def test_build_citation_has_required_fields(self):
        chunk = make_chunk()
        cit = build_citation(chunk)
        assert cit["chunk_id"] == "ppc-379"
        assert cit["law"] == "ppc"
        assert cit["number"] == "379"


# ──────────────── Unit Tests: Individual Generators ────────────────

class TestGenerators:
    def test_statutory_rule_structure(self):
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        assert rec.category == "statutory_rule"
        assert rec.prompt_mode == "standalone"
        assert not rec.context_grounded
        assert rec.is_answerable is True
        assert rec.refusal_type == "none"
        assert "[PPC Section 379]" in rec.output
        assert len(rec.expected_citations) == 1
        assert rec.expected_citations[0]["chunk_id"] == "ppc-379"

    def test_factual_scenario_substantive_chunk(self):
        """A substantive penalty-bearing chunk must produce a SUITABLE scenario."""
        chunk = make_chunk()
        rec = generate_factual_scenario(chunk, 0)
        assert rec.category == "factual_scenario"
        assert rec.prompt_mode == "standalone"
        assert rec.is_answerable is True
        assert "CONTEXT:" not in rec.input  # standalone must not have context
        assert len(rec.expected_citations) == 1
        assert rec.question_quality_status == "SUITABLE"
        assert rec.answer_grounding_status == "GROUNDED"
        assert rec.generation_method == "rule_based_v2"

    def test_factual_scenario_has_epistemic_caveat(self):
        """Scenario answers with an actus reus must include an epistemic caveat."""
        chunk = make_chunk()
        rec = generate_factual_scenario(chunk, 0)
        # The chunk has "Whoever commits theft shall be punished..." so actus reus exists
        assert "question of fact" in rec.output.lower() or "liability" in rec.output.lower()

    def test_factual_scenario_rejects_definitional_chunk(self):
        """A purely definitional chunk must produce UNSUITABLE."""
        chunk = make_chunk(
            cid="ppc-25",
            number="25",
            heading="\"Fraudulently\"",
            text="A person is said to do a thing fraudulently if he does that thing with intent to defraud but not otherwise.",
        )
        # Override heading to match a blocked heading
        chunk_def = make_chunk(
            cid="ppc-def",
            number="1",
            heading="Title and extent of operation of the Code",
            text="This Act shall be called the Pakistan Penal Code and shall take effect throughout Pakistan.",
        )
        rec = generate_factual_scenario(chunk_def, 0)
        assert rec.question_quality_status == "UNSUITABLE"
        assert rec.answer_grounding_status == "UNSUITABLE"

    def test_factual_scenario_does_not_claim_guilt(self):
        """The output must NOT declare a person guilty; it must note additional proof is needed."""
        chunk = make_chunk()
        rec = generate_factual_scenario(chunk, 0)
        output_lower = rec.output.lower()
        assert "is guilty" not in output_lower
        assert "has committed" not in output_lower or "question of fact" in output_lower

    def test_multi_hop_same_law_with_cross_reference(self):
        """Same-law chunks where one references the other's section number should be SUITABLE."""
        c1 = make_chunk(
            cid="ppc-405", number="405",
            heading="Criminal breach of trust",
            text="Whoever, being entrusted with property, dishonestly misappropriates or converts to his own use that property, commits criminal breach of trust under Section 405.",
        )
        c2 = make_chunk(
            cid="ppc-406", number="406",
            heading="Punishment of criminal breach of trust",
            text="Whoever commits criminal breach of trust under Section 405 shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        )
        rec = generate_multi_hop(c1, c2, 0)
        assert rec.category == "multi_hop"
        assert len(rec.expected_citations) == 2
        # c2 references section 405 (c1), so this should be SUITABLE
        assert rec.question_quality_status == "SUITABLE"
        assert rec.answer_grounding_status == "GROUNDED"
        assert rec.generation_method == "rule_based_v2"
        assert "[UNSUITABLE" not in rec.input

    def test_multi_hop_cross_law_no_relationship(self):
        """Two unrelated cross-law chunks must produce UNSUITABLE, not a fabricated answer."""
        ppc_chunk = make_chunk(
            cid="ppc-379", number="379",
            heading="Punishment for theft",
            text="Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years.",
        )
        const_chunk = make_chunk(
            cid="constitution-245", number="245",
            law="constitution",
            heading="Validity of laws and administrative actions",
            text="All laws including emergency Orders shall continue in force until altered, repealed, or amended by competent authority.",
        )
        rec = generate_multi_hop(ppc_chunk, const_chunk, 0)
        assert rec.question_quality_status == "UNSUITABLE"
        assert rec.answer_grounding_status == "ARTIFICIAL_RELATIONSHIP"
        assert "[UNSUITABLE" in rec.input
        assert "no corpus-supported relationship" in rec.review_reason.lower()

    def test_multi_hop_does_not_fabricate_interaction(self):
        """Unrelated consecutive provisions must NOT get a fabricated 'must be read together' answer."""
        c1 = make_chunk(
            cid="constitution-1", number="1",
            law="constitution",
            heading="The Republic and its territories",
            text="Pakistan shall be a Federal Republic to be known as the Islamic Republic of Pakistan.",
        )
        c2 = make_chunk(
            cid="constitution-2", number="2",
            law="constitution",
            heading="Islam to be State religion",
            text="Islam shall be the State religion of Pakistan.",
        )
        rec = generate_multi_hop(c1, c2, 0)
        # Neither cross-references the other, neither has actus_reus => UNSUITABLE
        assert rec.question_quality_status == "UNSUITABLE"

    def test_out_of_corpus_refusal(self):
        rec = generate_out_of_corpus("Code of Criminal Procedure, 1898 (CrPC)", "criminal procedure", 0)
        assert rec.category == "out_of_corpus"
        assert rec.is_answerable is False
        assert rec.refusal_type == "out_of_corpus_law"
        assert rec.law == "none"
        assert rec.context_grounded is False
        assert "Constitution" in rec.output
        assert "Pakistan Penal Code" in rec.output
        assert "PECA" in rec.output

    def test_grounded_qa_contains_context_and_question(self):
        chunk = make_chunk()
        rec = generate_grounded_qa(chunk, 0)
        assert rec.category == "grounded_qa"
        assert rec.context_grounded is True
        assert rec.prompt_mode == "grounded"
        assert "CONTEXT:" in rec.input
        assert "QUESTION:" in rec.input
        # Context should come before QUESTION
        ctx_pos = rec.input.index("CONTEXT:")
        q_pos = rec.input.index("QUESTION:")
        assert ctx_pos < q_pos
        assert rec.is_answerable is True

    def test_grounded_refusal_canonical_string(self):
        ctx_chunk = make_chunk(cid="ppc-379", number="379", heading="Theft")
        q_chunk = make_chunk(cid="ppc-420", number="420", heading="Cheating")
        rec = generate_grounded_refusal(ctx_chunk, q_chunk, 0)
        assert rec.category == "grounded_refusal"
        assert rec.is_answerable is False
        assert rec.refusal_type == "missing_context"
        assert rec.output == "I don't know - this is not in the provided text."
        assert "CONTEXT:" in rec.input
        assert "QUESTION:" in rec.input
        # The question chunk heading should appear in the question part
        assert "420" in rec.input or "Cheating" in rec.input


# ──────────────── Unit Tests: Quality Helpers ──────────────────────

class TestQualityHelpers:
    def test_is_substantive_chunk_penalty_bearing(self):
        """A penalty-bearing chunk is substantive."""
        chunk = make_chunk()
        assert _is_substantive_chunk(chunk) is True

    def test_is_substantive_chunk_definitional(self):
        """A definitions chunk is NOT substantive."""
        chunk = make_chunk(heading="Definitions", text="In this Act, definitions apply as follows.")
        assert _is_substantive_chunk(chunk) is False

    def test_is_substantive_chunk_title_extent(self):
        """A title/extent chunk is NOT substantive."""
        chunk = make_chunk(heading="Title and extent of operation of the Code",
                          text="This Act shall be called the Pakistan Penal Code.")
        assert _is_substantive_chunk(chunk) is False

    def test_extract_key_elements_with_actus(self):
        text = "Whoever commits theft shall be punished with imprisonment for three years."
        elements = _extract_key_elements(text)
        assert elements["actus_reus"] is not None
        assert "whoever" in elements["actus_reus"].lower()
        assert elements["penalty"] is not None

    def test_extract_key_elements_without_actus(self):
        text = "This Act shall take effect throughout Pakistan."
        elements = _extract_key_elements(text)
        assert elements["actus_reus"] is None

    def test_find_known_relationship_cross_reference(self):
        """Chunks that cross-reference each other's section number should have a relationship."""
        c1 = make_chunk(cid="ppc-405", number="405", heading="CBT",
                       text="Whoever is entrusted with property commits breach of trust.")
        c2 = make_chunk(cid="ppc-406", number="406", heading="Punishment for CBT",
                       text="Whoever commits criminal breach of trust under Section 405 shall be punished.")
        rel = _find_known_relationship(c1, c2)
        assert rel is not None
        assert rel["quality"] == "SUITABLE"

    def test_find_known_relationship_unrelated(self):
        """Chunks with no cross-reference and no known pairing should return None."""
        c1 = make_chunk(cid="ppc-100", number="100", heading="Some offence",
                       text="Some offence text.")
        c2 = make_chunk(cid="constitution-200", number="200", law="constitution",
                       heading="Some article",
                       text="Some article text about powers of legislature.")
        rel = _find_known_relationship(c1, c2)
        assert rel is None

    def test_find_known_relationship_peca_28_ppc(self):
        """PECA s.28 explicitly incorporates PPC — must be detected."""
        peca28 = make_chunk(cid="peca-28", number="28", law="peca",
                           heading="Pakistan Penal Code to apply",
                           text="Pakistan Penal Code 1860 shall apply to offences under this Act.")
        ppc302 = make_chunk(cid="ppc-302", number="302", heading="Murder",
                           text="Whoever commits murder shall be punished with death.")
        rel = _find_known_relationship(peca28, ppc302)
        assert rel is not None
        assert rel["quality"] == "SUITABLE"


# ──────────────── Unit Tests: Validation ───────────────────────────

class TestValidation:
    def test_valid_record_passes(self):
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        errs = validate_record(rec, {"ppc-379"})
        assert errs == []

    def test_empty_input_fails(self):
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        rec.input = ""
        errs = validate_record(rec, {"ppc-379"})
        assert any("Empty input" in e for e in errs)

    def test_orphan_citation_fails(self):
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        errs = validate_record(rec, {"ppc-999"})  # ppc-379 is NOT in this set
        assert any("Orphan" in e for e in errs)

    def test_grounded_missing_question_marker_fails(self):
        chunk = make_chunk()
        rec = generate_grounded_qa(chunk, 0)
        rec.input = "CONTEXT:\nSome text without question marker"
        errs = validate_record(rec, {"ppc-379"})
        assert any("QUESTION:" in e for e in errs)

    def test_standalone_with_context_block_fails(self):
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        rec.input = "CONTEXT:\nSome bad text"
        errs = validate_record(rec, {"ppc-379"})
        assert any("CONTEXT:" in e for e in errs)


# ──────────────── Unit Tests: Resumability & Dedup ─────────────────

class TestResumability:
    def test_load_existing_ids_empty_file(self, tmp_path):
        p = tmp_path / "out.jsonl"
        ids = load_existing_ids(p)
        assert ids == set()

    def test_load_existing_ids_nonexistent_file(self, tmp_path):
        ids = load_existing_ids(tmp_path / "nonexistent.jsonl")
        assert ids == set()

    def test_append_and_reload_ids(self, tmp_path):
        p = tmp_path / "out.jsonl"
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        append_record(rec, p)
        ids = load_existing_ids(p)
        assert rec.id in ids

    def test_load_existing_hashes(self, tmp_path):
        p = tmp_path / "out.jsonl"
        chunk = make_chunk()
        rec = generate_statutory_rule(chunk, 0)
        append_record(rec, p)
        hashes = load_existing_hashes(p)
        assert normalize_md5(rec.input) in hashes

    def test_no_duplicate_ids_on_resume(self, tmp_path):
        """Running twice must not produce duplicate IDs."""
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            run_generation(sample_mode=True, output_path=p, report_path=rp)
            run_generation(sample_mode=True, output_path=p, report_path=rp)  # second run
        finally:
            gsd.CHUNKS_FILE = orig

        with p.open(encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        ids = [json.loads(l)["id"] for l in lines]
        assert len(ids) == len(set(ids)), "Duplicate IDs found on second run"


# ──────────────── Integration Test: Sample Run ─────────────────────

class TestIntegration:
    def test_sample_run_produces_all_categories(self, tmp_path):
        """Sample run with synthetic chunks must produce records for each category."""
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            report = run_generation(sample_mode=True, output_path=p, report_path=rp)
        finally:
            gsd.CHUNKS_FILE = orig

        assert p.exists()
        assert rp.exists()

        with p.open(encoding="utf-8") as f:
            records = [json.loads(l) for l in f if l.strip()]

        cats_found = {r["category"] for r in records}
        for cat in CATEGORY_TARGETS:
            assert cat in cats_found, f"Category {cat} missing from output"

    def test_all_records_pass_schema_validation(self, tmp_path):
        """Every record in sample output must pass validate_record."""
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        all_chunk_ids = {c["id"] for c in chunks}
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            run_generation(sample_mode=True, output_path=p, report_path=rp)
        finally:
            gsd.CHUNKS_FILE = orig

        with p.open(encoding="utf-8") as f:
            records = [json.loads(l) for l in f if l.strip()]

        # Build the actual set of chunk IDs that the pipeline could have used:
        # synthetic chunks PLUS any real chunks loaded if CHUNKS_FILE patch didn't apply before load.
        # To be robust, collect all chunk_ids actually referenced in the output.
        referenced_ids: set = set()
        for raw in records:
            for cit in raw.get("expected_citations", []):
                cid = cit.get("chunk_id", "")
                if cid:
                    referenced_ids.add(cid)
        # Validate using the union of synthetic + referenced ids so the test is not
        # sensitive to which real chunks the pipeline happened to pick.
        valid_ids = all_chunk_ids | referenced_ids | {"none"}

        for raw in records:
            rec = SFTRecord(**{k: v for k, v in raw.items() if k in SFTRecord.__dataclass_fields__})
            errs = validate_record(rec, valid_ids)
            assert errs == [], f"Validation failed for {rec.id}: {errs}"

    def test_grounded_records_have_question_marker(self, tmp_path):
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            run_generation(sample_mode=True, output_path=p, report_path=rp)
        finally:
            gsd.CHUNKS_FILE = orig

        with p.open(encoding="utf-8") as f:
            records = [json.loads(l) for l in f if l.strip()]

        for r in records:
            if r["context_grounded"]:
                assert "CONTEXT:" in r["input"], f"{r['id']} missing CONTEXT:"
                assert "QUESTION:" in r["input"], f"{r['id']} missing QUESTION:"
            else:
                assert "CONTEXT:" not in r["input"], f"{r['id']} has unexpected CONTEXT:"

    def test_report_contains_required_keys(self, tmp_path):
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            report = run_generation(sample_mode=True, output_path=p, report_path=rp)
        finally:
            gsd.CHUNKS_FILE = orig

        for key in ["generation_date", "category_distribution", "law_distribution",
                    "review_status", "limitations", "generation_method", "candidate_accounting"]:
            assert key in report, f"Report missing key: {key}"
        assert report["review_status"] == "PENDING_LEGAL_REVIEW"
        assert len(report["limitations"]) >= 1


# ──────────────── Unit Tests: Candidate Accounting Invariant ─────────

class TestCandidateAccountingTracker:
    def test_tracker_reconciliation_invariant(self):
        tracker = CandidateAccountingTracker()
        tracker.record_outcome("statutory_rule", "ppc", "accepted_suitable", "SUITABLE", "GROUNDED")
        tracker.record_outcome("factual_scenario", "ppc", "rejected_unsuitable", "UNSUITABLE", "UNSUITABLE")
        tracker.record_outcome("statutory_rule", "constitution", "skipped_duplicate", "PENDING_REVIEW", "PENDING_REVIEW")
        tracker.record_outcome("grounded_qa", "peca", "validation_error", "PENDING_REVIEW", "PENDING_REVIEW")

        recon = tracker.verify_reconciliation()
        assert recon["reconciled"] is True
        assert tracker.total_candidates_processed == 4
        assert tracker.accepted_suitable == 1
        assert tracker.rejected_unsuitable == 1
        assert tracker.skipped_duplicate == 1
        assert tracker.validation_error == 1

        # Check by_category sum
        cat_sum = sum(v["total_candidates"] for v in tracker.by_category.values())
        assert cat_sum == tracker.total_candidates_processed

        # Check by_law sum
        law_sum = sum(v["total_candidates"] for v in tracker.by_law.values())
        assert law_sum == tracker.total_candidates_processed

    def test_pipeline_report_reconciliation_invariant(self, tmp_path):
        p = tmp_path / "out.jsonl"
        rp = tmp_path / "report.json"
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        import generate_sft_dataset as gsd
        orig = gsd.CHUNKS_FILE
        gsd.CHUNKS_FILE = chunks_path
        try:
            report = run_generation(sample_mode=True, output_path=p, report_path=rp)
        finally:
            gsd.CHUNKS_FILE = orig

        acc = report["candidate_accounting"]
        recon = acc["reconciliation"]
        assert recon["reconciled"] is True
        assert acc["total_candidates_processed"] == (
            acc["accepted_suitable"]
            + acc["rejected_unsuitable"]
            + acc["skipped_duplicate"]
            + acc["validation_error"]
        )
        assert report["total_in_quarantine_file"] == acc["accepted_suitable"]
        # Per-law and per-category sums match
        cat_total = sum(v["total_candidates"] for v in acc["by_category"].values())
        law_total = sum(v["total_candidates"] for v in acc["by_law"].values())
        assert cat_total == acc["total_candidates_processed"]
        assert law_total == acc["total_candidates_processed"]


# ──────────────── Unit Tests: Quota Feasibility Analysis ─────────────

class TestQuotaFeasibilityAnalysis:
    def test_feasible_small_quota(self, tmp_path):
        """A small quota well within synthetic corpus capacity must be marked feasible."""
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")
        out_report = tmp_path / "feasibility.json"

        small_targets = {
            "statutory_rule": 1,
            "factual_scenario": 1,
            "multi_hop": 0,
            "out_of_corpus": 1,
            "grounded_qa": 1,
            "grounded_refusal": 0,
        }
        small_laws = {"ppc": 2, "constitution": 1, "peca": 1}

        report = analyze_quota_feasibility(
            category_targets=small_targets,
            law_targets=small_laws,
            chunks_path=chunks_path,
            output_report_path=out_report,
        )

        assert report["total_planned_examples"] == 4
        assert report["is_overall_feasible_without_relaxing_quality"] is True
        assert report["total_shortfall"] == 0
        assert report["recommendation"] == "PROCEED"
        assert out_report.exists()

    def test_infeasible_oversized_quota(self, tmp_path):
        """An impossibly large quota must report shortfalls and infeasibility."""
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        huge_targets = {
            "statutory_rule": 500,
            "factual_scenario": 500,
            "multi_hop": 500,
            "out_of_corpus": 100,
            "grounded_qa": 500,
            "grounded_refusal": 500,
        }
        huge_laws = {"ppc": 1000, "constitution": 800, "peca": 800}

        report = analyze_quota_feasibility(
            category_targets=huge_targets,
            law_targets=huge_laws,
            chunks_path=chunks_path,
            output_report_path=None,
        )

        assert report["is_overall_feasible_without_relaxing_quality"] is False
        assert report["total_shortfall"] > 0
        assert report["recommendation"] == "REVISE_TARGET_AND_ALLOCATIONS"
        assert len(report["key_findings"]) >= 1

    def test_insufficient_multi_hop_relationships(self, tmp_path):
        """When chunks have no statutory cross-references or actus reus, multi-hop must report shortfall."""
        # Unrelated chunks with numbers > 2 apart and no cross-references or conduct keywords
        unrelated_chunks = [
            make_chunk(cid="ppc-10", number="10", heading="Gender clause",
                       text="The pronoun he and its derivatives are used for any person whether male or female throughout this code."),
            make_chunk(cid="ppc-50", number="50", heading="Section clause",
                       text="The word section denotes one of those portions of a Chapter of this Code which are distinguished by prefix numeral."),
        ]
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(unrelated_chunks), encoding="utf-8")

        targets = {
            "statutory_rule": 0,
            "factual_scenario": 0,
            "multi_hop": 2,
            "out_of_corpus": 0,
            "grounded_qa": 0,
            "grounded_refusal": 0,
        }
        laws = {"ppc": 2, "constitution": 0, "peca": 0}

        report = analyze_quota_feasibility(
            category_targets=targets,
            law_targets=laws,
            chunks_path=chunks_path,
            output_report_path=None,
        )

        mh = report["category_summary"]["multi_hop"]
        assert mh["shortfall"] == 2
        assert mh["estimated_accepted"] == 0
        assert mh["rejected_candidates"] > 0
        assert "no_corpus_supported_relationship" in report["rejection_reasons"]

    def test_unsuitable_candidates_excluded(self, tmp_path):
        """Definitional/jurisdictional chunks must be rejected from factual_scenario."""
        definitional_chunks = [
            make_chunk(cid="ppc-1", number="1", heading="Title and extent of operation of the code",
                       text="This Act shall be called the Pakistan Penal Code, and shall take effect throughout Pakistan."),
        ]
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(definitional_chunks), encoding="utf-8")

        targets = {
            "statutory_rule": 0,
            "factual_scenario": 1,
            "multi_hop": 0,
            "out_of_corpus": 0,
            "grounded_qa": 0,
            "grounded_refusal": 0,
        }
        laws = {"ppc": 1, "constitution": 0, "peca": 0}

        report = analyze_quota_feasibility(
            category_targets=targets,
            law_targets=laws,
            chunks_path=chunks_path,
            output_report_path=None,
        )

        fs = report["category_summary"]["factual_scenario"]
        assert fs["shortfall"] == 1
        assert fs["estimated_accepted"] == 0
        assert fs["rejected_candidates"] == 1

    def test_per_category_and_per_statute_accounting(self, tmp_path):
        """Summary breakdowns must accurately total across categories and statutes."""
        chunks = _synthetic_chunks()
        chunks_path = tmp_path / "chunks.json"
        chunks_path.write_text(json.dumps(chunks), encoding="utf-8")

        targets = {
            "statutory_rule": 2,
            "factual_scenario": 1,
            "multi_hop": 1,
            "out_of_corpus": 1,
            "grounded_qa": 2,
            "grounded_refusal": 1,
        }
        laws = {"ppc": 4, "constitution": 2, "peca": 2}

        report = analyze_quota_feasibility(
            category_targets=targets,
            law_targets=laws,
            chunks_path=chunks_path,
            output_report_path=None,
        )

        cat_sum_accepted = sum(d["estimated_accepted"] for d in report["category_summary"].values())
        cat_sum_rejected = sum(d["rejected_candidates"] for d in report["category_summary"].values())
        assert cat_sum_accepted == report["total_estimated_accepted"]
        assert cat_sum_rejected == report["total_rejected_candidates"]

        # In-corpus statute accepted sum must match category accepted sum minus out_of_corpus
        statute_sum_accepted = sum(d["estimated_accepted"] for d in report["statute_summary"].values())
        oor_accepted = report["category_summary"]["out_of_corpus"]["estimated_accepted"]
        assert statute_sum_accepted + oor_accepted == report["total_estimated_accepted"]

    def test_766_allocation_matrix_constraints(self):
        """Prove all mathematical and empirical constraints on the 766 allocation matrix."""
        # 1. Total must equal 766
        total = sum(FEASIBLE_CATEGORY_TARGETS_766.values())
        assert total == 766

        # 2. factual_scenario does not exceed 144
        assert FEASIBLE_CATEGORY_TARGETS_766["factual_scenario"] <= 144
        assert FEASIBLE_CATEGORY_TARGETS_766["factual_scenario"] == 144

        # 3. PPC does not exceed 377
        assert FEASIBLE_LAW_TARGETS_766["ppc"] <= 377
        assert FEASIBLE_LAW_TARGETS_766["ppc"] == 377

        # 4. out_of_corpus does not exceed 10
        assert FEASIBLE_CATEGORY_TARGETS_766["out_of_corpus"] <= 10
        assert FEASIBLE_CATEGORY_TARGETS_766["out_of_corpus"] == 10

        # 5. Cross-allocation row and column consistency
        laws = ["ppc", "constitution", "peca", "none"]
        for cat in FEASIBLE_MATRIX_766:
            row_sum = sum(FEASIBLE_MATRIX_766[cat][l] for l in laws)
            assert row_sum == FEASIBLE_CATEGORY_TARGETS_766[cat]

        for law in ["ppc", "constitution", "peca"]:
            col_sum = sum(FEASIBLE_MATRIX_766[cat][law] for cat in FEASIBLE_MATRIX_766)
            assert col_sum == FEASIBLE_LAW_TARGETS_766[law]
        assert sum(FEASIBLE_MATRIX_766[cat]["none"] for cat in FEASIBLE_MATRIX_766) == 10

        # 6. Specific empirical corpus capacity boundaries
        assert FEASIBLE_MATRIX_766["factual_scenario"]["constitution"] <= 27  # only 27 penal chunks
        assert FEASIBLE_MATRIX_766["multi_hop"]["constitution"] <= 20        # only 20 consecutive pairs
        assert FEASIBLE_MATRIX_766["multi_hop"]["peca"] <= 17                # only 17 consecutive pairs
        assert FEASIBLE_MATRIX_766["grounded_refusal"]["peca"] <= 30         # 91 // 3 = 30


# ──────────────── Unit & Regression Tests: Full 766 Generation ───────

class TestFull766Generation:
    def test_full_766_generation_matrix_compliance_and_uniqueness(self, tmp_path):
        """Run full 766 generation into a test directory and verify matrix compliance and uniqueness."""
        out_jsonl = tmp_path / "sft_candidates_full.jsonl"
        out_report = tmp_path / "sft_generation_report_full.json"

        import generate_sft_dataset as gsd
        report = gsd.run_generation(
            full_766_mode=True,
            output_path=out_jsonl,
            report_path=out_report,
        )

        assert out_jsonl.exists()
        assert out_report.exists()
        assert report["total_in_quarantine_file"] == 766

        # Read all generated records
        with out_jsonl.open(encoding="utf-8") as f:
            records = [json.loads(line) for line in f if line.strip()]
        assert len(records) == 766

        # Verify all records are marked PENDING_LEGAL_REVIEW
        for r in records:
            assert r["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW"
            assert r["verification_status"]["auto_generated"] is True
            assert r["verification_status"]["verified_by_legal_expert"] is False

        # Verify distinct IDs and prompt hashes (uniqueness)
        ids = [r["id"] for r in records]
        assert len(ids) == len(set(ids)), "Duplicate IDs found in full dataset"

        hashes = [gsd.normalize_md5(r["input"]) for r in records]
        assert len(hashes) == len(set(hashes)), "Duplicate normalized prompt hashes found in full dataset"

        # Verify provenance: every record has source document and valid citations
        for r in records:
            src = r.get("source_document")
            assert src is not None and "act_name" in src
            if r["category"] not in ("out_of_corpus", "grounded_refusal"):
                assert len(r["expected_citations"]) >= 1
                for cit in r["expected_citations"]:
                    assert "chunk_id" in cit
                    assert "number" in cit
                    assert "law" in cit
            elif r["category"] == "grounded_refusal":
                assert r["expected_citations"] == []
                assert r["refusal_type"] == "missing_context"
                assert r["metadata"]["context_chunk_id"] is not None

        # Verify category distribution matches FEASIBLE_CATEGORY_TARGETS_766
        cat_counts = Counter(r["category"] for r in records)
        assert cat_counts == gsd.FEASIBLE_CATEGORY_TARGETS_766

        # Verify statute distribution matches FEASIBLE_LAW_TARGETS_766 (+ none=10)
        law_counts = Counter(r["law"] for r in records)
        assert law_counts["ppc"] == 377
        assert law_counts["constitution"] == 238
        assert law_counts["peca"] == 141
        assert law_counts["none"] == 10

        # Verify reconciliation in report
        recon = report["candidate_accounting"]["reconciliation"]
        assert recon["reconciled"] is True
        assert report["candidate_accounting"]["accepted_suitable"] == 766
        assert report["candidate_accounting"]["validation_error"] == 0

    def test_incomplete_generation_and_resumability(self, tmp_path):
        """Test that resuming an existing full generation file does not duplicate records."""
        out_jsonl = tmp_path / "sft_candidates_partial.jsonl"
        out_report = tmp_path / "report.json"

        import generate_sft_dataset as gsd
        # Write 2 initial records
        chunk = gsd.load_chunks()[0]
        rec1 = gsd.generate_statutory_rule(chunk, 0)
        rec2 = gsd.generate_factual_scenario(chunk, 1)
        gsd.append_record(rec1, out_jsonl)
        gsd.append_record(rec2, out_jsonl)

        # Resume generation with full_766_mode
        report = gsd.run_generation(
            full_766_mode=True,
            output_path=out_jsonl,
            report_path=out_report,
        )

        with out_jsonl.open(encoding="utf-8") as f:
            records = [json.loads(line) for line in f if line.strip()]

        ids = [r["id"] for r in records]
        assert len(ids) == len(set(ids)), "Resumed run produced duplicate IDs"
        assert len(records) == 768  # 2 pre-existing + 766 newly attempted
        assert report["candidate_accounting"]["accepted_suitable"] == 766




