"""
Tests for Stage 3.3: Experiment Dataset Pipeline & Invariant Validation
Author: Muhammad Ahmad, CMS 542432, BSCS-15-D
"""

import json
import hashlib
from pathlib import Path
import pytest

EXP_DIR = Path("data/experiments/sft_pilot")
TRAIN_CHATML = EXP_DIR / "sft_qwen_chatml_train.jsonl"
VAL_CHATML = EXP_DIR / "sft_qwen_chatml_val.jsonl"
TRAIN_META = EXP_DIR / "sft_qwen_metadata_train.jsonl"
VAL_META = EXP_DIR / "sft_qwen_metadata_val.jsonl"
EXP_MANIFEST = EXP_DIR / "experiment_dataset_manifest.json"
BENCHMARK_PATH = Path("tests/benchmark_test.json")

FROZEN_SPLIT_MANIFEST = Path("review/split/split_manifest.json")

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def test_experiment_files_exist():
    assert TRAIN_CHATML.exists(), f"Missing {TRAIN_CHATML}"
    assert VAL_CHATML.exists(), f"Missing {VAL_CHATML}"
    assert TRAIN_META.exists(), f"Missing {TRAIN_META}"
    assert VAL_META.exists(), f"Missing {VAL_META}"
    assert EXP_MANIFEST.exists(), f"Missing {EXP_MANIFEST}"

def test_record_counts_and_separation():
    train_chatml = [json.loads(l) for l in open(TRAIN_CHATML, encoding="utf-8") if l.strip()]
    val_chatml = [json.loads(l) for l in open(VAL_CHATML, encoding="utf-8") if l.strip()]
    train_meta = [json.loads(l) for l in open(TRAIN_META, encoding="utf-8") if l.strip()]
    val_meta = [json.loads(l) for l in open(VAL_META, encoding="utf-8") if l.strip()]

    assert len(train_chatml) == 601
    assert len(val_chatml) == 67
    assert len(train_meta) == 601
    assert len(val_meta) == 67

    train_ids = {r["id"] for r in train_meta}
    val_ids = {r["id"] for r in val_meta}

    assert len(train_ids) == 601, "Train IDs not unique"
    assert len(val_ids) == 67, "Val IDs not unique"
    assert train_ids.isdisjoint(val_ids), "Train and validation overlap detected!"

def test_chatml_formatting():
    for fpath in (TRAIN_CHATML, VAL_CHATML):
        records = [json.loads(l) for l in open(fpath, encoding="utf-8") if l.strip()]
        for r in records:
            assert "messages" in r
            msgs = r["messages"]
            assert len(msgs) == 3
            assert msgs[0]["role"] == "system" and msgs[0]["content"].strip()
            assert msgs[1]["role"] == "user" and msgs[1]["content"].strip()
            assert msgs[2]["role"] == "assistant" and msgs[2]["content"].strip()

def test_sidecar_alignment_and_schema():
    for chat_path, meta_path in [(TRAIN_CHATML, TRAIN_META), (VAL_CHATML, VAL_META)]:
        chat_recs = [json.loads(l) for l in open(chat_path, encoding="utf-8") if l.strip()]
        meta_recs = [json.loads(l) for l in open(meta_path, encoding="utf-8") if l.strip()]
        assert len(chat_recs) == len(meta_recs)

        for c, m in zip(chat_recs, meta_recs):
            # Verify 16 schema keys
            assert len(m.keys()) == 16
            # Verify legal review status is strictly preserved as pending
            assert m["verification_status"]["review_status"] == "PENDING_LEGAL_REVIEW"
            assert m["verification_status"]["verified_by_legal_expert"] is False

def test_hashes_match_frozen_stage2_split():
    with open(FROZEN_SPLIT_MANIFEST, "r", encoding="utf-8") as f:
        sm = json.load(f)

    expected = sm["outputs_sha256"]
    assert sha256_file(TRAIN_CHATML) == expected["chatml_train"]
    assert sha256_file(VAL_CHATML) == expected["chatml_val"]
    assert sha256_file(TRAIN_META) == expected["metadata_train"]
    assert sha256_file(VAL_META) == expected["metadata_val"]

def test_benchmark_isolation():
    bench = json.load(open(BENCHMARK_PATH, encoding="utf-8"))
    bench_questions = {q["question"].strip().lower() for q in bench}

    train_chatml = [json.loads(l) for l in open(TRAIN_CHATML, encoding="utf-8") if l.strip()]
    val_chatml = [json.loads(l) for l in open(VAL_CHATML, encoding="utf-8") if l.strip()]

    train_users = {r["messages"][1]["content"].strip().lower() for r in train_chatml}
    val_users = {r["messages"][1]["content"].strip().lower() for r in val_chatml}

    assert bench_questions.isdisjoint(train_users), "Benchmark contamination in training set!"
    assert bench_questions.isdisjoint(val_users), "Benchmark contamination in validation set!"

def test_manifest_provisional_label():
    m = json.load(open(EXP_MANIFEST, encoding="utf-8"))
    assert m["dataset_legal_classification"] == "PROVISIONAL / NOT LEGALLY VALIDATED"
    assert m["record_counts"]["legally_approved_count"] == 0
    assert m["record_counts"]["pending_legal_review_count"] == 668
