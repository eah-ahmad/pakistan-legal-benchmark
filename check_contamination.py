# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""
check_contamination.py

Four-tier contamination screening tool for Pakistani Legal QA SFT training candidates
against evaluation benchmarks (e.g., tests/staged_benchmark_dev.json or tests/benchmark_test.json).

Tiers:
  - Tier 1: Exact text match (case-sensitive stripped). Automatic rejection.
  - Tier 2: Normalized hash match (MD5 of lowercase, punctuation-stripped, whitespace-collapsed). Automatic rejection.
  - Tier 3: Lexical 8-gram Jaccard similarity. Threshold: >= 0.20. Quarantined for human review.
  - Tier 4: Dense semantic embedding cosine similarity. Threshold: >= 0.82. Quarantined for human review.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple


# --- Normalization and Tokenization ---

def normalize_text(text: str) -> str:
    """Lowercase, strip non-alphanumeric punctuation, and collapse whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def compute_md5(text: str) -> str:
    """Return MD5 hexdigest of normalized text."""
    return hashlib.md5(normalize_text(text).encode("utf-8")).hexdigest()


def tokenize_words(text: str) -> List[str]:
    """Tokenize normalized text into clean word tokens."""
    norm = normalize_text(text)
    return norm.split() if norm else []


def get_ngrams(tokens: List[str], n: int = 8) -> Set[Tuple[str, ...]]:
    """Return unique n-grams from a list of tokens. If tokens < n, returns empty set."""
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def jaccard_8gram(text1: str, text2: str) -> float:
    """
    Compute 8-gram Jaccard similarity:
    Intersection of unique word 8-grams divided by their union.
    If either question has fewer than 8 tokens, returns 0.0.
    """
    tokens1 = tokenize_words(text1)
    tokens2 = tokenize_words(text2)

    ng1 = get_ngrams(tokens1, 8)
    ng2 = get_ngrams(tokens2, 8)

    if not ng1 or not ng2:
        return 0.0

    intersection = len(ng1 & ng2)
    union = len(ng1 | ng2)
    if union == 0:
        return 0.0
    return intersection / union


# --- Semantic Similarity Interface ---

class SemanticEmbedder:
    """
    Wrapper for semantic embedding model.
    Checks for available local sentence transformer or embedding pipeline.
    Does not download models or call external networks.
    """

    def __init__(self, model_name_or_path: Optional[str] = None):
        self.model_name_or_path = model_name_or_path
        self._model = None
        self._status = "UNINITIALIZED"
        self._embedding_cache: Dict[str, Any] = {}
        self._load_local_model()

    def _load_local_model(self) -> None:
        try:
            import os
            # Ensure torch inductor/extensions cache dirs are in local workspace if not already set
            os.environ.setdefault("TORCHINDUCTOR_CACHE_DIR", str(Path.cwd() / ".cache" / "inductor"))
            os.environ.setdefault("TORCH_EXTENSIONS_DIR", str(Path.cwd() / ".cache" / "torch_ext"))

            import sentence_transformers
            # If path specified and exists locally
            if self.model_name_or_path and Path(self.model_name_or_path).exists():
                self._model = sentence_transformers.SentenceTransformer(
                    str(self.model_name_or_path),
                    local_files_only=True,
                )
                self._status = "AVAILABLE_LOCAL"
            else:
                self._status = "UNAVAILABLE_NO_LOCAL_WEIGHTS"
        except ImportError:
            self._status = "UNAVAILABLE_NO_LIBRARY"

    @property
    def is_available(self) -> bool:
        return self._model is not None

    @property
    def status_message(self) -> str:
        if self._status == "AVAILABLE_LOCAL":
            return "Local embedding model loaded successfully."
        elif self._status == "UNAVAILABLE_NO_LIBRARY":
            return "Semantic model unavailable: sentence_transformers library is not installed in the local environment."
        elif self._status == "UNAVAILABLE_NO_LOCAL_WEIGHTS":
            return "Semantic model unavailable: no local offline embedding model weights found on disk."
        return f"Semantic model unavailable: {self._status}"

    def get_embedding(self, text: str) -> Any:
        if not self.is_available:
            raise RuntimeError(self.status_message)
        if text not in self._embedding_cache:
            self._embedding_cache[text] = self._model.encode(text)
        return self._embedding_cache[text]

    def compute_similarity(self, text1: str, text2: str) -> float:
        v1 = self.get_embedding(text1)
        v2 = self.get_embedding(text2)
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)


# --- Extraction Logic ---

def extract_sft_question(record: Dict[str, Any]) -> str:
    """
    Extract the isolated question stem from an SFT record.
    - If prompt_mode is 'grounded' (or 'input' contains 'QUESTION:'), extract after 'QUESTION:'.
    - Otherwise, extract the raw 'input' string.
    - Excludes instructions, context blocks, outputs, and metadata.
    """
    raw_input = record.get("input", "")
    if not isinstance(raw_input, str):
        return ""

    # Check for grounded context format: CONTEXT:\n...\n\nQUESTION:\n...
    if "QUESTION:" in raw_input:
        parts = raw_input.split("QUESTION:", 1)
        return parts[1].strip()

    return raw_input.strip()


def extract_benchmark_question(record: Dict[str, Any]) -> str:
    """Extract isolated question stem from a benchmark question record."""
    q = record.get("question", "")
    return q.strip() if isinstance(q, str) else ""


def extract_citations(record: Dict[str, Any]) -> Set[str]:
    """Extract set of chunk IDs or section identifiers from expected_citations."""
    citations = set()
    raw = record.get("expected_citations", [])
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                cid = item.get("chunk_id") or f"{item.get('law', '')}-{item.get('number', '')}"
                if cid.strip("-"):
                    citations.add(cid.strip("-"))
            elif isinstance(item, str):
                citations.add(item)
    return citations


# --- Quarantine & Match Data Structures ---

@dataclass
class RejectionRecord:
    train_id: str
    test_id: str
    tier: str  # "Tier 1 (Exact)" or "Tier 2 (Normalized)"
    train_text: str
    test_text: str


@dataclass
class QuarantineRecord:
    train_id: str
    test_id: str
    flagged_tiers: List[str]  # e.g. ["Tier 3 (8-gram Jaccard)", "Tier 4 (Semantic)"]
    metric_scores: Dict[str, float]  # e.g. {"tier3_jaccard": 0.25, "tier4_cosine": 0.85}
    train_text: str
    test_text: str
    shared_citations: List[str]
    human_review_status: str = "PENDING_REVIEW"
    reviewer_notes: str = ""


# --- Main Engine ---

class ContaminationChecker:
    def __init__(
        self,
        tier3_threshold: float = 0.20,
        tier4_threshold: float = 0.82,
        semantic_embedder: Optional[SemanticEmbedder] = None,
        custom_embed_fn: Optional[Callable[[str, str], float]] = None,
    ):
        self.tier3_threshold = tier3_threshold
        self.tier4_threshold = tier4_threshold
        self.semantic_embedder = semantic_embedder or SemanticEmbedder()
        self.custom_embed_fn = custom_embed_fn

    def run_check(
        self,
        train_records: List[Dict[str, Any]],
        test_records: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Run four-tier contamination check.
        Returns summary dictionary with detailed results.
        """
        exact_rejections: List[RejectionRecord] = []
        hash_rejections: List[RejectionRecord] = []
        # Keyed by (train_id, test_id) to deduplicate pairs flagged across multiple tiers
        quarantine_map: Dict[Tuple[str, str], QuarantineRecord] = {}

        # Prepare test items
        prepared_test = []
        for test in test_records:
            tid = str(test.get("id", "unknown_test_id"))
            raw_q = extract_benchmark_question(test)
            norm_q = normalize_text(raw_q)
            md5_q = compute_md5(raw_q)
            cits = extract_citations(test)
            prepared_test.append({
                "id": tid,
                "raw": raw_q,
                "norm": norm_q,
                "md5": md5_q,
                "citations": cits,
            })

        # Process each train item
        for train in train_records:
            tr_id = str(train.get("id", "unknown_train_id"))
            tr_raw = extract_sft_question(train)
            tr_norm = normalize_text(tr_raw)
            tr_md5 = compute_md5(tr_raw)
            tr_cits = extract_citations(train)

            train_rejected = False

            for test in prepared_test:
                t_id = test["id"]
                t_raw = test["raw"]
                t_norm = test["norm"]
                t_md5 = test["md5"]
                t_cits = test["citations"]

                # Tier 1: Exact text match
                if tr_raw and t_raw and tr_raw.strip() == t_raw.strip():
                    exact_rejections.append(RejectionRecord(
                        train_id=tr_id,
                        test_id=t_id,
                        tier="Tier 1 (Exact)",
                        train_text=tr_raw,
                        test_text=t_raw,
                    ))
                    train_rejected = True
                    # An exact match is inherently also a hash match; do not check further tiers for this test item
                    continue

                # Tier 2: Normalized hash match
                if tr_md5 and t_md5 and tr_md5 == t_md5:
                    hash_rejections.append(RejectionRecord(
                        train_id=tr_id,
                        test_id=t_id,
                        tier="Tier 2 (Normalized)",
                        train_text=tr_raw,
                        test_text=t_raw,
                    ))
                    train_rejected = True
                    continue

                # If candidate is auto-rejected against this test item, skip quarantine checks for this pair
                # Tier 3: Lexical 8-gram Jaccard
                t3_score = jaccard_8gram(tr_raw, t_raw)
                flag_t3 = t3_score >= self.tier3_threshold

                # Tier 4: Dense Semantic Cosine Similarity
                t4_score = 0.0
                flag_t4 = False
                if self.custom_embed_fn is not None:
                    t4_score = self.custom_embed_fn(tr_raw, t_raw)
                    flag_t4 = t4_score >= self.tier4_threshold
                elif self.semantic_embedder.is_available:
                    t4_score = self.semantic_embedder.compute_similarity(tr_raw, t_raw)
                    flag_t4 = t4_score >= self.tier4_threshold

                # Record quarantine if flagged by Tier 3 or Tier 4
                if flag_t3 or flag_t4:
                    pair_key = (tr_id, t_id)
                    shared = sorted(list(tr_cits & t_cits))
                    if pair_key not in quarantine_map:
                        quarantine_map[pair_key] = QuarantineRecord(
                            train_id=tr_id,
                            test_id=t_id,
                            flagged_tiers=[],
                            metric_scores={},
                            train_text=tr_raw,
                            test_text=t_raw,
                            shared_citations=shared,
                        )

                    rec = quarantine_map[pair_key]
                    if flag_t3 and "Tier 3 (8-gram Jaccard)" not in rec.flagged_tiers:
                        rec.flagged_tiers.append("Tier 3 (8-gram Jaccard)")
                        rec.metric_scores["tier3_jaccard"] = round(t3_score, 4)
                    if flag_t4 and "Tier 4 (Semantic)" not in rec.flagged_tiers:
                        rec.flagged_tiers.append("Tier 4 (Semantic)")
                        rec.metric_scores["tier4_cosine"] = round(t4_score, 4)

        semantic_available = (self.custom_embed_fn is not None or self.semantic_embedder.is_available)
        semantic_status = (
            "AVAILABLE"
            if semantic_available
            else self.semantic_embedder.status_message
        )

        return {
            "train_total": len(train_records),
            "test_total": len(test_records),
            "tier1_exact_rejections": exact_rejections,
            "tier2_hash_rejections": hash_rejections,
            "quarantined_pairs": list(quarantine_map.values()),
            "semantic_status": semantic_status,
            "semantic_available": semantic_available,
            "tier3_threshold": self.tier3_threshold,
            "tier4_threshold": self.tier4_threshold,
        }


