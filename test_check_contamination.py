# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
test_check_contamination.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Redirect inductor/dynamo/torch caches to workspace before importing torch/transformers
_LOCAL_CACHE = Path(__file__).resolve().parent / ".cache"
_LOCAL_CACHE.mkdir(parents=True, exist_ok=True)
(_LOCAL_CACHE / "inductor").mkdir(parents=True, exist_ok=True)
(_LOCAL_CACHE / "torch_ext").mkdir(parents=True, exist_ok=True)
os.environ["TORCHINDUCTOR_CACHE_DIR"] = str(_LOCAL_CACHE / "inductor")
os.environ["TORCH_EXTENSIONS_DIR"] = str(_LOCAL_CACHE / "torch_ext")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import csv
import json
import subprocess
import pytest

from check_contamination import (
    ContaminationChecker,
    SemanticEmbedder,
    compute_md5,
    export_quarantine_csv,
    export_summary_json,
    extract_benchmark_question,
    extract_sft_question,
    jaccard_8gram,
    normalize_text,
)


# --- Extraction Tests ---

def test_extract_standalone_sft():
    record = {
        "id": "train_001",
        "prompt_mode": "standalone",
        "instruction": "Analyze the legal scenario.",
        "input": "A person commits theft under Section 379 PPC. What is the penalty?",
        "output": "Three years imprisonment.",
    }
    q = extract_sft_question(record)
    assert q == "A person commits theft under Section 379 PPC. What is the penalty?"


def test_extract_grounded_sft_excludes_context():
    record = {
        "id": "train_002",
        "prompt_mode": "grounded",
        "instruction": "Answer from context only.",
        "input": "CONTEXT:\n[PECA Section 11 - Hate speech]\nWhoever prepares or disseminates information that advances sectarian hatred...\n\nQUESTION:\nWhat is the maximum penalty for hate speech under PECA?",
        "output": "Seven years imprisonment.",
    }
    q = extract_sft_question(record)
    assert q == "What is the maximum penalty for hate speech under PECA?"
    assert "CONTEXT:" not in q
    assert "Whoever prepares" not in q


def test_extract_benchmark_question():
    record = {
        "id": "test_001",
        "question": "What is the punishment for theft under Section 379 of PPC?",
        "options": {"A": "1 year", "B": "3 years", "C": "5 years", "D": "7 years"},
        "answer": "B",
    }
    q = extract_benchmark_question(record)
    assert q == "What is the punishment for theft under Section 379 of PPC?"


# --- Tier 1 & Tier 2 Matching Tests ---

def test_tier1_exact_match():
    checker = ContaminationChecker()
    train = [{"id": "tr1", "input": "Under Section 379 PPC what is punishment for theft"}]
    test = [{"id": "te1", "question": "Under Section 379 PPC what is punishment for theft"}]
    
    res = checker.run_check(train, test)
    assert len(res["tier1_exact_rejections"]) == 1
    assert res["tier1_exact_rejections"][0].train_id == "tr1"
    assert len(res["tier2_hash_rejections"]) == 0
    assert len(res["quarantined_pairs"]) == 0


def test_tier2_normalized_match():
    checker = ContaminationChecker()
    # Different punctuation, case, and extra whitespace
    train = [{"id": "tr1", "input": "  Under  SECTION 379, PPC: what is punishment for theft?  "}]
    test = [{"id": "te1", "question": "under section 379 ppc what is punishment for theft"}]
    
    res = checker.run_check(train, test)
    # Not exact string match (case and punctuation differ)
    assert len(res["tier1_exact_rejections"]) == 0
    # Matches under normalized MD5
    assert len(res["tier2_hash_rejections"]) == 1
    assert res["tier2_hash_rejections"][0].train_id == "tr1"
    assert len(res["quarantined_pairs"]) == 0


# --- Tier 3 8-Gram Jaccard Tests ---

