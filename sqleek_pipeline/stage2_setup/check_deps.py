"""Auditable Stage 2 dependency evidence checks and differential replay."""
from __future__ import annotations

import itertools
import json
import os
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any, Mapping, Sequence

LIFECYCLE = ("Establish", "Mutate", "Invalidate", "Reuse")


def normalize_object_key(value: Any) -> str:
    return re.sub(r"\s+", "", str(value or "")).lower()


def _object_alias_keys(
    op: Mapping[str, Any], contexts: Mapping[str, str]
) -> tuple[set[str], list[str]]:
    primary = normalize_object_key(op.get("object_key"))
    aliases = op.get("object_aliases") or []
    if not isinstance(aliases, list):
        return {primary} if primary else set(), ["object_aliases_not_array"]
    evidence = op.get("alias_evidence") or []
    if not isinstance(evidence, list):
        return {primary} if primary else set(), ["alias_evidence_not_array"]
    grounded_text = []
    for row in evidence:
        if not isinstance(row, dict):
            continue
        try:
            line = int(row.get("line", 0))
        except (TypeError, ValueError):
            continue
        quote = str(row.get("evidence") or "").strip()
        context = _context_for_op(row, contexts)
        if quote and quote in _numbered_window(context, line):
            grounded_text.append(re.sub(r"\s+", "", quote).lower())
    joined = "\n".join(grounded_text)
    errors = []
    keys = {primary} if primary else set()
    for alias in aliases:
        key = normalize_object_key(alias)
        if not key or key not in joined:
            errors.append("object_alias_not_supported_by_grounded_source_evidence")
        else:
            keys.add(key)
    if aliases and not grounded_text:
        errors.append("object_alias_evidence_missing_or_ungrounded")
    return keys, errors


def split_sql_statements(sql: str) -> list[str]:
    """Split on semicolons outside SQL strings/comments (best effort)."""
    out, buf = [], []
    quote = None
    i = 0
    line_comment = block_comment = False
    while i < len(sql):
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < len(sql) else ""
        if line_comment:
            buf.append(ch)
            if ch == "\n": line_comment = False
        elif block_comment:
            buf.append(ch)
            if ch == "*" and nxt == "/":
                buf.append(nxt); i += 1; block_comment = False
        elif quote:
            buf.append(ch)
            if ch == quote:
                if nxt == quote:
                    buf.append(nxt); i += 1
                else: quote = None
            elif ch == "\\" and quote == "'" and nxt:
                buf.append(nxt); i += 1
        elif ch == "-" and nxt == "-":
            buf.extend((ch, nxt)); i += 1; line_comment = True
        elif ch == "/" and nxt == "*":
            buf.extend((ch, nxt)); i += 1; block_comment = True
        elif ch in "'\"`":
            quote = ch; buf.append(ch)
        elif ch == ";":
            stmt = "".join(buf).strip()
            if stmt: out.append(stmt + ";")
            buf = []
        else: buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail: out.append(tail)
    return out


def _context_for_op(op: Mapping[str, Any], contexts: Mapping[str, str]) -> str:
    fn = str(op.get("func") or "")
    if fn in contexts: return str(contexts[fn])
    for key, value in contexts.items():
        if fn and fn in key: return str(value)
    return ""


def _numbered_window(snippet: str, line: int, radius: int = 2) -> list[str]:
    numbered = []
    for raw in snippet.splitlines():
        match = re.match(r"^\s*(\d+)\s*:\s?(.*)$", raw)
        if match and abs(int(match.group(1)) - int(line)) <= radius:
            numbered.append(match.group(2).strip())
    return numbered


def _grounded_evidence_functions(rows: Any, contexts: Mapping[str, str]) -> set[str]:
    """Return functions whose quoted evidence is present near its reported line."""
    grounded = set()
    if not isinstance(rows, list):
        return grounded
    for row in rows:
        if not isinstance(row, dict):
            continue
        fn = str(row.get("func") or "").strip()
        try:
            line = int(row.get("line", 0))
        except (TypeError, ValueError):
            continue
        quote = str(row.get("evidence") or "").strip()
        context = _context_for_op(row, contexts)
        if fn and line > 0 and quote and quote in _numbered_window(context, line):
            grounded.add(fn)
    return grounded


