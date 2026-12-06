#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sqleek_pipeline.llm import OpenAILLMClient


class BudgetClient:
    def __init__(self, client: OpenAILLMClient, call_limit: int, temperature: float):
        self.client = client
        self.call_limit = call_limit
        self.temperature = temperature
        self.calls = 0

    def load_skill(self, name: str) -> str:
        return self.client.load_skill(name)

    def complete(self, system_prompt: str, user_prompt: str, *, temperature: float = 0.0) -> str:
        if self.calls >= self.call_limit:
            raise RuntimeError("model_call_budget_exhausted")
        self.calls += 1
        return self.client.complete(system_prompt, user_prompt, temperature=self.temperature)


def _context(case: Mapping[str, Any]) -> dict[str, Any]:
    required = ("case_id", "dbms", "target", "source_context", "expected_behavior", "risk_regions")
    missing = [key for key in required if key not in case]
    if missing:
        raise ValueError(f"case missing fields {missing}")
    if not isinstance(case["risk_regions"], (list, dict)) or not case["risk_regions"]:
        raise ValueError("case risk_regions must be a non-empty list or object")
    return {key: case[key] for key in required}


def _hash_context(context: Mapping[str, Any]) -> str:
    value = json.dumps(context, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _direct_prompt(context: Mapping[str, Any]) -> tuple[str, str]:
    system = (
        "Generate distinct self-contained SQL seeds intended to be executable for "
        "the stated DBMS and targeting the expected behavior. Use the same target, "
        "source context, and risk regions supplied for the SQLeek comparison. Use "
        "the risk regions to focus the generated SQL workload, but infer all SQL "
        "steps directly. This direct-generation baseline disables Algorithm 2: "
        "do not produce or rely on a dependency graph, shared-placeholder plan, "
        "operation ordering plan, or SQL template. Return one JSON object with a "
        "sql_seeds array of SQL strings."
    )
    user = json.dumps(
        {
            "dbms": context["dbms"],
            "target": context["target"],
            "source_context": context["source_context"],
            "risk_regions": context["risk_regions"],
            "expected_behavior": context["expected_behavior"],
        },
        ensure_ascii=False,
        indent=2,
    )
    return system, user


def _parse_sql_batch(text: str) -> list[str]:
    value = text.strip()
    if value.startswith("```"):
        value = value.split("```", 2)[1]
        if value.startswith("json"):
            value = value[4:]
    response = json.loads(value)
    seeds = response.get("sql_seeds")
    if not isinstance(seeds, list):
        raise ValueError("response has no sql_seeds array")
    result = [seed.strip() for seed in seeds if isinstance(seed, str) and seed.strip()]
    if not result:
        raise ValueError("sql_seeds array contains no SQL strings")
    return result



def _usage_offset(path: Path) -> int:
    return path.stat().st_size if path.exists() else 0


def _usage_since(path: Path, offset: int) -> dict[str, int]:
    totals = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    if not path.exists():
        return totals
    with path.open("r", encoding="utf-8") as stream:
        stream.seek(offset)
        for line in stream:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            for key in totals:
                totals[key] += int(row.get(key) or 0)
    return totals


def _generate_case(
    case: Mapping[str, Any],
    client: BudgetClient,
    usage_log: Path,
    usage_offset: int,
    candidate_limit: int,
    batch_size: int,
    output_dir: Path,
) -> dict[str, Any]:
    context = _context(case)
    context_hash = _hash_context(context)
    started = time.monotonic()
    system, user = _direct_prompt(context)
    candidates = []
    case_dir = output_dir / str(context["dbms"]).lower()
    case_dir.mkdir(parents=True, exist_ok=True)

    existing_indices = set()
    for path in case_dir.glob("seed_*.sql"):
        suffix = path.stem.removeprefix("seed_")
        if suffix.isdigit():
            existing_indices.add(int(suffix) - 1)
    generated = len(existing_indices)
    while generated < candidate_limit and client.calls < client.call_limit:
        requested = min(batch_size, candidate_limit - generated)
        batch_system = system + (
            f" Generate exactly {requested} different SQL seeds in the sql_seeds array."
        )
        try:
            batch = _parse_sql_batch(client.complete(batch_system, user, temperature=0.2))
            for sql in batch[:requested]:
                candidate_index = next(
                    index for index in range(candidate_limit)
                    if index not in existing_indices
                )
                seed_path = case_dir / f"seed_{candidate_index + 1:04d}.sql"
                seed_path.write_text(sql.rstrip() + "\n", encoding="utf-8")
                existing_indices.add(candidate_index)
                candidates.append({
                    "candidate_index": generated,
                    "generation_succeeded": True,
                    "sql_seed_path": str(seed_path),
                    "sql_bytes": len(sql.encode("utf-8")),
                })
                generated += 1
        except Exception as exc:
            candidates.append({
                "candidate_index": generated,
                "generation_succeeded": False,
                "error": str(exc),
            })
            if client.calls >= client.call_limit:
                break

    return {
        "case_id": context["case_id"],
        "dbms": context["dbms"],
        "group": "direct_llm",
        "context_hash": context_hash,
        "generated_seed_count": generated,
        "new_seed_count_this_run": sum(row["generation_succeeded"] for row in candidates),
        "model_calls": client.calls,
        "token_usage": _usage_since(usage_log, usage_offset),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "candidates": candidates,
        "fuzzing_status": "pending",
    }


def _read_paper_data(metrics_path: Path, bugs_path: Path) -> dict[str, dict[str, Any]]:
    metrics = {}
    with metrics_path.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row.get("tool") == "SQLeek-Full":
                metrics[str(row["dbms"]).lower()] = row
    bugs = {}
    with bugs_path.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            bugs[str(row["DBMS"]).lower()] = row
    return {
        dbms: {
            "paper_tool": "SQLeek-Full",
            "paper_source": "24h fuzzing/replay results in RQ4",
            "target_region_branch_coverage_mean": metrics.get(dbms, {}).get("target_region_branch_coverage_mean"),
            "target_region_branches_hit_mean": metrics.get(dbms, {}).get("target_region_branches_hit_mean"),
            "target_region_branches_total": metrics.get(dbms, {}).get("target_region_branches_total"),
            "confirmed_bugs": bugs.get(dbms, {}).get("Full"),
            "comparison_note": "Paper fuzzing outcomes are contextual reference values, not directly comparable to seed validation rates.",
        }
        for dbms in set(metrics) | set(bugs)
    }


def run(
    manifest_path: Path,
    output_path: Path,
    seed_output_dir: Path,
    metrics_path: Path,
    bugs_path: Path,
    candidate_limit: int,
    call_limit: int,
    batch_size: int,
) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object with cases and fuzzing_setup")
    cases = manifest.get("cases")
    fuzzing_setup = manifest.get("fuzzing_setup")
    shared_model = manifest.get("shared_model")
    if not isinstance(shared_model, str) or not shared_model.strip():
        raise ValueError("manifest must specify shared_model used by SQLeek")
    if not isinstance(cases, list) or not cases:
        raise ValueError("manifest must contain a non-empty cases array")
    if not isinstance(fuzzing_setup, dict) or not fuzzing_setup:
        raise ValueError("manifest must contain the shared non-empty fuzzing_setup")
    for case in cases:
        _context(case)  # Validate aligned inputs before any model calls.

    usage_log = output_path.with_suffix(".usage.jsonl")
    os.environ["SQLEEK_LLM_USAGE_LOG"] = str(usage_log)
    raw_client = OpenAILLMClient()
    if raw_client.config.model != shared_model:
        raise ValueError(
            f"configured model {raw_client.config.model!r} does not match "
            f"the SQLeek comparison model {shared_model!r}"
        )
    paper = _read_paper_data(metrics_path, bugs_path)
    temperature = float(os.environ.get("SQLEEK_COMPARISON_TEMPERATURE", "0.2"))
    rows = []
    for case in cases:
        client = BudgetClient(raw_client, call_limit, temperature)
        offset = _usage_offset(usage_log)
        try:
            result = _generate_case(case, client, usage_log, offset, candidate_limit, batch_size, seed_output_dir)
        except Exception as exc:
            context = _context(case)
            result = {
                "case_id": context["case_id"],
                "dbms": context["dbms"],
                "group": "direct_llm",
                "context_hash": _hash_context(context),
                "generated_seed_count": 0,
                "model_calls": client.calls,
                "token_usage": _usage_since(usage_log, offset),
                "elapsed_seconds": 0.0,
                "error": str(exc),
                "fuzzing_status": "pending",
            }
        result["paper_reference"] = paper.get(str(case["dbms"]).lower(), {})
        rows.append(result)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps({
        "model": raw_client.config.model,
        "comparison_inputs": {
            "shared_model": shared_model,
            "risk_regions_passed_to_direct_prompt": True,
            "algorithm_2_enabled": False,
            "fuzzing_setup": fuzzing_setup,
        },
        "algorithm_2_enabled": False,
        "fuzzing_setup": fuzzing_setup,
        "temperature": temperature,
        "candidate_limit_per_case": candidate_limit,
        "batch_size_per_model_call": batch_size,
        "model_call_limit_per_case": call_limit,
        "seed_output_dir": str(seed_output_dir),
        "paper_metrics_file": str(metrics_path),
        "paper_bug_counts_file": str(bugs_path),
        "records": rows,
        "summary": {
            "cases": len(rows),
            "generation_successes": sum(row["generated_seed_count"] > 0 for row in rows),
            "generated_seed_total": sum(row["generated_seed_count"] for row in rows),
            "requested_seed_total": candidate_limit * len(cases),
            "fuzzing_status": "pending",
        },
    }, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seed-output-dir", required=True, type=Path)
    parser.add_argument(
        "--paper-metrics",
        type=Path,
        default=ROOT / "experiment/RQ4/result/data/rq4_sqleek_variant_metrics.csv",
    )
    parser.add_argument(
        "--paper-bugs",
        type=Path,
        default=ROOT / "experiment/RQ4/result/data/rq4_unique_bugs.csv",
    )
    parser.add_argument("--candidates", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=10)
    parser.add_argument("--calls-per-case", type=int, default=8)
    args = parser.parse_args()
    run(
        args.manifest, args.output, args.seed_output_dir,
        args.paper_metrics, args.paper_bugs, args.candidates, args.calls_per_case,
        args.batch_size,
    )


if __name__ == "__main__":
    main()

