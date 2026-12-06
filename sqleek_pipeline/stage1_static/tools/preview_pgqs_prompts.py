#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from sqleek_pipeline.stage1_static.tools import pgqs
from sqleek_pipeline.stage1_static.tools.extract_patch_features import (
    extract,
    get_patch_from_git,
)
from sqleek_pipeline.stage1_static.tools.refined_fix_context import (
    build_refined_fix_context,
)

DEFAULT_SELECTION = (
    ROOT / "experiment/commit_retention/postgres_20261204/"
    "top20_patchdiff_final/selection/selected_hashes.json"
)
DEFAULT_REPO = ROOT / "sqleek_pipeline/commit_ranking/.postgres_trial.git"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, default=DEFAULT_SELECTION)
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    commits = json.loads(args.selection.read_text(encoding="utf-8"))[:args.count]
    priorities = pgqs.load_priority_functions()
    samples = []
    for commit in commits:
        patch, fix_id = get_patch_from_git(args.repo, commit)
        features = extract(patch, fix_id=fix_id)
        refined = build_refined_fix_context(args.repo, commit)
        prompt, stats = pgqs.build_generation_prompt(
            features, priorities, "", None, 1, "postgres",
            refined_context=refined, return_stats=True,
            reserved_prompt_chars=len(pgqs.build_generation_system_prompt("postgres")),
        )
        stats.update({
            "commit": commit,
            "patch_feature_chars": len(json.dumps(features, ensure_ascii=False)),
            "priority_function_chars": len(json.dumps(pgqs.top_priority_for_prompt(priorities, "postgres"), ensure_ascii=False)),
            "system_prompt_chars": stats["reserved_chars"],
        })
        samples.append(stats)

    report = {
        "mode": "offline_prompt_preview",
        "llm_calls": 0,
        "sample_count": len(samples),
        "samples": samples,
    }
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.out is not None:
        if args.out.exists():
            raise SystemExit(f"refusing to overwrite {args.out}")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
