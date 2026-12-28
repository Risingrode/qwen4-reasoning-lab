#!/usr/bin/env python3
"""Build the 100,000-problem evaluation suite: the four official test sets plus seven pools from the
same benchmarks' own train/val/test splits and MetaMathQA, decontaminated against the official sets.

  gsm8k, math500, arc_challenge, logiqa  the official test sets, as scripts/fetch_eval_sets.py builds them
  gsm8k_train    openai/gsm8k train, decontaminated          svamp   ChilleD/SVAMP train+test
  math_train     MATH-lighteval train                         mawps   MU-NLPC/Calc-mawps train+val+test
  math_rest      MATH-lighteval test, the part MATH-500 does not cover (500 kept)
  aqua           deepmind/aqua_rat test+validation
  metalmath      meta-math/MetaMathQA, sampled to fill exactly to 100,000 (seed 3407)

Every pool is normalised, de-duplicated, decontaminated against the four official test sets (exact
problem hash plus 13-gram overlap, qwen4lab.data.decontaminate) and de-duplicated against the rest of
the suite; every source is pinned to a revision. The metalmath fill is a stratified draw over the
type field, so the suite keeps the shape of its source instead of its first N rows.

  python3 scripts/build_eval_100k.py                     # writes data/processed/eval_*.jsonl + manifest
  python3 scripts/build_eval_100k.py --audit results/data-audit-100k

Needs the datasets library and network access to huggingface.co (the metalmath file is 395 MB).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from qwen4lab.data import (decontaminate, dedupe, norm_arc, norm_aqua, norm_gsm8k, norm_logiqa,
                           norm_math, norm_math500, norm_mawps, norm_metalmath, norm_svamp,
                           stratified_sample, text_hash, to_training_row)

TOTAL = 100_000
SEED = 3407
NGRAM = 13
MATH_REST_N = 500
OFFICIAL = ("gsm8k", "math500", "arc_challenge", "logiqa")
# set name -> (dataset, config, splits, revision); metalmath is a JSON file rather than a parquet repo
SOURCES = {
    "gsm8k_train": {"path": "openai/gsm8k", "name": "main", "splits": ["train"],
                    "revision": "740312add88f781978c0658806c59bc2815b9866"},
    "math_train": {"path": "SevenAIGmbH/MATH-lighteval", "name": "default", "splits": ["train"],
                   "revision": "0530c78699ea5e8eb5530600900e1f328b48acad"},
    "math_rest": {"path": "SevenAIGmbH/MATH-lighteval", "name": "default", "splits": ["test"],
                  "revision": "0530c78699ea5e8eb5530600900e1f328b48acad"},
    "svamp": {"path": "ChilleD/SVAMP", "splits": ["train", "test"],
              "revision": "5e0bf1e5e7c0e9c4bc39180d224f41f3f801b7ef"},
    "mawps": {"path": "MU-NLPC/Calc-mawps", "splits": ["train", "validation", "test"],
              "revision": "38c10053efeafd20ab6ff4e08c3ec17de26c19b7"},
    "aqua": {"path": "deepmind/aqua_rat", "splits": ["test", "validation"],
             "revision": "33301c6a050c96af81f63cad5562cb5363e88971"},
    "metalmath": {"path": "meta-math/MetaMathQA", "file": "MetaMathQA-395K.json",
                  "revision": "aa4f34d3d2d3231299b5b03d9b3e5a20da45aa18"},
}
NORM = {
    "gsm8k_train": lambda r, i, split: norm_gsm8k(r, i, "train"),
    "math_train": lambda r, i, split: norm_math(r, i, "train", source="math"),
    "math_rest": lambda r, i, split: norm_math(r, i, "rest", source="math"),
    "svamp": lambda r, i, split: norm_svamp(r, i),
    "mawps": lambda r, i, split: norm_mawps(r, i),
    "aqua": lambda r, i, split: norm_aqua(r, i, split),
    "metalmath": lambda r, i, split: norm_metalmath(r, i),
}
# the order pools are cleaned in; a problem already in the suite stays with the earlier pool
POOL_ORDER = ("gsm8k_train", "math_train", "svamp", "mawps", "aqua")


def load_pool(name: str) -> list[tuple[str, dict]]:
    """(split tag, row) pairs of one source pool, at its pinned revision."""
    spec = SOURCES[name]
    from datasets import load_dataset
    if "file" in spec:
        from huggingface_hub import hf_hub_download
        path = hf_hub_download(spec["path"], spec["file"], revision=spec["revision"], repo_type="dataset")
        rows = json.loads(Path(path).read_text("utf-8"))
        return [("train", r) for r in rows]
    kw = {k: spec[k] for k in ("name", "revision") if k in spec}
    d = load_dataset(spec["path"], **kw)
    return [(split, r) for split in spec["splits"] for r in d[split]]


def normalise(name: str, pairs: list[tuple[str, dict]]) -> tuple[list[dict], int]:
    fn, exs = NORM[name], []
    for i, (split, r) in enumerate(pairs):
        ex = fn(r, i, split)
        if ex is None:
            continue
        exs.append(ex)
    return exs, len(pairs) - len(exs)


def clean_pool(exs: list[dict], test_sets: dict, seen: set) -> tuple[list[dict], dict]:
    """Dedupe, decontaminate against the official test sets, and drop problems the suite already holds."""
    exs, dups = dedupe(exs)
    test_hashes = {text_hash(r["problem"]) for rows in test_sets.values() for r in rows}
    exact = sum(1 for e in exs if text_hash(e["problem"]) in test_hashes)
    kept, dropped = decontaminate(exs, test_sets, NGRAM)
    cross = [e for e in kept if text_hash(e["problem"]) not in seen]
    for e in cross:
        seen.add(text_hash(e["problem"]))
    stats = {"rows": len(exs) + dups, "duplicates": dups, "exact_test_problem": exact,
             "shared_ngram_or_exact": dropped, "shared_ngram_only": dropped - exact,
             "already_in_suite": len(kept) - len(cross), "remaining": len(cross)}
    return cross, stats


def fill_metalmath(pool: list[dict], fill: int, seed: int) -> list[dict]:
    """The metalmath draw: sampled to exactly `fill` rows; clean_pool already dropped every problem
    the suite holds, so the pool needs only to be big enough."""
    if fill > len(pool):
        raise SystemExit(f"metalmath fill needs {fill} problems but only {len(pool)} remain after "
                         f"decontamination; the suite would be short")
    return stratified_sample(pool, fill, key=lambda r: r["category"], seed=seed)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_official(data_dir: Path) -> dict:
    paths = {name: data_dir / f"eval_{name}.jsonl" for name in OFFICIAL}
    if not all(p.exists() for p in paths.values()):
        subprocess.run([sys.executable, str(Path(__file__).with_name("fetch_eval_sets.py")),
                        "--out", str(data_dir)], check=True)
    tests = {}
    for name, p in paths.items():
        rows = []
        for line in p.open(encoding="utf-8"):
            if line.strip():
                row = json.loads(line)
                row.pop("prompt", None)  # the stored training row; rebuild the prompt on write
                rows.append(row)
        tests[name] = rows
    return tests


def build(data_dir: Path, audit_dir: str = "", total: int = TOTAL, seed: int = SEED) -> dict:
    tests = load_official(data_dir)
    # ARC and LogiQA carry a few byte-identical question repeats upstream; the suite keeps the first
    deduped = {}
    for name, rows in tests.items():
        out, hs, dropped = [], set(), 0
        for r in rows:
            h = text_hash(r["problem"])
            if h in hs:
                dropped += 1
                continue
            hs.add(h)
            out.append(r)
        deduped[name] = dropped
        tests[name] = out
    test_sets = {name: rows for name, rows in tests.items()}
    seen = {text_hash(r["problem"]) for rows in test_sets.values() for r in rows}
    suite, stats = {}, {}
    for name in POOL_ORDER:
        pairs = load_pool(name)
        exs, skipped = normalise(name, pairs)
        kept, pool_stats = clean_pool(exs, test_sets, seen)
        pool_stats.update({"skipped": skipped})
        suite[name], stats[name] = kept, pool_stats
        print(f"  {name:12s} rows={pool_stats['rows']} usable={pool_stats['rows'] - skipped} "
              f"skipped={skipped} dups={pool_stats['duplicates']} decontam={pool_stats['shared_ngram_or_exact']} "
              f"-> {len(kept)}")

    # math_rest: the MATH test problems MATH-500 does not already cover, capped at MATH_REST_N
    exs, skipped = normalise("math_rest", load_pool("math_rest"))
    kept, rest_stats = clean_pool(exs, test_sets, seen)
    suite["math_rest"] = stratified_sample(kept, MATH_REST_N,
                                           key=lambda r: r["category"], seed=seed)
    for e in suite["math_rest"]:
        seen.add(text_hash(e["problem"]))  # metalmath must not draw a problem math_rest already holds
    stats["math_rest"] = {"rows": len(exs), "skipped": skipped,
                          "shared_ngram_or_exact": rest_stats["shared_ngram_or_exact"],
                          "remaining_after_decontamination": len(kept),
                          "kept": len(suite["math_rest"])}

    # metalmath: the fill, sampled over its type field so the suite keeps the source's shape
    fill = total - sum(len(rows) for rows in tests.values()) - sum(len(v) for v in suite.values())
    exs, skipped = normalise("metalmath", load_pool("metalmath"))
    pool, mm_stats = clean_pool(exs, test_sets, seen)
    types = Counter(r["category"] for r in pool)
    suite["metalmath"] = fill_metalmath(pool, fill, seed)
    stats["metalmath"] = {"rows": len(exs), "skipped": skipped, "remaining": len(pool),
                          "shared_ngram_or_exact": mm_stats["shared_ngram_or_exact"],
                          "fill": fill, "kept": len(suite["metalmath"]),
                          "type_counts": dict(types.most_common())}
    print(f"  metalmath  fill={fill} pool={len(pool)} -> {len(suite['metalmath'])}")

    # the suite must be exact: right size, unique ids, unique problems
    all_rows = {name: rows for name, rows in tests.items()} | suite
    ids = [r["id"] for rows in all_rows.values() for r in rows]
    hashes = [text_hash(r["problem"]) for rows in all_rows.values() for r in rows]
    assert len(ids) == len(set(ids)), "duplicate problem ids in the suite"
    assert len(hashes) == len(set(hashes)), "duplicate problems in the suite"
    n = {name: len(rows) for name, rows in all_rows.items()}
    assert sum(n.values()) == total, f"suite has {sum(n.values())} problems, expected {total}"

    files = {}
    for name, rows in all_rows.items():
        p = data_dir / f"eval_{name}.jsonl"
        with p.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(to_training_row(r), ensure_ascii=False) + "\n")
        files[p.name] = sha256_file(p)
    manifest = {"eval_suite": "100k", "built_by": "scripts/build_eval_100k.py",
                "total_problems": total, "seed": seed, "ngram": NGRAM,
                "official_test_sets": {name: len(rows) for name, rows in tests.items()},
                "official_dedup": deduped,
                "sources": SOURCES, "n": n, "skipped": {k: v.get("skipped", 0) for k, v in stats.items()},
                "decontaminated": {k: v["shared_ngram_or_exact"] for k, v in stats.items()},
                "sha256": files}
    (data_dir / "manifest_eval_100k.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"manifest -> {data_dir / 'manifest_eval_100k.json'}  total={sum(n.values())}")
    if audit_dir:
        ad = Path(audit_dir)
        ad.mkdir(parents=True, exist_ok=True)
        (ad / "summary.json").write_text(json.dumps(
            {"seed": seed, "ngram": NGRAM, "total": total, "sources": SOURCES,
             "official_dedup": deduped, "pools": stats, "n": n}, indent=2) + "\n")
        print(f"audit -> {ad / 'summary.json'}")
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--data-dir", default="data/processed")
    ap.add_argument("--audit", default="")
    ap.add_argument("--total", type=int, default=TOTAL)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args()
    build(Path(a.data_dir), a.audit, a.total, a.seed)


if __name__ == "__main__":
    main()