# --- Output Formatting & File Writing ---

def export_quarantine_csv(quarantined_pairs: List[QuarantineRecord], output_path: Path) -> None:
    """Export quarantined pairs to CSV for human legal review."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "train_id",
            "test_id",
            "flagged_tiers",
            "metric_scores",
            "train_text",
            "test_text",
            "shared_citations",
            "human_review_status",
            "reviewer_notes",
        ])
        for q in quarantined_pairs:
            tiers_str = "; ".join(q.flagged_tiers)
            scores_str = "; ".join(f"{k}={v}" for k, v in q.metric_scores.items())
            citations_str = "; ".join(q.shared_citations)
            writer.writerow([
                q.train_id,
                q.test_id,
                tiers_str,
                scores_str,
                q.train_text,
                q.test_text,
                citations_str,
                q.human_review_status,
                q.reviewer_notes,
            ])


def export_summary_json(results: Dict[str, Any], output_path: Path) -> None:
    """Export machine-readable summary JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tier1 = results["tier1_exact_rejections"]
    tier2 = results["tier2_hash_rejections"]
    quarantined = results["quarantined_pairs"]

    # Count unique train IDs rejected
    rejected_train_ids = set()
    for r in tier1:
        rejected_train_ids.add(r.train_id)
    for r in tier2:
        rejected_train_ids.add(r.train_id)

    quarantined_train_ids = {q.train_id for q in quarantined}
    semantic_available = results.get("semantic_available", False)

    if tier1 or tier2:
        screening_status = "FAILED_CONTAMINATION"
    elif quarantined:
        screening_status = "PASSED_WITH_QUARANTINE"
    elif not semantic_available:
        screening_status = "INCOMPLETE_SEMANTIC_UNAVAILABLE"
    else:
        screening_status = "PASSED_CLEAN"

    summary = {
        "dataset_counts": {
            "train_candidates": results["train_total"],
            "test_benchmarks": results["test_total"],
        },
        "rejections": {
            "tier1_exact_match_count": len(tier1),
            "tier2_hash_match_count": len(tier2),
            "total_rejected_train_examples": len(rejected_train_ids),
        },
        "quarantine": {
            "total_quarantined_pairs": len(quarantined),
            "unique_quarantined_train_examples": len(quarantined_train_ids),
            "tier3_flags_count": sum(1 for q in quarantined if any("Tier 3" in t for t in q.flagged_tiers)),
            "tier4_flags_count": sum(1 for q in quarantined if any("Tier 4" in t for t in q.flagged_tiers)),
        },
        "thresholds": {
            "tier3_8gram_jaccard": results["tier3_threshold"],
            "tier4_semantic_cosine": results["tier4_threshold"],
        },
        "semantic_model_status": results["semantic_status"],
        "semantic_available": semantic_available,
        "screening_status": screening_status,
    }

    if not semantic_available and screening_status != "FAILED_CONTAMINATION":
        summary["warning"] = (
            "WARNING: Tier 4 dense semantic screening could not execute because the required "
            "embedding model or dependencies are unavailable. The screening status is marked "
            "INCOMPLETE_SEMANTIC_UNAVAILABLE. Do not treat this dataset as completely clean until "
            "Tier 4 has been run in an environment with sentence_transformers or offline weights."
        )

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)