def validate_state_ops(
    state_ops: Any,
    source_contexts: Mapping[str, str],
    sql: str,
    *,
    require_sql_placeholder: bool = False,
    require_state_dependency: bool = False,
) -> dict[str, Any]:
    statements = split_sql_statements(sql)
    result: dict[str, Any] = {
        "checks": [], "accepted_ops": [], "rejected": [], "pair_checks": [],
        "object_key_checks": [], "dependency_checks": [], "order_checks": [],
        "validation_passed": False, "sql_statement_count": len(statements),
    }
    if not isinstance(state_ops, list):
        result["parse_error"] = "state_ops_missing_or_not_array"
        result["failure_reasons"] = [result["parse_error"]]
        return result
    accepted = []
    all_pair_ops = []
    for index, raw in enumerate(state_ops):
        op = raw if isinstance(raw, dict) else {}
        reasons = []
        try: line = int(op.get("line", 0))
        except (TypeError, ValueError): line = 0
        ctx = _context_for_op(op, source_contexts)
        window = _numbered_window(ctx, line)
        evidence = str(op.get("evidence") or "").strip()
        if not line or not window or not evidence or evidence not in window:
            reasons.append("grounding_evidence_not_in_source_line_plus_minus_2")
        normalized = normalize_object_key(op.get("object_key"))
        alias_keys, alias_reasons = _object_alias_keys(op, source_contexts)
        reasons.extend(alias_reasons)
        # Check the source-level lookup key in the operation's own source context.
        key_identifiers = [
            token.lower() for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", str(op.get("object_key") or ""))
        ]
        key_identifiers = list(dict.fromkeys(key_identifiers))
        identifier_present = bool(
            normalized and key_identifiers
            and all(re.search(rf"\b{re.escape(token)}\b", ctx, re.I) for token in key_identifiers)
        )
        object_reason = None if identifier_present else "object_key_identifier_absent_from_operation_source"
        result["object_key_checks"].append({
            "check": "ObjectKeyInSource", "op_id": op.get("id"),
            "object_key_normalized": normalized, "alias_keys": sorted(alias_keys),
            "accepted": identifier_present and not alias_reasons,
            "reason": object_reason or alias_reasons or None,
        })
        if object_reason:
            reasons.append(object_reason)
        kind = str(op.get("op_type") or "")
        if kind not in LIFECYCLE: reasons.append("unknown_op_type")
        path_id = str(op.get("path_id") or "default").strip()
        try: stmt_index = int(op.get("sql_stmt_index", 0))
        except (TypeError, ValueError): stmt_index = 0
        index_valid = 1 <= stmt_index <= len(statements)
        index_reason = None if index_valid else "sql_stmt_index_out_of_range"
        result["order_checks"].append({
            "check": "TemplateStatementIndex", "op_id": op.get("id"),
            "sql_stmt_index": stmt_index, "accepted": index_valid, "reason": index_reason,
        })
        if index_reason:
            reasons.append(index_reason)
        sql_placeholder = str(op.get("sql_placeholder") or "").strip()
        if require_sql_placeholder:
            if not sql_placeholder:
                reasons.append("sql_placeholder_missing")
            elif index_valid and not re.search(rf"\{{{re.escape(sql_placeholder)}\}}", statements[stmt_index - 1]):
                reasons.append("sql_placeholder_not_in_indexed_statement")
        checked = {"index": index, "id": op.get("id"), "op_type": kind, "func": op.get("func"),
                   "line": line, "sql_stmt_index": stmt_index, "path_id": path_id,
                   "object_key_normalized": normalized, "alias_keys": sorted(alias_keys),
                   "grounding": not any(r.startswith("grounding") for r in reasons),
                   "same_object_lexical": not any(r.startswith("object_key") for r in reasons),
                   "precedes": index_valid, "accepted": not reasons, "reasons": reasons}
        result["checks"].append(checked)
        all_pair_ops.append({
            "op": op, "normalized": normalized, "identifier_present": identifier_present,
            "statement_index": stmt_index, "path_id": path_id, "alias_keys": alias_keys,
            "check": checked,
        })
        if reasons: result["rejected"].append(checked)
        else:
            accepted.append({**op, "sql_placeholder": sql_placeholder,
                             "_normalized_object_key": normalized, "_alias_keys": alias_keys,
                             "_source_context": ctx, "_stmt_index": stmt_index})
    # Check reference and evidence, object identity, and edge order separately.
    op_by_id = {
        str(item["op"].get("id")): item
        for item in all_pair_ops if item["op"].get("id") is not None
    }
    valid_dependencies = []
    for item in all_pair_ops:
        op = item["op"]
        if str(op.get("op_type") or "") != "Reuse" or not require_state_dependency:
            continue
        reasons = []
        raw_dependencies = op.get("depends_on")
        dependencies = raw_dependencies if isinstance(raw_dependencies, list) else []
        mutation_refs = [
            op_by_id[str(ref)] for ref in dependencies
            if str(ref) in op_by_id and op_by_id[str(ref)]["op"].get("op_type") in ("Mutate", "Invalidate")
        ]
        if not dependencies:
            reasons.append("state_dependency_edge_missing")
        elif not mutation_refs:
            reasons.append("state_dependency_mutation_reference_missing")
        evidence_rows = op.get("dependency_evidence")
        grounded_dependency_funcs = _grounded_evidence_functions(evidence_rows, source_contexts)
        expected_dependency_funcs = {
            str(op_by_id[str(ref)]["op"].get("func") or "").strip()
            for ref in dependencies if str(ref) in op_by_id
            and op_by_id[str(ref)]["op"].get("op_type") in ("Mutate", "Invalidate")
        }
        expected_dependency_funcs.discard("")
        reuse_func = str(op.get("func") or "").strip()
        if reuse_func:
            expected_dependency_funcs.add(reuse_func)
        if not evidence_rows:
            reasons.append("state_dependency_source_evidence_missing")
        elif not expected_dependency_funcs.issubset(grounded_dependency_funcs):
            reasons.append("state_dependency_evidence_must_cover_mutation_and_reuse_sources")
        check = {
            "check": "StateDependent",
            "op_id": op.get("id"),
            "depends_on": dependencies,
            "accepted": not reasons,
            "reason": reasons or None,
        }
        result["dependency_checks"].append(check)
        failed = [check] if reasons else []
        same_object_refs = [
            ref for ref in mutation_refs
            if item["alias_keys"] & ref["alias_keys"]
            and item["path_id"] == ref["path_id"]
        ]
        cross_path_refs = [
            ref for ref in mutation_refs
            if item["alias_keys"] & ref["alias_keys"]
            and item["path_id"] != ref["path_id"]
        ]
        if cross_path_refs:
            reasons.append("state_dependency_crosses_alternative_paths")
            check["accepted"] = False
            check["reason"] = reasons
            failed.append(check)
        if mutation_refs:
            same = bool(same_object_refs)
            identity = {
                "check": "DependencyObjectKey", "op_id": op.get("id"), "accepted": same,
                "reason": None if same else "state_dependency_object_key_mismatch",
            }
            result["object_key_checks"].append(identity)
            if not same:
                failed.append(identity)
        if same_object_refs:
            reuse_index = item["statement_index"]
            precedes = any(0 < ref["statement_index"] < reuse_index for ref in same_object_refs)
            order = {
                "check": "DependencyPrecedes", "op_id": op.get("id"), "accepted": precedes,
                "reason": None if precedes else "state_dependency_mutation_must_precede_reuse",
            }
            result["order_checks"].append(order)
            if not precedes:
                item["check"]["precedes"] = False
                failed.append(order)
        if not failed:
            valid_dependencies.append(check)
        else:
            result["rejected"].extend(failed)
            operation = item["check"]
            operation["accepted"] = False
            operation["reasons"].extend(reasons)
            operation["reasons"].extend(row["reason"] for row in failed if row is not check)

    for item in all_pair_ops:
        op = item["op"]
        rows = op.get("order_evidence")
        op_func = str(op.get("func") or "").strip()
        grounded = bool(op_func and op_func in _grounded_evidence_functions(rows, source_contexts))
        item["check"]["source_order_grounded"] = grounded
        if not grounded:
            item["check"]["accepted"] = False
            item["check"]["reasons"].append("source_order_evidence_not_grounded")
            if item["check"] not in result["rejected"]:
                result["rejected"].append(item["check"])

    for a, b in itertools.combinations(all_pair_ops, 2):
        same = bool(a["alias_keys"] & b["alias_keys"]
                    and a["identifier_present"] and b["identifier_present"])
        result["pair_checks"].append({"op_i": a["op"].get("id"), "op_j": b["op"].get("id"),
            "same_object_lexical": same, "accepted": same,
            "reason": None if same else "normalized_object_key_differs_or_identifier_missing"})
    parent: dict[str, str] = {}
    def find_key(key: str) -> str:
        parent.setdefault(key, key)
        if parent[key] != key:
            parent[key] = find_key(parent[key])
        return parent[key]
    for item in accepted:
        keys = sorted(k for k in item.get("_alias_keys", []) if k)
        if not keys:
            keys = [item["_normalized_object_key"]]
        roots = [find_key(k) for k in keys]
        root = min(roots)
        for candidate in keys:
            parent[find_key(candidate)] = root
    path_keys = sorted({
        (find_key(k), str(x.get("path_id") or "default"))
        for x in accepted for k in (x.get("_alias_keys") or {x["_normalized_object_key"]})
    })
    complete_paths = []
    for key, path_id in path_keys:
        group = [x for x in accepted
                 if find_key(next(iter(x.get("_alias_keys") or {x["_normalized_object_key"]}))) == key
                 and str(x.get("path_id") or "default") == path_id]
        est = [x["_stmt_index"] for x in group if x.get("op_type") == "Establish"]
        mut = [x["_stmt_index"] for x in group if x.get("op_type") in {"Mutate", "Invalidate"}]
        reuse = [x["_stmt_index"] for x in group if x.get("op_type") == "Reuse"]
        mutation_ids = {str(op.get("id")) for op in group if op.get("op_type") in {"Mutate", "Invalidate"}}
        reuse_ids = {str(op.get("id")) for op in group if op.get("op_type") == "Reuse"}
        group_has_dependency = not require_state_dependency or any(
            str(check["op_id"]) in reuse_ids
            and any(str(ref) in mutation_ids for ref in check["depends_on"])
            for check in valid_dependencies
        )
        if est and mut and reuse and group_has_dependency:
            complete_paths.append({"object_key": key, "path_id": path_id,
                                   "operation_ids": [str(x.get("id")) for x in group]})
        valid = not ((est and mut and max(est) >= min(mut)) or
                     (mut and reuse and max(mut) >= min(reuse)) or
                     (est and reuse and max(est) >= min(reuse)))
        source_order_grounded = all(x["check"].get("source_order_grounded") for x in group)
        valid = valid and source_order_grounded
        order_check = {"check": "Precedes", "object_key_normalized": key, "path_id": path_id,
                       "source_order_grounded": source_order_grounded,
            "establish_stmt_indices": est, "mutate_invalidate_stmt_indices": mut,
            "reuse_stmt_indices": reuse, "accepted": valid,
            "reason": None if valid else ("source_order_evidence_not_grounded" if not source_order_grounded
                                           else "lifecycle_order_must_be_establish_then_mutate_invalidate_then_reuse")}
        result["checks"].append(order_check)
        result["order_checks"].append(order_check)
        if not valid:
            for op in group:
                item = next((x for x in result["checks"] if x.get("id") == op.get("id")), None)
                if item:
                    item["precedes"] = False; item["accepted"] = False
                    item["reasons"].append("lifecycle_order_violation")
                    if item not in result["rejected"]: result["rejected"].append(item)
            accepted = [x for x in accepted if not (x["_normalized_object_key"] == key
                         and str(x.get("path_id") or "default") == path_id)]
    result["same_object_paths"] = complete_paths
    lifecycle_by_key: dict[str, set[str]] = {}
    for item in all_pair_ops:
        if item["identifier_present"]:
            lifecycle_by_key.setdefault(item["normalized"], set()).add(str(item["op"].get("op_type")))
    same_object_path = any(
        {"Establish", "Reuse"} <= kinds and bool(kinds & {"Mutate", "Invalidate"})
        for kinds in lifecycle_by_key.values()
    )
    path_check = {
        "check": "SameObject", "accepted": same_object_path,
        "reason": None if same_object_path else "no_same_object_establish_mutate_reuse_path",
    }
    result["object_key_checks"].append(path_check)
    if not same_object_path:
        result["checks"].append(path_check)
        result["rejected"].append(path_check)
    elif not complete_paths and not result["rejected"]:
        no_dependency = {"check": "StateDependent", "accepted": False,
                         "reason": "no_verified_lifecycle_dependency"}
        result["dependency_checks"].append(no_dependency)
        result["rejected"].append(no_dependency)
    result["accepted_ops"] = [{k: v for k, v in x.items() if not k.startswith("_")} for x in accepted]
    result["validation_passed"] = bool(complete_paths) and not result["rejected"]
    result["failure_reasons"] = sorted({
        reason for check in result["rejected"]
        for reason in (check["reason"] if isinstance(check.get("reason"), list)
                       else check.get("reasons", [check.get("reason")]))
        if reason
    })
    return result


