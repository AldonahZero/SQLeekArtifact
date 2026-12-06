"""Stage 2 seed generation orchestration."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from config import BUG_TYPES, DBMS_LIST
from sqleek_pipeline.llm import OpenAILLMClient
from sqleek_pipeline.stage2_setup.common import (
    CHAINS_JSON,
    OUTPUT_DIR,
    PHI_JSON,
    SEEDS_DIR,
    default_source_root,
    log,
)
from sqleek_pipeline.stage2_setup.llm_inference import infer_sql_template, repair_sql_candidate
from sqleek_pipeline.stage2_setup.seed_scoring import (
    compute_seed_weight,
    expand_template,
    softmax,
    write_seed,
)
from sqleek_pipeline.stage2_setup.sql_template_matcher import _requirements_from_template
from sqleek_pipeline.stage2_setup.seed_validation import (
    MAX_REPAIR_ROUNDS,
    load_executor_config,
    validate_and_repair_seed,
)
from sqleek_pipeline.stage2_setup.source_context import (
    get_source_context,
    load_hotspot_contexts,
    top_functions_for_context,
)
from sqleek_pipeline.stage2_setup.stage1_inputs import load_callchains, load_phi_mapping


def main() -> None:
    stage2_check = _stage2_check_flag(sys.argv[1:])
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SEEDS_DIR.mkdir(parents=True, exist_ok=True)

    # Append a session header to root build.log
    log("===== Stage 2 start (llm_inferred) =====")

    chains_by_dbms = load_callchains()
    phi_map = load_phi_mapping()

    max_entries = int(os.environ.get("STAGE2_MAX_ENTRIES", "10"))
    top_templates = int(os.environ.get("STAGE2_TOP_TEMPLATES", "5"))
    variants_per_template = int(os.environ.get("STAGE2_VARIANTS_PER_TEMPLATE", "10"))
    requested_dbms = {
        item.strip().lower()
        for item in os.environ.get("SQLEEK_LLM_DBMS", "").split(",")
        if item.strip()
    }
    active_dbms = [dbms for dbms in DBMS_LIST if not requested_dbms or dbms in requested_dbms]

    client = OpenAILLMClient()

    generation_log: dict[str, Any] = {
        "mode": "llm_inferred",
        "chains_path": str(CHAINS_JSON),
        "phi_mapping_path": str(PHI_JSON),
        "max_entries": max_entries,
        "top_templates_expanded": top_templates,
        "variants_per_template": variants_per_template,
        "dbms_filter": active_dbms if requested_dbms else None,
        "model": os.environ.get("OPENAI_MODEL", ""),
        "usage_log": os.environ.get("SQLEEK_LLM_USAGE_LOG", ""),
        "templates": [],
        "total_seeds": 0,
    }
    if stage2_check:
        generation_log["stage2_check"] = {"enabled": True, "dynamic_repeats": 5}

    all_templates = _infer_templates(
        chains_by_dbms,
        phi_map,
        generation_log,
        client,
        max_entries,
        dbms_list=active_dbms,
        request_state_ops=True,
    )
    seed_count, validation_records = _write_ranked_seeds(
        all_templates,
        top_templates,
        variants_per_template,
        SEEDS_DIR,
        client,
        stage2_check=stage2_check,
    )
    if stage2_check:
        generation_log["stage2_check"]["reports"] = _run_stage2_checks(validation_records)

    generation_log["templates"] = all_templates
    generation_log["total_seeds"] = seed_count
    generation_log["validation"] = {
        "enabled": True,
        "scope": "candidate_sql_execution",
        "max_repair_rounds": MAX_REPAIR_ROUNDS,
        "attempted": len(validation_records),
        "validated": sum(1 for record in validation_records if record["validation"].get("validated")),
        "rejected": sum(1 for record in validation_records if not record["validation"].get("validated")),
        "records": validation_records,
    }

    log_path = OUTPUT_DIR / "seed_generation_stage2.json"
    log_path.write_text(json.dumps(generation_log, indent=2), encoding="utf-8")

    if all_templates:
        top = all_templates[0]
        log(f"Stage 2 complete: templates={len(all_templates)} seeds={seed_count} top_weight={top.get('seed_weight')}")
        log(f"top_clauses={top.get('clauses')}")
    else:
        log("Stage 2 complete: no templates generated (empty callchains?)")

    log("===== Stage 2 end =====")


def _infer_templates(
    chains_by_dbms: dict[str, dict[str, list[dict[str, Any]]]],
    phi_map: dict[str, set[str]],
    generation_log: dict[str, Any],
    client: OpenAILLMClient,
    max_entries: int,
    dbms_list: list[str] | None = None,
    request_state_ops: bool = False,
) -> list[dict[str, Any]]:
    all_templates: list[dict[str, Any]] = []

    for dbms in dbms_list or DBMS_LIST:
        entry_map = chains_by_dbms.get(dbms) or {}
        if not entry_map:
            log(f"skip dbms={dbms}: no callchains")
            continue

        src_root = Path(os.environ.get(f"SQLEEK_{dbms.upper()}_SRC", default_source_root(dbms)))
        generation_log.setdefault("src_roots", {})[dbms] = str(src_root)

        # Deterministic order to make runs comparable
        entry_items = sorted(entry_map.items(), key=lambda kv: kv[0])
        entry_items = entry_items[: max_entries if max_entries > 0 else len(entry_items)]

        for entry_fn, chain_list in entry_items:
            if not chain_list:
                continue

            bug_type = _select_bug_type(chain_list)
            log(f"processing dbms={dbms} bug_type={bug_type} entry_fn={entry_fn} chain_len={len(chain_list)}")

            top_fns = top_functions_for_context(chain_list, k=3)
            source_contexts = _collect_source_contexts(dbms, bug_type, chain_list, src_root)
            phi_hints = _collect_phi_hints(entry_fn, chain_list, phi_map)

            result = infer_sql_template(client, dbms, entry_fn, chain_list, source_contexts, phi_hints,
                                        request_state_ops=request_state_ops)
            weight = compute_seed_weight(result, chain_list)

            result["seed_weight"] = weight
            result["template_id"] = f"{dbms}:{bug_type}:{entry_fn}"
            result["requirements"] = [
                {"operation": req.operation, "role": req.role, "placeholder": req.placeholder,
                 "object_name": req.object_name, "in_prepare": req.in_prepare}
                for req in _requirements_from_template(
                    str(result.get("template") or ""), dialect=dbms
                )
            ]
            result["entry_fn"] = entry_fn
            result["dbms"] = dbms
            result["bug_type"] = bug_type
            result["top_functions"] = top_fns
            result["phi_hints"] = phi_hints
            if request_state_ops:
                from .check_deps import validate_state_ops
                result["state_ops_proposed"] = result.get("state_ops")
                state_validation = validate_state_ops(
                    result.get("state_ops"),
                    source_contexts,
                    str(result.get("template") or ""),
                    require_sql_placeholder=True,
                    require_state_dependency=True,
                )
                result["state_ops_validation"] = state_validation
                log(
                    f"template state dependency check template_id={result['template_id']} "
                    f"passed={state_validation['validation_passed']} "
                    f"reasons={state_validation['failure_reasons']}"
                )
                result["state_ops"] = (
                    state_validation.get("accepted_ops", [])
                    if state_validation.get("validation_passed")
                    else []
                )
                result["source_contexts"] = source_contexts
                result["risk_functions"] = sorted({entry_fn, *(str(c.get("danger_fn")) for c in chain_list if c.get("danger_fn"))})
            all_templates.append(result)

            log(
                "template inferred "
                f"(confidence={result.get('confidence')}, weight={weight}) "
                f"clauses={result.get('clauses')}"
            )

    all_templates.sort(key=lambda x: float(x.get("seed_weight") or 0.0), reverse=True)

    weights = [float(t.get("seed_weight") or 0.0) for t in all_templates]
    probs = softmax(weights)
    for t, p in zip(all_templates, probs):
        t["softmax_prob"] = round(float(p), 4)

    return all_templates


def _collect_source_contexts(
    dbms: str,
    bug_type: str,
    chain_list: list[dict[str, Any]],
    src_root: Path,
) -> dict[str, str]:
    top_fns = top_functions_for_context(chain_list, k=3)
    source_contexts: dict[str, str] = {}
    for fn in top_fns:
        source_contexts[fn] = get_source_context(fn, src_root)

    # Strengthen LLM evidence with Stage 1 hotspot locations (e.g., typcache.c:...).
    # This is still sourced from Stage 1 static analysis targets, not known-bug knowledge.
    hotspot_ctx = load_hotspot_contexts(dbms, bug_type, src_root, max_hotspots=8)
    if hotspot_ctx:
        source_contexts.update(hotspot_ctx)
    return source_contexts


def _collect_phi_hints(
    entry_fn: str,
    chain_list: list[dict[str, Any]],
    phi_map: dict[str, set[str]],
) -> list[str]:
    phi_tags: set[str] = set()
    phi_tags |= phi_map.get(entry_fn, set())
    for c in chain_list:
        fn = c.get("danger_fn")
        if isinstance(fn, str):
            phi_tags |= phi_map.get(fn, set())
    return sorted(phi_tags)


def _select_bug_type(chain_list: list[dict[str, Any]]) -> str:
    for c in chain_list:
        bt = c.get("bug_type")
        if isinstance(bt, str) and bt in BUG_TYPES:
            return bt
    return "memory"


def _write_ranked_seeds(
    all_templates: list[dict[str, Any]],
    top_templates: int,
    variants_per_template: int,
    out_base: Path,
    client: OpenAILLMClient,
    stage2_check: bool = False,
) -> tuple[int, list[dict[str, Any]]]:
    seed_count = 0
    validation_records: list[dict[str, Any]] = []
    executor_by_dbms: dict[str, Any] = {}
    region_indexes: dict[Path, dict[str, Any]] = {}
    for rank, tmpl in enumerate(all_templates[:top_templates]):
        template_str = str(tmpl.get("template") or "")
        dbms = str(tmpl.get("dbms") or "unknown")
        state_validation = tmpl.get("state_ops_validation")
        template_state_dependency = {
            "passed": state_validation["validation_passed"] if state_validation is not None else None,
            "failure_reasons": state_validation["failure_reasons"] if state_validation is not None
            else ["state_dependency_check_not_requested"],
        }
        try:
            variants = expand_template(template_str, k=variants_per_template)
        except ValueError as exc:
            validation_records.append({
                "candidate_id": f"{dbms}:{tmpl.get('bug_type', 'memory')}:rank{rank:02d}",
                "dbms": dbms,
                "bug_type": str(tmpl.get("bug_type") or "memory"),
                "template_id": str(tmpl.get("template_id") or ""),
                "risk_region_id": str(tmpl.get("template_id") or ""),
                "validation": {"validated": False, "reason": f"template_expansion_failed: {exc}"},
                "sql_execution_passed": None,
                "sql_execution_failure_reason": None,
                "template_state_dependency": template_state_dependency,
            })
            continue
        bug_type = str(tmpl.get("bug_type") or "memory")
        if dbms not in executor_by_dbms:
            executor_by_dbms[dbms] = load_executor_config(dbms)
        executor = executor_by_dbms[dbms]
        seed_dir = out_base / dbms / bug_type
        seed_dir.mkdir(parents=True, exist_ok=True)
        template_index = seed_dir / ".sqleek_template_index.json"
        indexed_templates = [
            {key: tmpl.get(key) for key in (
                "template_id", "template", "requirements", "state_ops", "dbms",
                "bug_type", "entry_fn", "risk_functions", "state_ops_validation"
            )}
            for tmpl in all_templates
            if tmpl.get("dbms") == dbms and tmpl.get("bug_type") == bug_type
        ]
        template_index.write_text(json.dumps(indexed_templates, indent=2), encoding="utf-8")
        region_index_path = seed_dir / ".sqleek_seed_region_index.json"
        if region_index_path not in region_indexes:
            try:
                existing_index = json.loads(region_index_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                existing_index = {}
            region_indexes[region_index_path] = existing_index if isinstance(existing_index, dict) else {}
        for vi, variant in enumerate(variants):
            seed_file = seed_dir / f"llm_rank{rank:02d}_{vi:02d}.sql"
            candidate_id = f"{dbms}:{bug_type}:rank{rank:02d}_variant{vi:02d}"
            validation = validate_and_repair_seed(
                variant,
                dbms=dbms,
                client=client,
                repair_fn=repair_sql_candidate,
                executor=executor,
                max_repair_rounds=MAX_REPAIR_ROUNDS,
                candidate_id=candidate_id,
                context={
                    "entry_fn": tmpl.get("entry_fn", ""),
                    "clauses": tmpl.get("clauses", []),
                    "reasoning": tmpl.get("reasoning", ""),
                    "risk_scenario": tmpl.get("risk_scenario", ""),
                },
            )
            sql_execution_passed = bool(validation.get("validated"))
            sql_execution_failure_reason = None
            if not sql_execution_passed:
                sql_execution_failure_reason = (
                    validation.get("reason")
                    or (validation.get("diagnostics") or {}).get("error_kind")
                    or "sql_execution_failed"
                )
            log(
                f"candidate {candidate_id} sql_execution_passed={sql_execution_passed} "
                f"sql_execution_failure_reason={sql_execution_failure_reason} "
                f"template_state_dependency={template_state_dependency}"
            )
            record = {
                    "candidate_id": candidate_id,
                    "template_id": str(tmpl.get("template_id") or ""),
                    "risk_region_id": str(tmpl.get("template_id") or ""),
                    "dbms": dbms,
                    "bug_type": bug_type,
                    "rank": rank,
                    "variant": vi,
                    "seed_file": str(seed_file),
                    "validation": validation,
                    "sql_execution_passed": sql_execution_passed,
                    "sql_execution_failure_reason": sql_execution_failure_reason,
                    "template_state_dependency": template_state_dependency,
                }
            if stage2_check:
                record.update({"state_ops": tmpl.get("state_ops"),
                               "source_contexts": tmpl.get("source_contexts", {}),
                               "risk_functions": tmpl.get("risk_functions", []),
                               "entry_fn": tmpl.get("entry_fn", "")})
            validation_records.append(record)
            # Rejected candidates never reach the seed directory writer.
            if sql_execution_passed:
                write_seed(seed_file, str(validation.get("sql") or variant))
                digest = hashlib.sha256(seed_file.read_bytes()).hexdigest()
                region_indexes[region_index_path][digest] = {
                    "seed_file": seed_file.name,
                    "template_id": str(tmpl.get("template_id") or ""),
                    "risk_region_id": str(tmpl.get("template_id") or ""),
                    "entry_fn": str(tmpl.get("entry_fn") or ""),
                    "dbms": dbms,
                    "bug_type": bug_type,
                    "sql_execution_passed": sql_execution_passed,
                    "template_state_dependency": template_state_dependency,
                }
                region_index_path.write_text(
                    json.dumps(region_indexes[region_index_path], indent=2), encoding="utf-8"
                )
                seed_count += 1
            elif seed_file.exists():
                # Do not leave a stale generated seed that failed this run's
                # validation in the corpus consumed by Stage 3.
                seed_file.unlink()
    return seed_count, validation_records


def _stage2_check_flag(argv: list[str]) -> bool:
    values = [x.split("=", 1)[1] if x.startswith("--stage2-check=") else None for x in argv if x.startswith("--stage2-check")]
    if not values:
        return False
    if len(values) != 1 or values[0] not in {"on", "off"}:
        raise ValueError("use --stage2-check=on|off")
    return values[0] == "on"


def _run_stage2_checks(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from .check_deps import differential_confirm, make_control_sql, validate_state_ops
    from .seed_validation import load_executor_config
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for row in records:
        key = (str(row.get("dbms", "unknown")), str(row.get("bug_type", "unknown")), str(row.get("entry_fn", "unknown")))
        groups.setdefault(key, []).append(row)
    outputs = []
    for (dbms, bug_type, entry_fn), rows in groups.items():
        region = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{dbms}_{bug_type}_{entry_fn}")[:160]
        out_dir = OUTPUT_DIR / "stage2" / region
        out_dir.mkdir(parents=True, exist_ok=True)
        checks = []
        eligible = []
        for row in rows:
            sql = str(row.get("validation", {}).get("sql") or "")
            check = validate_state_ops(
                row.get("state_ops"), row.get("source_contexts") or {}, sql,
                require_sql_placeholder=True, require_state_dependency=True,
            )
            checks.append({"candidate_id": row.get("candidate_id"), "seed_file": row.get("seed_file"),
                           "sql_validated_by_original_executor": bool(row.get("validation", {}).get("validated")),
                           "template_state_dependency": row.get("template_state_dependency"),
                           **check})
            if check.get("validation_passed") and row.get("validation", {}).get("validated") and sql.strip():
                eligible.append((row, check, sql))
        report = {"region": region, "dbms": dbms, "bug_type": bug_type, "entry_fn": entry_fn,
                  "candidate_count": len(rows), "checks": checks,
                  "accepted": sum(x.get("validation_passed", False) for x in checks),
                  "rejected": [x for x in checks if not x.get("validation_passed", False)]}
        (out_dir / "check.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        seed_lines = []
        if eligible:
            executor = load_executor_config(dbms)
            if not executor.coverage_command:
                report["dynamic_skip"] = "coverage_command_not_configured"
            else:
                # Check every statically accepted generated seed by default; the optional cap is for local diagnostics.
                limit = max(0, int(os.environ.get("STAGE2_CHECK_SAMPLE_PER_REGION", "0")))
                selected = eligible[:limit] if limit else eligible
                targets = sorted({str(x) for row, _, _ in eligible for x in row.get("risk_functions", []) if x})
                if not targets and entry_fn and entry_fn != "unknown":
                    targets = [entry_fn]
                for row, check, sql in selected:
                    control = make_control_sql(sql, check["accepted_ops"])
                    result = differential_confirm(sql, control, executor.coverage_command, targets, repeats=5,
                                                  timeout_seconds=max(120.0, executor.coverage_timeout_seconds))
                    seed_lines.append({"candidate_id": row.get("candidate_id"), "executed": result["executed"],
                        "sql_succeeded": result["sql_succeeded"], "crashed": result["crashed"], "target_reached": result["target_reached"],
                        "dep_confirmed": result["dep_confirmed"], "confirm_by": result["confirm_by"],
                        "full": result["full"], "control": result["control"],
                        "target_functions_compared": result["target_functions_compared"],
                        "callee_available": result["callee_available"],
                        "static_validation_passed": True})
        with (out_dir / "seeds.jsonl").open("w", encoding="utf-8") as f:
            for row in seed_lines: f.write(json.dumps(row, ensure_ascii=False) + "\n")
        # Include dynamic skip status in the check report if coverage is unavailable.
        if report.get("dynamic_skip"):
            (out_dir / "check.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        outputs.append({"region": region, "check_json": str(out_dir / "check.json"),
                        "seeds_jsonl": str(out_dir / "seeds.jsonl"), "accepted": report["accepted"],
                        "dynamic_checked": len(seed_lines), "dynamic_skip": report.get("dynamic_skip")})
    return outputs
