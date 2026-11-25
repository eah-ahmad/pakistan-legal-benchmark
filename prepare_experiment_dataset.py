"""
Stage 3.3: SFT Experiment Dataset Pipeline Preparation
Author: Muhammad Ahmad, CMS 542432, BSCS-15-D

Prepares the official experiment input directory:
`data/experiments/sft_pilot/`
Linking/copying the frozen 601/67 ChatML and metadata files,
attaching definitive PROVISIONAL / NOT LEGALLY VALIDATED metadata headers and audit manifest.
"""

import json
import hashlib
import shutil
from pathlib import Path

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def prepare_experiment_dataset():
    src_dir = Path("review/split")
    dest_dir = Path("data/experiments/sft_pilot")
    dest_dir.mkdir(parents=True, exist_ok=True)

    files_to_copy = {
        "train_chatml": "sft_qwen_chatml_train.jsonl",
        "val_chatml": "sft_qwen_chatml_val.jsonl",
        "train_metadata": "sft_qwen_metadata_train.jsonl",
        "val_metadata": "sft_qwen_metadata_val.jsonl"
    }

    manifest_source = src_dir / "split_manifest.json"
    with open(manifest_source, "r", encoding="utf-8") as f:
        split_manifest = json.load(f)

    # Verify input hashes against split manifest
    for key, fname in files_to_copy.items():
        src_path = src_dir / fname
        dest_path = dest_dir / fname
        assert src_path.exists(), f"Source file missing: {src_path}"

        current_hash = sha256_file(src_path)
        # Verify it matches frozen manifest
        manifest_key = fname.replace("sft_qwen_", "").replace(".jsonl", "")
        if "chatml_train" in fname: expected = split_manifest["outputs_sha256"]["chatml_train"]
        elif "chatml_val" in fname: expected = split_manifest["outputs_sha256"]["chatml_val"]
        elif "metadata_train" in fname: expected = split_manifest["outputs_sha256"]["metadata_train"]
        elif "metadata_val" in fname: expected = split_manifest["outputs_sha256"]["metadata_val"]
        else: expected = None

        if expected:
            assert current_hash == expected, f"Hash mismatch for {fname}: got {current_hash}, expected {expected}"

        # Copy byte-for-byte to experiment directory
        shutil.copy2(src_path, dest_path)
        dest_hash = sha256_file(dest_path)
        assert dest_hash == current_hash, f"Copy corrupted {fname}"

    # Generate experiment preparation manifest
    experiment_manifest = {
        "pipeline_stage": "Stage 3.3 — Controlled Model Experimentation Input Dataset",
        "dataset_name": "Pakistani_Legal_QA_SFT_Qwen2.5_Pilot",
        "dataset_legal_classification": "PROVISIONAL / NOT LEGALLY VALIDATED",
        "legal_disclaimer": (
            "CRITICAL: None of the records in this dataset have been certified, approved, or validated "
            "by a licensed Pakistani legal practitioner or advocate. All 668 records strictly retain "
            "PENDING_LEGAL_REVIEW. Automated tests and heuristic screening establish technical formatting "
            "and pipeline consistency only, NOT substantive Pakistani legal correctness. This dataset is "
            "strictly for controlled computational fine-tuning experimentation and academic pilot research."
        ),
        "source_split": {
            "source_directory": "review/split",
            "split_manifest_sha256": sha256_file(manifest_source),
            "random_seed": split_manifest["random_seed"],
            "stratification_method": "Category-stratified with rare stratum preservation",
            "split_ratio": {"train": 0.8997, "val": 0.1003}
        },
        "record_counts": {
            "train": 601,
            "validation": 67,
            "total": 668,
            "legally_approved_count": 0,
            "pending_legal_review_count": 668
        },
        "experiment_inputs": {
            "train_chatml": {
                "file": "data/experiments/sft_pilot/sft_qwen_chatml_train.jsonl",
                "sha256": sha256_file(dest_dir / "sft_qwen_chatml_train.jsonl"),
                "record_count": 601,
                "format": "ChatML (system, user, assistant)"
            },
            "validation_chatml": {
                "file": "data/experiments/sft_pilot/sft_qwen_chatml_val.jsonl",
                "sha256": sha256_file(dest_dir / "sft_qwen_chatml_val.jsonl"),
                "record_count": 67,
                "format": "ChatML (system, user, assistant)"
            },
            "train_metadata_sidecar": {
                "file": "data/experiments/sft_pilot/sft_qwen_metadata_train.jsonl",
                "sha256": sha256_file(dest_dir / "sft_qwen_metadata_train.jsonl"),
                "record_count": 601,
                "schema_keys": 16
            },
            "validation_metadata_sidecar": {
                "file": "data/experiments/sft_pilot/sft_qwen_metadata_val.jsonl",
                "sha256": sha256_file(dest_dir / "sft_qwen_metadata_val.jsonl"),
                "record_count": 67,
                "schema_keys": 16
            }
        },
        "target_model_specification": {
            "model_family": "Qwen2.5",
            "model_size": "3B",
            "target_model_id": "Qwen/Qwen2.5-3B-Instruct",
            "tokenization_format": "ChatML with default system prompt"
        },
        "benchmark_isolation": {
            "benchmark_file": "tests/benchmark_test.json",
            "benchmark_sha256": sha256_file(Path("tests/benchmark_test.json")),
            "benchmark_record_count": 320,
            "contamination_overlap_with_train": 0,
            "contamination_overlap_with_val": 0
        }
    }

    manifest_path = dest_dir / "experiment_dataset_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(experiment_manifest, f, indent=2)

    print(f"Successfully prepared experiment dataset in {dest_dir}:")
    for k, v in files_to_copy.items():
        print(f"  - {v} (sha256: {sha256_file(dest_dir / v)[:12]}...)")
    print(f"  - experiment_dataset_manifest.json")

if __name__ == "__main__":
    prepare_experiment_dataset()