def _coverage_run(command: Sequence[str] | str, sql: str, timeout_seconds: float,
                  extra_env: Mapping[str, str] | None = None) -> dict[str, Any]:
    argv = shlex.split(command) if isinstance(command, str) else [str(x) for x in command]
    try:
        env = os.environ.copy()
        env.update(dict(extra_env or {}))
        p = subprocess.run(argv, input=sql, text=True, capture_output=True,
                           timeout=timeout_seconds, check=False, env=env)
        raw = p.stdout.strip().splitlines()
        payload = json.loads(raw[-1]) if raw else {}
        if not isinstance(payload, dict): payload = {}
        return {**payload, "runner_returncode": p.returncode, "runner_stderr": p.stderr[-2000:]}
    except Exception as exc:
        return {"executed": False, "crashed": False, "hit_funcs": [], "error": str(exc), "runner_failed": True}


def _stable_functions(results: Sequence[Mapping[str, Any]]) -> set[str]:
    sets = [set(map(str, r.get("hit_funcs") or [])) for r in results]
    return set.intersection(*sets) if sets else set()


def _jaccard_noise(results: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    sets = [set(map(str, r.get("hit_funcs") or [])) for r in results]
    vals = []
    for a, b in itertools.combinations(sets, 2):
        vals.append(len(a & b) / len(a | b) if a | b else 1.0)
    return {"mean_pairwise_jaccard": round(sum(vals) / len(vals), 6) if vals else 1.0,
            "min_pairwise_jaccard": round(min(vals), 6) if vals else 1.0}


def _error_signature(result: Mapping[str, Any]) -> str:
    client_text = str(result.get("error") or "") + "\n" + str(result.get("stderr_tail") or "")
    for line in client_text.splitlines():
        if any(token in line.lower() for token in ("error:", "fatal:", "assert", "addresssanitizer", "terminated by signal", "pfree called", "server closed the connection")):
            return re.sub(r"\s+", " ", line.strip())[:500]
    server_text = str(result.get("server_log_tail") or "")
    for token in ("AddressSanitizer:", "TRAP: failed Assert", "client backend (PID"):
        for line in server_text.splitlines():
            if token in line and ("terminated by signal" in line or token != "client backend (PID"):
                return re.sub(r"\s+", " ", line.strip())[:500]
    return ""


def differential_confirm(full_sql: str, control_sql: str, coverage_command: Sequence[str] | str,
                         target_functions: Sequence[str], *, repeats: int = 5,
                         timeout_seconds: float = 120.0) -> dict[str, Any]:
    replay_env = {"SQLEEK_COV_DETECT_BACKEND_CRASH": "1", "SQLEEK_COV_INCLUDE_SERVER_LOG": "1"}
    full = [_coverage_run(coverage_command, full_sql, timeout_seconds, replay_env) for _ in range(repeats)]
    control = [_coverage_run(coverage_command, control_sql, timeout_seconds, replay_env) for _ in range(repeats)]
    full_stable, control_stable = _stable_functions(full), _stable_functions(control)
    full_errs = [_error_signature(x) for x in full]
    control_errs = [_error_signature(x) for x in control]
    stable_crash = bool(full and all(x.get("crashed") is True for x in full)
                        and not any(x.get("crashed") is True for x in control))
    stable_error = bool(full_errs and full_errs[0] and all(x == full_errs[0] for x in full_errs)
                        and not any(control_errs)) or stable_crash
    targets = set(map(str, target_functions))
    full_relevant, control_relevant = full_stable & targets, control_stable & targets
    coverage_diff = full_relevant != control_relevant
    stack_reached = sorted(fn for fn in targets if full and all(fn in str(x.get("server_log_tail", "")) for x in full))
    target_by_coverage = bool(full_stable & targets)
    confirm_by = "error" if stable_error else "coverage" if coverage_diff else "none"
    return {
        "executed": all(not x.get("runner_failed", False) for x in full),
        "sql_succeeded": all(x.get("executed") is True for x in full),
        "crashed": any(x.get("crashed") is True for x in full),
        "target_reached": target_by_coverage or bool(stack_reached),
        "target_reached_by": "coverage" if target_by_coverage else "server_backtrace" if stack_reached else "none",
        "stack_reached_functions": stack_reached,
        "dep_confirmed": confirm_by != "none", "confirm_by": confirm_by,
        "full": {"runs": full, "stable_functions": sorted(full_stable),
                 "stable_relevant_functions": sorted(full_relevant), "noise": _jaccard_noise(full)},
        "control": {"runs": control, "stable_functions": sorted(control_stable),
                    "stable_relevant_functions": sorted(control_relevant), "noise": _jaccard_noise(control)},
        "target_functions_compared": sorted(targets),
        "callee_available": len(targets) > 1,
        "coverage_difference": coverage_diff,
        "stable_error_signature": (full_errs[0] if full_errs and full_errs[0] else "stable_process_crash") if stable_error else None,
    }


def make_control_sql(sql: str, state_ops: Sequence[Mapping[str, Any]]) -> str:
    statements = split_sql_statements(sql)
    removed = {int(x.get("sql_stmt_index", 0)) for x in state_ops
               if x.get("op_type") in {"Mutate", "Invalidate"}}
    return "\n".join(s for i, s in enumerate(statements, 1) if i not in removed)


def summarize_reports(root: Path) -> dict[str, Any]:
    checks, seeds = [], []
    check_paths, seed_paths = [], []
    for path in root.rglob("check.json"):
        try:
            item = json.loads(path.read_text(encoding="utf-8")); checks.append(item); check_paths.append((path.parent.name, item))
        except Exception: pass
    for path in root.rglob("seeds.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line); seeds.append(item); seed_paths.append((path.parent.name, item))
            except Exception: pass
    reasons: dict[str, int] = {}
    passed_count = rejected_count = 0
    for report in checks:
        candidates = report.get("checks", [])
        if isinstance(report.get("static_checks"), dict):
            candidates = [report["static_checks"]]
        for candidate in candidates:
            is_pass = bool(candidate.get("validation_passed"))
            passed_count += int(is_pass)
            rejected_count += int(not is_pass)
            for item in candidate.get("rejected", []):
                for reason in item.get("reasons", []): reasons[reason] = reasons.get(reason, 0) + 1
                reason = item.get("reason")
                if reason: reasons[reason] = reasons.get(reason, 0) + 1
            if candidate.get("parse_error"):
                reason = candidate["parse_error"]
                reasons[reason] = reasons.get(reason, 0) + 1
    confirms: dict[str, int] = {}
    dynamic_rows = [row for row in seeds if row.get("confirmation_status") != "skipped" and row.get("executed") is not None]
    skipped_rows = [row for row in seeds if row.get("confirmation_status") == "skipped"]
    for row in dynamic_rows:
        k = row.get("confirm_by", "none"); confirms[k] = confirms.get(k, 0) + 1
    reason_total = sum(reasons.values())
    confirm_total = sum(confirms.values())
    candidate_total = passed_count + rejected_count
    noises = [x.get("noise", {}).get("mean_pairwise_jaccard") for row in seeds
              for x in (row.get("full", {}), row.get("control", {}))
              if isinstance(x.get("noise", {}).get("mean_pairwise_jaccard"), (int, float))]
    region_names = sorted({name for name, _ in check_paths} | {name for name, _ in seed_paths})
    by_region = {}
    for name in region_names:
        region_checks = [x for n, x in check_paths if n == name]
        region_seeds = [x for n, x in seed_paths if n == name]
        candidates = []
        for item in region_checks:
            candidates.extend([item["static_checks"]] if isinstance(item.get("static_checks"), dict)
                              else item.get("checks", []))
        checked_seeds = [x for x in region_seeds if x.get("confirmation_status") != "skipped" and x.get("executed") is not None]
        by_region[name] = {
            "sampled_seeds": len(region_seeds), "static_accepted": sum(bool(x.get("validation_passed")) for x in candidates),
            "static_rejected": sum(not bool(x.get("validation_passed")) for x in candidates),
            "dynamic_checked": len(checked_seeds), "dynamic_skipped": sum(x.get("confirmation_status") == "skipped" for x in region_seeds),
            "dep_confirmed": sum(bool(x.get("dep_confirmed")) for x in checked_seeds),
            "dep_confirmed_ratio": (sum(bool(x.get("dep_confirmed")) for x in checked_seeds) / len(checked_seeds)) if checked_seeds else None,
            "confirm_by": {k: sum(x.get("confirm_by", "none") == k for x in checked_seeds) for k in ("error", "coverage", "none")},
            "mean_jaccard_noise": round(sum(v for x in checked_seeds for v in (x.get("full", {}).get("noise", {}).get("mean_pairwise_jaccard"), x.get("control", {}).get("noise", {}).get("mean_pairwise_jaccard")) if isinstance(v, (int, float))) / max(1, sum(isinstance(v, (int, float)) for x in checked_seeds for v in (x.get("full", {}).get("noise", {}).get("mean_pairwise_jaccard"), x.get("control", {}).get("noise", {}).get("mean_pairwise_jaccard")))), 6) if checked_seeds else None,
        }
    return {"by_region": by_region, "check_reports": len(checks), "seeds": len(seeds),
            "validation_passed": passed_count,
            "validation_passed_ratio": (passed_count / candidate_total) if candidate_total else None,
            "validation_rejected_candidates": rejected_count,
            "validation_rejected_ratio": (rejected_count / candidate_total) if candidate_total else None,
            "rejection_reason_counts": reasons,
            "rejection_reason_ratios": {k: (v / reason_total) for k, v in reasons.items()} if reason_total else {},
            "dynamic_checked": len(dynamic_rows), "dynamic_skipped": len(skipped_rows),
            "dep_confirmed": sum(bool(x.get("dep_confirmed")) for x in dynamic_rows),
            "dep_confirmed_ratio": (sum(bool(x.get("dep_confirmed")) for x in dynamic_rows) / len(dynamic_rows)) if dynamic_rows else None,
            "confirm_by": confirms,
            "confirm_by_ratios": {k: (v / confirm_total) for k, v in confirms.items()} if confirm_total else {},
            "mean_jaccard_noise": round(sum(noises)/len(noises), 6) if noises else None}
