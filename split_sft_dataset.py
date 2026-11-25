#!/usr/bin/env python3
# Muhammad Ahmad, CMS 542432, BSCS-15-D
"""Stage 2: deterministic stratified train/validation split for the SFT dataset.

Inputs (never modified):
    review/sft_qwen_chatml_668.jsonl            ChatML records, each with a unique "id"
    review/sft_qwen_metadata_sidecar_668.jsonl  metadata sidecar, one record per id

Outputs (default directory: review/split/):
    sft_qwen_chatml_train.jsonl      sft_qwen_chatml_val.jsonl
    sft_qwen_metadata_train.jsonl    sft_qwen_metadata_val.jsonl
    split_manifest.json

Design notes
  * Records are written byte-for-byte as read (no re-serialisation), so every
    metadata field and every legal-review flag is preserved exactly.
  * Stratification: each category receives round(ratio * n) validation records
    (at least 1 when the category has >= 2 records). That quota is spread over the
    law sub-strata (ppc / constitution / peca / none) by largest remainder, so
    law mix is kept proportional inside each category. Nothing is discarded.
  * Randomness: one seeded random.Random per (category, law) stratum, keyed on
    the string "<seed>:<category>:<law>" over id-sorted members, so the split is
    independent of input line order and fully reproducible.
  * Category is read from the sidecar "category" field and is never altered.
  * Nothing here marks any record legally approved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_CATEGORIES = (
    "statutory_rule",
    "factual_scenario",
    "grounded_qa",
    "grounded_refusal",
    "multi_hop",
    "out_of_corpus",
)
DEFAULT_SEED = 42
DEFAULT_VAL_RATIO = 0.10

DEFAULT_CHATML = "review/sft_qwen_chatml_668.jsonl"
DEFAULT_METADATA = "review/sft_qwen_metadata_sidecar_668.jsonl"
DEFAULT_OUT_DIR = "review/split"

OUT_NAMES = {
    "chatml_train": "sft_qwen_chatml_train.jsonl",
    "chatml_val": "sft_qwen_chatml_val.jsonl",
    "metadata_train": "sft_qwen_metadata_train.jsonl",
    "metadata_val": "sft_qwen_metadata_val.jsonl",
    "manifest": "split_manifest.json",
}


class SplitError(Exception):
    """Raised for any malformed or inconsistent input. CLI exits with code 2."""


# --------------------------------------------------------------------------- #
# Reading
# --------------------------------------------------------------------------- #
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path: Path, label: str) -> list[tuple[int, str, dict]]:
    """Return [(line_no, raw_line_without_newline, parsed_object)]."""
    if not path.is_file():
        raise SplitError(f"{label}: file not found: {path}")
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # final newline
    # tolerate trailing blank lines only
    while lines and lines[-1].strip() == "":
        lines.pop()
    out = []
    for i, raw in enumerate(lines, start=1):
        if raw.endswith("\r"):
            raw = raw[:-1]
        if raw.strip() == "":
            raise SplitError(f"{label}: blank line at line {i}")
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise SplitError(f"{label}: invalid JSON at line {i}: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise SplitError(f"{label}: line {i} is not a JSON object")
        out.append((i, raw, obj))
    if not out:
        raise SplitError(f"{label}: file is empty: {path}")
    return out


def index_by_id(rows, label):
    idx, order = {}, []
    for line_no, raw, obj in rows:
        rid = obj.get("id")
        if not isinstance(rid, str) or not rid.strip():
            raise SplitError(f"{label}: line {line_no} has missing or non-string 'id'")
        if rid in idx:
            raise SplitError(
                f"{label}: duplicate id '{rid}' (lines {idx[rid][0]} and {line_no})"
            )
        idx[rid] = (line_no, raw, obj)
        order.append(rid)
    return idx, order


def load_pairs(chatml_path: Path, meta_path: Path):
    chat_rows = read_jsonl(chatml_path, "chatml")
    meta_rows = read_jsonl(meta_path, "metadata")
    chat_idx, chat_order = index_by_id(chat_rows, "chatml")
    meta_idx, _ = index_by_id(meta_rows, "metadata")

    only_chat = sorted(set(chat_idx) - set(meta_idx))
    only_meta = sorted(set(meta_idx) - set(chat_idx))
    if only_chat or only_meta:
        raise SplitError(
            "sidecar misalignment: "
            f"{len(only_chat)} id(s) only in chatml (e.g. {only_chat[:3]}), "
            f"{len(only_meta)} id(s) only in metadata (e.g. {only_meta[:3]})"
        )

    records = []
    for rid in chat_order:  # chatml order is the canonical order
        _, chat_raw, _ = chat_idx[rid]
        meta_line, meta_raw, meta_obj = meta_idx[rid]
        cat = meta_obj.get("category")
        if not isinstance(cat, str) or not cat:
            raise SplitError(f"metadata: line {meta_line} (id '{rid}') missing 'category'")
        if cat not in EXPECTED_CATEGORIES:
            raise SplitError(
                f"metadata: line {meta_line} (id '{rid}') has unexpected category "
                f"'{cat}'; expected one of {list(EXPECTED_CATEGORIES)}"
            )
        law = meta_obj.get("law")
        if not isinstance(law, str) or not law:
            raise SplitError(f"metadata: line {meta_line} (id '{rid}') missing 'law'")
        records.append(
            {"id": rid, "category": cat, "law": law,
             "chat_raw": chat_raw, "meta_raw": meta_raw, "meta": meta_obj}
        )
    return records


# --------------------------------------------------------------------------- #
# Splitting
# --------------------------------------------------------------------------- #
def _round_half_up(x: float) -> int:
    return int(x + 0.5)


def allocate_val_counts(strata_sizes: dict[str, int], category_total: int, ratio: float):
    """Distribute a category's validation quota across law strata."""
    if category_total < 2:
        return {law: 0 for law in strata_sizes}
    quota = max(1, _round_half_up(ratio * category_total))
    quota = min(quota, category_total - 1)  # category always keeps >= 1 train record

    raw = {law: quota * n / category_total for law, n in strata_sizes.items()}
    alloc = {law: int(raw[law]) for law in strata_sizes}
    # cap so every stratum of size >= 2 keeps at least one training record
    cap = {law: max(n - 1, 0) for law, n in strata_sizes.items()}
    alloc = {law: min(alloc[law], cap[law]) for law in alloc}

    def remaining():
        return quota - sum(alloc.values())

    # largest remainder, deterministic tie-break on law name
    while remaining() > 0:
        cands = [l for l in alloc if alloc[l] < cap[l]]
        if not cands:
            break
        cands.sort(key=lambda l: (-(raw[l] - alloc[l]), l))
        alloc[cands[0]] += 1
    # second pass: let singleton strata contribute if the category still needs val
    # records and would keep >= 1 training record overall
    if remaining() > 0:
        for law in sorted(strata_sizes, key=lambda l: (-strata_sizes[l], l)):
            if remaining() <= 0:
                break
            room = strata_sizes[law] - alloc[law]
            take = min(room, remaining())
            if take > 0 and sum(alloc.values()) + take <= category_total - 1:
                alloc[law] += take
    return alloc


