"""Write scores for a bounded, read-only scan of Git history."""

import argparse
import json
import math
from pathlib import Path

from semantic_ranker import (
    compose_text,
    config,
    encode,
    encode_prototypes,
    extract_diff_summary,
    model_prototypes,
    pass_title_filter,
    rank,
    read_commits,
    score,
)


def make_records(commits, dbms, *, encoder=None, top_k=None, top_k_ratio=None):
    records = []
    batch = []
    prototypes = None
    settings = config()
    if top_k is not None and top_k < 0:
        raise ValueError("top_k must be nonnegative")
    if top_k_ratio is None:
        top_k_ratio = settings["top_k_ratio"]
    if not 0.0 <= top_k_ratio <= 1.0:
        raise ValueError("top_k_ratio must be between 0 and 1")

    def score_batch():
        nonlocal prototypes
        if prototypes is None:
            prototypes = model_prototypes() if encoder is None else encode_prototypes(encoder=encoder)
        vectors = encode([text for _, text in batch], encoder=encoder)
        for (record, _), vector in zip(batch, vectors, strict=True):
            record["a"], record["b"], record["score"] = score(vector, prototypes)
        batch.clear()

    for commit in commits:
        passed = pass_title_filter(commit.title, settings["title_patterns"])
        record = {
            "dbms": dbms,
            "hash": commit.hash,
            "author_time": commit.author_time,
            "passed_title_filter": passed,
            "a": None,
            "b": None,
            "score": None,
        }
        records.append(record)
        if passed:
            message = "\n".join(part for part in (commit.title, commit.body.strip()) if part)
            summary = extract_diff_summary(commit.diff)
            batch.append((record, compose_text(message, summary, commit.diff)))
            if len(batch) == settings["batch_size"]:
                score_batch()
    if batch:
        score_batch()
    ordered = rank(records)
    # K is computed per DBMS from the number of commits that passed the title regex.
    # Round down to avoid exceeding the configured percentage; keep one for small non-empty pools.
    filtered_count = sum(record["passed_title_filter"] for record in ordered)
    if top_k is None:
        top_k = 0 if filtered_count == 0 or top_k_ratio == 0 else min(
            filtered_count, max(1, math.floor(filtered_count * top_k_ratio))
        )
    for record in ordered:
        position = record["rank"]
        record["in_top_k"] = position is not None and position <= top_k
    return ordered


def write_jsonl(records, stream):
    for record in records:
        stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--dbms", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-commits", type=int)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument(
        "--top-k", type=int,
        help="Override the percentage cutoff with an absolute number of ranked commits.",
    )
    selection.add_argument(
        "--top-k-ratio", type=float, default=config()["top_k_ratio"],
        help="Retain this fraction of regex-passing commits per DBMS (default: %(default)s).",
    )
    parser.add_argument("--since")
    parser.add_argument("--until")
    args = parser.parse_args()
    if args.max_commits is not None and args.max_commits < 0:
        parser.error("--max-commits must be nonnegative")
    if args.top_k is not None and args.top_k < 0:
        parser.error("--top-k must be nonnegative")
    if args.top_k_ratio is not None and not 0.0 <= args.top_k_ratio <= 1.0:
        parser.error("--top-k-ratio must be between 0 and 1")
    commits = read_commits(args.repo, args.since, args.until, max_commits=args.max_commits)
    rows = make_records(commits, args.dbms, top_k=args.top_k, top_k_ratio=args.top_k_ratio)
    try:
        with args.out.open("x", encoding="utf-8", newline="\n") as stream:
            write_jsonl(rows, stream)
    except FileExistsError:
        parser.error(f"output already exists: {args.out}")
    passed = sum(row["passed_title_filter"] for row in rows)
    selected = sum(row["in_top_k"] for row in rows)
    cutoff = f"top_k={args.top_k}" if args.top_k is not None else f"top_k_ratio={args.top_k_ratio}"
    print(f"dbms={args.dbms} scanned={len(rows)} passed={passed} {cutoff} selected={selected}")


if __name__ == "__main__":
    main()