# --- File Loaders ---

def load_sft_jsonl(path: Path) -> List[Dict[str, Any]]:
    records = []
    if not path.exists():
        raise FileNotFoundError(f"SFT JSONL file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON at line {line_num} in {path}: {e}")
    return records


def load_benchmark_json(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Benchmark JSON file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    elif isinstance(data, dict) and "questions" in data:
        return data["questions"]
    else:
        raise ValueError(f"Unrecognized benchmark format in {path}. Expected list or dict with 'questions'.")


# --- CLI Parser ---

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Four-tier contamination screening between SFT training data and evaluation benchmarks."
    )
    parser.add_argument("--train", required=True, type=Path, help="Path to SFT JSONL training file.")
    parser.add_argument("--test", required=True, type=Path, help="Path to benchmark JSON evaluation file.")
    parser.add_argument(
        "--out-quarantine",
        type=Path,
        default=Path("review/contamination_quarantine.csv"),
        help="Path to write CSV quarantine report (default: review/contamination_quarantine.csv).",
    )
    parser.add_argument(
        "--out-summary",
        type=Path,
        default=Path("review/contamination_summary.json"),
        help="Path to write JSON summary report (default: review/contamination_summary.json).",
    )
    parser.add_argument(
        "--tier3-jaccard",
        type=float,
        default=0.20,
        help="Tier 3 8-gram Jaccard similarity threshold (default: 0.20).",
    )
    parser.add_argument(
        "--tier4-cosine",
        type=float,
        default=0.82,
        help="Tier 4 dense semantic cosine similarity threshold (default: 0.82).",
    )
    parser.add_argument(
        "--model-path",
        type=str,
        default=None,
        help="Path or name of local offline SentenceTransformer model (e.g. models/all-MiniLM-L6-v2).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 if any Tier 1 (exact) or Tier 2 (hash) match is found.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    print("=" * 70)
    print("LEGAL QA CONTAMINATION SCREENING ENGINE")
    print("=" * 70)
    print(f"Train File       : {args.train}")
    print(f"Benchmark File   : {args.test}")
    print(f"Tier 3 Threshold : {args.tier3_jaccard} (8-gram Jaccard)")
    print(f"Tier 4 Threshold : {args.tier4_cosine} (Dense Cosine)")
    print(f"Strict Mode      : {args.strict}")
    print("-" * 70)

    try:
        train_records = load_sft_jsonl(args.train)
        test_records = load_benchmark_json(args.test)
    except Exception as e:
        print(f"ERROR: Failed to load input files: {e}", file=sys.stderr)
        return 2

    semantic_embedder = SentenceTransformerComparator(model_name_or_path=args.model_path) if args.model_path else None
    checker = ContaminationChecker(
        tier3_threshold=args.tier3_jaccard,
        tier4_threshold=args.tier4_cosine,
        semantic_embedder=semantic_embedder,
    )

    results = checker.run_check(train_records, test_records)

    # Print results to console
    tier1 = results["tier1_exact_rejections"]
    tier2 = results["tier2_hash_rejections"]
    quarantined = results["quarantined_pairs"]

    print(f"Loaded Train Records    : {results['train_total']}")
    print(f"Loaded Benchmark Records: {results['test_total']}")
    print(f"Tier 1 Exact Matches    : {len(tier1)} (Auto-Rejected)")
    print(f"Tier 2 Hash Matches     : {len(tier2)} (Auto-Rejected)")
    print(f"Quarantined Pairs       : {len(quarantined)} (Routed to Review)")
    print(f"Semantic Model Status   : {results['semantic_status']}")
    if not results.get("semantic_available", False) and not (tier1 or tier2):
        print("WARNING: Tier 4 dense semantic screening is UNAVAILABLE. Screening status is INCOMPLETE_SEMANTIC_UNAVAILABLE.")
        print("         Do not assume zero contamination without completing semantic embedding review.")

    # Export reports
    export_quarantine_csv(quarantined, args.out_quarantine)
    export_summary_json(results, args.out_summary)

    print("-" * 70)
    print(f"Quarantine CSV written to : {args.out_quarantine}")
    print(f"Summary JSON written to   : {args.out_summary}")
    print("=" * 70)

    if args.strict and (tier1 or tier2):
        print(f"STRICT MODE FAILURE: Detected {len(tier1) + len(tier2)} rejected contamination matches.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