def stratified_split(records, ratio: float, seed: int):
    """Return (val_id_set, strata_report). Pure function of ids/category/law."""
    by_cat_law: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        by_cat_law[r["category"]][r["law"]].append(r["id"])

    val_ids: set[str] = set()
    report = []
    for cat in sorted(by_cat_law):
        laws = by_cat_law[cat]
        sizes = {law: len(ids) for law, ids in laws.items()}
        total = sum(sizes.values())
        alloc = allocate_val_counts(sizes, total, ratio)
        for law in sorted(laws):
            ids = sorted(laws[law])
            rng = random.Random(f"{seed}:{cat}:{law}")
            rng.shuffle(ids)
            chosen = ids[: alloc[law]]
            val_ids.update(chosen)
            report.append({
                "category": cat, "law": law, "size": sizes[law],
                "val": alloc[law], "train": sizes[law] - alloc[law],
            })
    return val_ids, report


# --------------------------------------------------------------------------- #
# Manifest helpers
# --------------------------------------------------------------------------- #
def _status(meta: dict, *path) -> str:
    cur = meta
    for p in path:
        if not isinstance(cur, dict) or p not in cur:
            return "<missing>"
        cur = cur[p]
    return str(cur)


def review_status_counts(recs):
    keys = {
        "verification_status.review_status": ("verification_status", "review_status"),
        "verification_status.verified_by_legal_expert":
            ("verification_status", "verified_by_legal_expert"),
        "question_quality_status": ("question_quality_status",),
        "answer_grounding_status": ("answer_grounding_status",),
    }
    return {
        name: dict(sorted(Counter(_status(r["meta"], *p) for r in recs).items()))
        for name, p in keys.items()
    }


def _chunk_ids(meta: dict) -> list[str]:
    md = meta.get("metadata")
    if not isinstance(md, dict):
        return []
    ids = md.get("source_chunk_ids")
    if isinstance(ids, list):
        return [str(x) for x in ids]
    for k in ("context_chunk_id",):
        if isinstance(md.get(k), str):
            return [md[k]]
    return []


def provision_overlap_audit(train, val):
    """Audit only: how many val records share a source provision with train."""
    train_chunks = {c for r in train for c in _chunk_ids(r["meta"])}
    shared = [r for r in val if any(c in train_chunks for c in _chunk_ids(r["meta"]))]
    return {
        "note": "Audit only. Split is by record, not by provision, so the same "
                "statutory provision can appear in both partitions via different "
                "question types.",
        "val_records_sharing_a_provision_with_train": len(shared),
        "val_records_total": len(val),
        "by_category": dict(sorted(Counter(r["category"] for r in shared).items())),
    }