def test_tier3_match_above_threshold():
    checker = ContaminationChecker(tier3_threshold=0.20)
    # Long sentences with substantial 8-gram overlap
    text_train = "a person knowingly fabricates false evidence intending to cause an innocent individual to be convicted of capital offence"
    text_test = "a person knowingly fabricates false evidence intending to cause an innocent accused to be convicted of capital crime"
    
    score = jaccard_8gram(text_train, text_test)
    assert score >= 0.20

    train = [{"id": "tr_lex", "input": text_train}]
    test = [{"id": "te_lex", "question": text_test}]
    res = checker.run_check(train, test)
    
    assert len(res["tier1_exact_rejections"]) == 0
    assert len(res["tier2_hash_rejections"]) == 0
    assert len(res["quarantined_pairs"]) == 1
    pair = res["quarantined_pairs"][0]
    assert pair.train_id == "tr_lex"
    assert "Tier 3 (8-gram Jaccard)" in pair.flagged_tiers
    assert pair.metric_scores["tier3_jaccard"] >= 0.20


def test_tier3_non_match_below_threshold():
    checker = ContaminationChecker(tier3_threshold=0.20)
    text_train = "under section 379 pakistan penal code theft is punishable with imprisonment up to three years"
    text_test = "under article 199 high court has jurisdiction to issue writs against unlawful detention of citizens"
    
    score = jaccard_8gram(text_train, text_test)
    assert score == 0.0

    train = [{"id": "tr_diff", "input": text_train}]
    test = [{"id": "te_diff", "question": text_test}]
    res = checker.run_check(train, test)
    
    assert len(res["tier1_exact_rejections"]) == 0
    assert len(res["tier2_hash_rejections"]) == 0
    assert len(res["quarantined_pairs"]) == 0


def test_short_questions_fewer_than_eight_tokens():
    # If question has fewer than 8 tokens, get_ngrams returns empty set and jaccard is safely 0.0
    text1 = "what is theft under ppc"  # 5 tokens
    text2 = "what is theft under pakistan law"  # 6 tokens
    score = jaccard_8gram(text1, text2)
    assert score == 0.0


# --- Tier 4 & Semantic Tests ---

def test_tier4_unavailable_model_reporting():
    # SemanticEmbedder without local model must report unavailable
    embedder = SemanticEmbedder(model_name_or_path="nonexistent/model/path")
    assert not embedder.is_available
    assert "unavailable" in embedder.status_message.lower()

    checker = ContaminationChecker(semantic_embedder=embedder)
    train = [{"id": "tr_sem", "input": "a distinct question for semantic testing"}]
    test = [{"id": "te_sem", "question": "another distinct question for semantic check"}]
    res = checker.run_check(train, test)
    assert "unavailable" in res["semantic_status"].lower()


def test_pair_deduplication_tier3_and_tier4():
    # Mock custom embedding function returning high similarity (0.90 >= 0.82)
    def mock_embed(t1, t2):
        return 0.90

    checker = ContaminationChecker(
        tier3_threshold=0.20,
        tier4_threshold=0.82,
        custom_embed_fn=mock_embed,
    )
    # Construct strings that trigger both Tier 3 (Jaccard >= 0.20) and Tier 4
    t1 = "a b c d e f g h i j k l m"
    t2 = "a b c d e f g h i j k l z"
    
    train = [{
        "id": "tr_both",
        "input": t1,
        "expected_citations": [{"chunk_id": "ppc-302"}],
    }]
    test = [{
        "id": "te_both",
        "question": t2,
        "expected_citations": [{"chunk_id": "ppc-302"}],
    }]
    res = checker.run_check(train, test)

    # Exactly 1 quarantined pair, with BOTH Tier 3 and Tier 4 recorded
    assert len(res["quarantined_pairs"]) == 1
    pair = res["quarantined_pairs"][0]
    assert pair.train_id == "tr_both"
    assert pair.test_id == "te_both"
    assert "Tier 3 (8-gram Jaccard)" in pair.flagged_tiers
    assert "Tier 4 (Semantic)" in pair.flagged_tiers
    assert pair.shared_citations == ["ppc-302"]


# --- Reporting & CLI Tests ---

