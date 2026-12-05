#!/usr/bin/env python3
import argparse
import json
import os
import shlex
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path("/root/SQLeek")
CODEQL = "/root/codeql/codeql"
BUILD_INNER = ROOT / "sqleek_pipeline/stage1_static/tools/codeql_pg_build_inner.sh"
EXPERIMENT_ROOT = ROOT / "experiment/commit_retention"


def run(cmd, log, timeout=2400):
    start = time.monotonic()
    with log.open("a", encoding="utf-8") as stream:
        stream.write("$ " + " ".join(map(str, cmd)) + "\n")
        stream.flush()
        proc = subprocess.run(
            cmd, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout,
            check=False,
            env={
                **os.environ,
                "PATH": "/root/codeql:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                "CODEQL_ALLOW_INSTALLATION_ANYWHERE": "true",
                "SQLEEK_CODEQL_SKIP_MAKE_CLEAN": "1",
            },
        )
    return proc.returncode, time.monotonic() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    repo = args.repo.resolve()
    out = args.out_dir.resolve()
    if not out.is_relative_to(EXPERIMENT_ROOT.resolve()):
        raise SystemExit(f"refusing to write patch-diff databases outside {EXPERIMENT_ROOT}")
    out.mkdir(parents=True, exist_ok=True)
    if not (repo / "HEAD").exists() and not (repo / ".git").exists():
        raise SystemExit(f"not a Git repository: {repo}")
    fix = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", f"{args.commit}^{{commit}}"], text=True
    ).strip()
    parent = subprocess.check_output(["git", "-C", str(repo), "rev-parse", f"{fix}^"], text=True).strip()

    before_src, after_src = out / "source_before", out / "source_after"
    db_before, db_after = out / "db_before", out / "db_after"
    log = out / "build.log"
    if any(path.exists() for path in (before_src, after_src, db_before, db_after)):
        raise SystemExit(f"refusing to overwrite existing patch-diff artifacts under {out}")

    def cleanup():
        for source in (before_src, after_src):
            subprocess.run(
                ["git", "-C", str(repo), "worktree", "remove", "--force", str(source)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            )
            if source.exists():
                shutil.rmtree(source, ignore_errors=True)
        for database in (db_before, db_after):
            shutil.rmtree(database, ignore_errors=True)

    timings = {}
    try:
        for label, revision, source, database in (
            ("before", parent, before_src, db_before),
            ("after", fix, after_src, db_after),
        ):
            rc, _ = run(
                ["git", "-C", str(repo), "worktree", "add", "--detach", str(source), revision],
                log, 300,
            )
            if rc:
                raise RuntimeError(f"worktree_{label}_failed")
            command = "bash " + shlex.quote(str(BUILD_INNER)) + " " + shlex.quote(str(source))
            rc, elapsed = run(
                [
                    CODEQL, "database", "create", str(database), "--language=cpp",
                    "--source-root=" + str(source), "--command=" + command, "--overwrite",
                    "--search-path=/root/codeql/qlpacks",
                ],
                log, 2400,
            )
            timings[f"{label}_database_seconds"] = round(elapsed, 3)
            if rc:
                raise RuntimeError(f"codeql_build_{label}_failed_exit_{rc}")

        manifest = {
            "schema_version": 1,
            "validation_mode": "patch_differential",
            "fix_commit": fix,
            "before_commit": parent,
            "after_commit": fix,
            "repo": str(repo),
            "before_source": str(before_src),
            "after_source": str(after_src),
            "db_before": str(db_before),
            "db_after": str(db_after),
            "dual_available": db_before.resolve() != db_after.resolve(),
            "build_timings_seconds": timings,
        }
        (out / "db_paths.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        for source in (before_src, after_src):
            subprocess.run(
                ["git", "-C", str(repo), "worktree", "remove", "--force", str(source)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            )
        print(json.dumps(manifest, sort_keys=True))
    except BaseException:
        cleanup()
        raise


if __name__ == "__main__":
    main()