def dist(recs, key):
    return dict(sorted(Counter(r[key] for r in recs).items()))


def cross(recs):
    c = Counter((r["category"], r["law"]) for r in recs)
    out: dict[str, dict[str, int]] = {}
    for (cat, law), n in sorted(c.items()):
        out.setdefault(cat, {})[law] = n
    return out


def write_lines(path: Path, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        for ln in lines:
            fh.write(ln + "\n")


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
def run_split(chatml_path, meta_path, out_dir, seed=DEFAULT_SEED,
              val_ratio=DEFAULT_VAL_RATIO, benchmark_ids_path=None):
    chatml_path, meta_path, out_dir = Path(chatml_path), Path(meta_path), Path(out_dir)
    if not (0.0 < val_ratio < 1.0):
        raise SplitError(f"val_ratio must be in (0,1), got {val_ratio}")

    out_paths = {k: out_dir / v for k, v in OUT_NAMES.items()}
    for p in out_paths.values():
        for src in (chatml_path, meta_path):
            if p.resolve() == src.resolve():
                raise SplitError(f"refusing to overwrite input file: {src}")

    input_hashes_before = {str(chatml_path): sha256_file(chatml_path) if chatml_path.is_file() else None,
                           str(meta_path): sha256_file(meta_path) if meta_path.is_file() else None}

    records = load_pairs(chatml_path, meta_path)

    benchmark_overlap = None
    if benchmark_ids_path:
        bp = Path(benchmark_ids_path)
        if not bp.is_file():
            raise SplitError(f"benchmark id file not found: {bp}")
        bench = {ln.strip() for ln in bp.read_text(encoding="utf-8").splitlines() if ln.strip()}
        benchmark_overlap = sorted(bench & {r["id"] for r in records})
        if benchmark_overlap:
            raise SplitError(
                f"{len(benchmark_overlap)} training-pool id(s) appear in the final "
                f"benchmark id list (e.g. {benchmark_overlap[:3]}); aborting"
            )

    val_ids, strata_report = stratified_split(records, val_ratio, seed)
    train = [r for r in records if r["id"] not in val_ids]
    val = [r for r in records if r["id"] in val_ids]

    out_dir.mkdir(parents=True, exist_ok=True)
    write_lines(out_paths["chatml_train"], [r["chat_raw"] for r in train])
    write_lines(out_paths["chatml_val"], [r["chat_raw"] for r in val])
    write_lines(out_paths["metadata_train"], [r["meta_raw"] for r in train])
    write_lines(out_paths["metadata_val"], [r["meta_raw"] for r in val])

    # ---- post-write verification (re-read from disk) ---- #
    def ids_of(path, label):
        return [o["id"] for _, _, o in read_jsonl(path, label)]

    ct, cv = ids_of(out_paths["chatml_train"], "out chatml train"), ids_of(out_paths["chatml_val"], "out chatml val")
    mt, mv = ids_of(out_paths["metadata_train"], "out meta train"), ids_of(out_paths["metadata_val"], "out meta val")
    all_in = [r["id"] for r in records]

    checks = {
        "input_ids_unique": len(set(all_in)) == len(all_in),
        "train_val_id_overlap_count": len(set(ct) & set(cv)),
        "train_ids_unique": len(set(ct)) == len(ct),
        "val_ids_unique": len(set(cv)) == len(cv),
        "train_plus_val_equals_input": sorted(ct + cv) == sorted(all_in),
        "chatml_train_vs_metadata_train_same_ids_same_order": ct == mt,
        "chatml_val_vs_metadata_val_same_ids_same_order": cv == mv,
        "input_chatml_vs_metadata_same_id_set": True,  # enforced by load_pairs
        "no_records_dropped_or_added": len(ct) + len(cv) == len(records),
    }
    by_raw_chat = {r["id"]: r["chat_raw"] for r in records}
    by_raw_meta = {r["id"]: r["meta_raw"] for r in records}
    checks["output_lines_byte_identical_to_input"] = all(
        [ln for _, ln, _ in read_jsonl(out_paths[k], k)] ==
        [by_raw_chat[i] if k.startswith("chatml") else by_raw_meta[i] for i in ids]
        for k, ids in (("chatml_train", ct), ("chatml_val", cv),
                       ("metadata_train", mt), ("metadata_val", mv))
    )
    checks["benchmark_overlap_checked"] = benchmark_ids_path is not None
    checks["benchmark_overlap_count"] = len(benchmark_overlap) if benchmark_overlap is not None else None

    hard = ["input_ids_unique", "train_ids_unique", "val_ids_unique",
            "train_plus_val_equals_input",
            "chatml_train_vs_metadata_train_same_ids_same_order",
            "chatml_val_vs_metadata_val_same_ids_same_order",
            "no_records_dropped_or_added", "output_lines_byte_identical_to_input"]
    failed = [k for k in hard if not checks[k]] + (
        ["train_val_id_overlap_count"] if checks["train_val_id_overlap_count"] else [])
    if failed:
        raise SplitError(f"post-write integrity checks failed: {failed}")

    # ---- limitations ---- #
    limitations = []
    cat_counts = Counter(r["category"] for r in records)
    val_counts = Counter(r["category"] for r in val)
    for cat in EXPECTED_CATEGORIES:
        if cat_counts[cat] == 0:
            limitations.append(f"category '{cat}' has 0 records in input")
        elif val_counts[cat] == 0:
            limitations.append(f"category '{cat}' has {cat_counts[cat]} record(s); none in validation")
        elif val_counts[cat] < 5:
            limitations.append(
                f"category '{cat}' has only {val_counts[cat]} validation record(s) "
                f"(of {cat_counts[cat]}); metrics on it will be very noisy")
    for s in strata_report:
        if s["size"] >= 2 and s["val"] == 0:
            limitations.append(
                f"stratum ({s['category']}, {s['law']}) has {s['size']} records but 0 in validation")
        if s["size"] == 1:
            limitations.append(
                f"stratum ({s['category']}, {s['law']}) is a singleton; kept in train")

    manifest = {
        "stage": "stage2_split",
        "input": {
            "chatml_file": str(chatml_path),
            "metadata_file": str(meta_path),
            "record_count": len(records),
            "sha256": input_hashes_before,
        },
        "random_seed": seed,
        "target_val_ratio": val_ratio,
        "actual_val_ratio": round(len(val) / len(records), 6),
        "counts": {"train": len(train), "validation": len(val)},
        "category_distribution": {
            "input": dist(records, "category"),
            "train": dist(train, "category"),
            "validation": dist(val, "category"),
        },
        "law_distribution": {
            "input": dist(records, "law"),
            "train": dist(train, "law"),
            "validation": dist(val, "law"),
        },
        "category_by_law": {
            "input": cross(records), "train": cross(train), "validation": cross(val),
        },
        "strata": strata_report,
        "id_overlap_checks": {
            "train_val_overlap_count": checks["train_val_id_overlap_count"],
            "train_ids_unique": checks["train_ids_unique"],
            "val_ids_unique": checks["val_ids_unique"],
            "train_plus_val_equals_input": checks["train_plus_val_equals_input"],
            "benchmark_overlap_checked": checks["benchmark_overlap_checked"],
            "benchmark_overlap_count": checks["benchmark_overlap_count"],
        },
        "sidecar_alignment_checks": {
            "input_chatml_vs_metadata_same_id_set": checks["input_chatml_vs_metadata_same_id_set"],
            "train_same_ids_same_order": checks["chatml_train_vs_metadata_train_same_ids_same_order"],
            "validation_same_ids_same_order": checks["chatml_val_vs_metadata_val_same_ids_same_order"],
            "output_lines_byte_identical_to_input": checks["output_lines_byte_identical_to_input"],
        },
        "legal_review_status_counts": {
            "input": review_status_counts(records),
            "train": review_status_counts(train),
            "validation": review_status_counts(val),
            "note": "Reported verbatim from the sidecar. This script never changes "
                    "or sets any review/approval field.",
        },
        "provision_overlap_audit": provision_overlap_audit(train, val),
        "limitations": limitations,
        "outputs": {k: str(v) for k, v in out_paths.items()},
    }
    manifest["outputs_sha256"] = {
        k: sha256_file(out_paths[k]) for k in OUT_NAMES if k != "manifest"
    }
    with open(out_paths["manifest"], "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    # inputs must be untouched
    for p in (chatml_path, meta_path):
        if sha256_file(p) != input_hashes_before[str(p)]:
            raise SplitError(f"input file changed during run: {p}")
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chatml", default=DEFAULT_CHATML)
    ap.add_argument("--metadata", default=DEFAULT_METADATA)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--val-ratio", type=float, default=DEFAULT_VAL_RATIO)
    ap.add_argument("--benchmark-ids", default=None,
                    help="optional file of benchmark ids (one per line); abort on overlap")
    a = ap.parse_args(argv)
    try:
        m = run_split(a.chatml, a.metadata, a.out_dir, a.seed, a.val_ratio, a.benchmark_ids)
    except SplitError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"input={m['input']['record_count']} train={m['counts']['train']} "
          f"val={m['counts']['validation']} seed={m['random_seed']}")
    print(f"manifest: {m['outputs']['manifest']}")
    for lim in m["limitations"]:
        print(f"LIMITATION: {lim}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