def test_csv_and_json_report_generation(tmp_path):
    checker = ContaminationChecker()
    train = [{"id": "tr_q", "input": "one two three four five six seven eight nine ten"}]
    test = [{"id": "te_q", "question": "one two three four five six seven eight nine alpha"}]
    res = checker.run_check(train, test)

    csv_path = tmp_path / "quarantine.csv"
    json_path = tmp_path / "summary.json"

    export_quarantine_csv(res["quarantined_pairs"], csv_path)
    export_summary_json(res, json_path)

    assert csv_path.exists()
    assert json_path.exists()

    # Verify CSV format
    with csv_path.open("r", encoding="utf-8") as f:
        reader = list(csv.reader(f))
        assert len(reader) == 2  # Header + 1 record
        header = reader[0]
        assert "train_id" in header
        assert "flagged_tiers" in header
        assert "shared_citations" in header

    # Verify JSON format
    summary = json.loads(json_path.read_text(encoding="utf-8"))
    assert summary["dataset_counts"]["train_candidates"] == 1
    assert summary["quarantine"]["total_quarantined_pairs"] == 1
    assert summary["screening_status"] == "PASSED_WITH_QUARANTINE"


def test_cli_strict_mode(tmp_path):
    # Create synthetic SFT and test files
    train_file = tmp_path / "train.jsonl"
    test_file = tmp_path / "test.json"

    train_data = [
        {"id": "tr_exact", "input": "Exact matching legal question stem"},
        {"id": "tr_clean", "input": "Completely separate harmless question"},
    ]
    test_data = [
        {"id": "te_exact", "question": "Exact matching legal question stem"},
    ]

    with train_file.open("w", encoding="utf-8") as f:
        for item in train_data:
            f.write(json.dumps(item) + "\n")

    test_file.write_text(json.dumps(test_data), encoding="utf-8")

    q_csv = tmp_path / "quarantine.csv"
    s_json = tmp_path / "summary.json"

    # Run check_contamination.py without strict -> exit code 0
    cmd_normal = [
        sys.executable,
        "check_contamination.py",
        "--train", str(train_file),
        "--test", str(test_file),
        "--out-quarantine", str(q_csv),
        "--out-summary", str(s_json),
    ]
    res_normal = subprocess.run(cmd_normal, capture_output=True, text=True)
    assert res_normal.returncode == 0
    assert "Tier 1 Exact Matches    : 1 (Auto-Rejected)" in res_normal.stdout

    # Run with --strict -> exit code 1
    cmd_strict = cmd_normal + ["--strict"]
    res_strict = subprocess.run(cmd_strict, capture_output=True, text=True)
    assert res_strict.returncode == 1
    assert "STRICT MODE FAILURE" in res_strict.stdout


def test_unavailable_tier4_cannot_produce_passed_clean(tmp_path):
    """
    Verify that if Tier 4 is unavailable, a candidate set with no Tier 1-3 matches
    must be marked INCOMPLETE_SEMANTIC_UNAVAILABLE, never PASSED_CLEAN.
    """
    # Explicitly ensure semantic embedder is unavailable
    embedder = SemanticEmbedder(model_name_or_path="nonexistent_path")
    assert not embedder.is_available

    checker = ContaminationChecker(semantic_embedder=embedder)
    train = [{"id": "tr_clean_candidate", "input": "what are the elements of theft under section 378 ppc"}]
    test = [{"id": "te_clean_candidate", "question": "what is high court jurisdiction under article 199"}]

    res = checker.run_check(train, test)
    assert len(res["tier1_exact_rejections"]) == 0
    assert len(res["tier2_hash_rejections"]) == 0
    assert len(res["quarantined_pairs"]) == 0
    assert res["semantic_available"] is False

    json_path = tmp_path / "summary_incomplete.json"
    export_summary_json(res, json_path)

    summary = json.loads(json_path.read_text(encoding="utf-8"))
    assert summary["screening_status"] == "INCOMPLETE_SEMANTIC_UNAVAILABLE"
    assert "warning" in summary
    assert "Tier 4 dense semantic screening could not execute" in summary["warning"]

