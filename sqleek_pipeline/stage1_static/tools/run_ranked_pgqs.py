#!/usr/bin/env python3
"""Run isolated per-commit PGQS with strict patch differential."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


def process_commit(commit, run_dir, args, root, stage1):
    started = time.monotonic()
    patch_build_seconds = synthesis_seconds = 0.0
    run_stage1 = run_dir / "sqleek_pipeline/stage1_static"
    (run_stage1 / "queries").mkdir(parents=True)
    source_query = stage1 / "queries" / ("pgqs.ql" if args.dbms == "postgres" else f"{args.dbms}_pgqs.ql")
    shutil.copyfile(source_query, run_stage1 / "queries" / source_query.name)
    shutil.copyfile(stage1 / "queries" / "qlpack.yml", run_stage1 / "queries" / "qlpack.yml")
    env = os.environ.copy()
    env.update({
        "SQLEEK_RUN_DIR": str(run_dir),
        "SQLEEK_DBMS": args.dbms,
        "PATH": "/root/codeql:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "CODEQL_ALLOW_INSTALLATION_ANYWHERE": "true",
        "SQLEEK_BUILD_JOBS": str(args.build_jobs),
    })
    status, error = "failed", ""
    pair_dir = run_dir / "patch_diff_pair"
    pair_built = False
    with (run_dir / "run.log").open("w", encoding="utf-8") as log:
        extract = subprocess.run(
            [sys.executable, str(stage1 / "tools/extract_patch_features.py"),
             "--repo", str(args.repo), "--commit", commit, "--run-dir", str(run_dir)],
            env=env, stdout=log, stderr=subprocess.STDOUT, check=False,
        )
        if extract.returncode:
            error = f"patch_extract_exit_{extract.returncode}"
        else:
            pair_started = time.monotonic()
            pair = subprocess.run(
                [sys.executable, str(stage1 / "tools/build_patch_diff_pair.py"),
                 "--repo", str(args.repo), "--commit", commit, "--out-dir", str(pair_dir)],
                env=env, stdout=log, stderr=subprocess.STDOUT, check=False,
            )
            patch_build_seconds = time.monotonic() - pair_started
            if pair.returncode:
                error = f"patch_diff_pair_build_exit_{pair.returncode}"
            else:
                pair_built = True
                out_dir = run_stage1 / "output"
                out_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(pair_dir / "db_paths.json", out_dir / "db_paths.json")
                env.update({
                    "PGQS_REQUIRE_PATCH_DIFF": "1",
                    "SQLEEK_CURRENT_CODEQL_DB": str(root / "sqleek_pipeline/stage1_static/output/codeql_db/postgres"),
                })
                synth_started = time.monotonic()
                pgqs = subprocess.run(
                    [sys.executable, str(stage1 / "tools/pgqs.py"),
                     "--dbms", args.dbms, "--run-dir", str(run_dir)],
                    env=env, stdout=log, stderr=subprocess.STDOUT, check=False,
                )
                synthesis_seconds = time.monotonic() - synth_started
                if pgqs.returncode:
                    error = f"pgqs_exit_{pgqs.returncode}"
                else:
                    try:
                        synthesis = json.loads((out_dir / "pgqs_synthesis_log.json").read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        error = "missing_or_invalid_pgqs_synthesis_log"
                    else:
                        failed_llm = [x for x in synthesis.get("iterations", []) if x.get("llm_ok") is False]
                        if failed_llm:
                            error = str(failed_llm[-1].get("error") or "llm_call_failed")
                        elif not synthesis.get("patch_diff", {}).get("available"):
                            error = "patch_diff_not_performed"
                        else:
                            status = "succeeded"
                shutil.rmtree(pair_dir / "db_before", ignore_errors=True)
                shutil.rmtree(pair_dir / "db_after", ignore_errors=True)
    return {
        "hash": commit, "status": status, "error": error, "run_dir": str(run_dir),
        "patch_diff_build_seconds": round(patch_build_seconds, 3),
        "synthesis_validation_seconds": round(synthesis_seconds, 3),
        "total_seconds": round(time.monotonic() - started, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--dbms", default="postgres")
    parser.add_argument("--runs-dir", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--build-jobs", type=int, default=12)
    args = parser.parse_args()
    if args.workers < 1 or args.build_jobs < 1:
        raise SystemExit("--workers and --build-jobs must be positive")
    root = Path("/root/SQLeek")
    stage1 = root / "sqleek_pipeline/stage1_static"
    hashes = json.loads(args.selection.read_text(encoding="utf-8"))
    args.runs_dir.mkdir(parents=True, exist_ok=True)
    if (args.runs_dir / "run_results.json").exists() or any(
        path.is_dir() and path.name != "selection" for path in args.runs_dir.iterdir()
    ):
        raise SystemExit(f"runs directory already contains per-commit results: {args.runs_dir}")
    indexed = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(process_commit, commit, args.runs_dir / commit, args, root, stage1): (i, commit)
            for i, commit in enumerate(hashes)
        }
        for future in as_completed(futures):
            i, commit = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                result = {
                    "hash": commit, "status": "failed",
                    "error": f"runner_exception:{type(exc).__name__}:{exc}",
                    "run_dir": str(args.runs_dir / commit),
                    "patch_diff_build_seconds": 0.0,
                    "synthesis_validation_seconds": 0.0,
                    "total_seconds": 0.0,
                }
            indexed[i] = result
            ordered_partial = [indexed[j] for j in sorted(indexed)]
            (args.runs_dir / "run_results.partial.json").write_text(
                json.dumps(ordered_partial, indent=2) + "\n", encoding="utf-8"
            )
            print(f"{commit} {result['status']} ({len(indexed)}/{len(hashes)})", flush=True)
    results = [indexed[i] for i in range(len(hashes))]
    (args.runs_dir / "run_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    (args.runs_dir / "run_results.partial.json").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
