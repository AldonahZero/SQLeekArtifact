#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import sys
import time

from collections import Counter
from pathlib import Path
try:
    from sql_template_matcher import match_sql_template
except ImportError:
    try:
        from sqleek_pipeline.stage2_setup.sql_template_matcher import match_sql_template
    except ImportError:
        match_sql_template = None

try:
    from state_progress import StateEventIndex, ordered_prefix_progress
except ImportError:
    from sqleek_pipeline.stage3_scheduler.state_progress import StateEventIndex, ordered_prefix_progress
from typing import Any, NamedTuple

_STATE_EVENT_INDICES: dict[str, StateEventIndex] = {}


def state_events_for_seed(dbms: str, seed: Path) -> list[dict]:
    event_dir = OUTPUT_DIR / f"{dbms}_memory" / "default" / "state_events"
    key = str(event_dir)
    index = _STATE_EVENT_INDICES.get(key)
    if index is None:
        index = StateEventIndex([key])
        _STATE_EVENT_INDICES[key] = index
    index.refresh()
    return index.get(str(seed), seed.read_bytes())


SQLEEK_ROOT = Path(os.environ.get("SQLEEK_ROOT", "/root/SQLeek"))
if SQLEEK_ROOT.exists():
    sys.path.insert(0, str(SQLEEK_ROOT))

try:
    from config import (
        BUG_TYPES,
        DBMS_LIST,
        HIGH_THRESHOLD,
        LOW_THRESHOLD,
        OUTPUT_DIR,
        POLL_INTERVAL,
        REPLICATE_N,
        SCHEDULER_LOG,
        TARGETS_DIR,
    )
except Exception:
    BUG_TYPES = ["memory", "logic"]
    DBMS_LIST = ["mysql", "mariadb", "postgres", "monetdb"]
    HIGH_THRESHOLD = 0.4
    LOW_THRESHOLD = 0.03
    OUTPUT_DIR = Path("/workspace/output")
    POLL_INTERVAL = 60
    REPLICATE_N = 5
    SCHEDULER_LOG = Path("/workspace/logs/scheduler.log")
    TARGETS_DIR = Path("/workspace/targets")

TARGETS_DIR = Path(os.environ.get("TARGET_DIR", os.environ.get("SQLEEK_TARGET_DIR", str(TARGETS_DIR))))
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", os.environ.get("SQLEEK_OUTPUT_DIR", str(OUTPUT_DIR))))
if "LOG_DIR" in os.environ and "SCHEDULER_LOG" not in os.environ and "SQLEEK_SCHEDULER_LOG" not in os.environ:
    SCHEDULER_LOG = Path(os.environ["LOG_DIR"]) / "scheduler.log"
else:
    SCHEDULER_LOG = Path(os.environ.get("SCHEDULER_LOG", os.environ.get("SQLEEK_SCHEDULER_LOG", str(SCHEDULER_LOG))))
POLL_INTERVAL = int(os.environ.get("POLL_INTERVAL", os.environ.get("SQLEEK_POLL_INTERVAL", str(POLL_INTERVAL))))
REPLICATE_N = int(os.environ.get("REPLICATE_N", os.environ.get("SQLEEK_REPLICATE_N", str(REPLICATE_N))))

RUNNING = True

# λ weights ordered-prefix progress; T is clamped to [0,1] and λ to [0,1].
def _lambda_weight(value: Any) -> float:
    weight = float(value)
    if not 0.0 <= weight <= 1.0:
        raise ValueError("lambda_weight must be in [0, 1] so lambda*T cannot exceed 1")
    return weight


LAMBDA_WEIGHT_DEFAULT = _lambda_weight(os.environ.get("SQLEEK_LAMBDA_WEIGHT", "0.26"))

# Runtime overrides; energy bounds and mapping are unchanged.
LOW_THRESHOLD_RUNTIME = LOW_THRESHOLD
HIGH_THRESHOLD_RUNTIME = HIGH_THRESHOLD
LAMBDA_WEIGHT_RUNTIME = LAMBDA_WEIGHT_DEFAULT
ENERGY_MIN_RUNTIME = 1
ENERGY_MAX_RUNTIME = int(os.environ.get("SQLEEK_ENERGY_MAX", "32"))
LOW_SCORE_ENERGY_RUNTIME = int(os.environ.get("SQLEEK_LOW_SCORE_ENERGY", "1"))
WRITE_ENERGY_RUNTIME = True

SUPPORTED_SEED_SUFFIXES = {".sql", ".test"}
SQL_LIKE_NUMERIC_SUFFIX = re.compile(r"\.\d+$")
TEMP_SEED_SUFFIXES = {".tmp", ".temp", ".swp", ".swo", ".bak"}
SQLRIGHT_MAX_FILE_BYTES = int(os.environ.get("SQLRIGHT_MAX_FILE_BYTES", str(1024 * 1024)))
MYSQLTEST_DIRECTIVES = {
    "append_file", "cat_file", "chmod", "connect", "connection", "copy_file",
    "dec", "delimiter", "diff_files", "disable_abort_on_error", "disable_info",
    "disable_metadata", "disable_parsing", "disable_ps_protocol", "disable_query_log",
    "disable_result_log", "disable_rpl_parse", "disable_warnings", "disconnect",
    "echo", "enable_abort_on_error", "enable_info", "enable_metadata",
    "enable_parsing", "enable_ps_protocol", "enable_query_log", "enable_result_log",
    "enable_rpl_parse", "enable_warnings", "error", "eval", "exec", "exit",
    "file_exists", "horizontal_results", "inc", "let", "list_files", "mkdir",
    "move_file", "perl", "query_get_value", "query_vertical", "real_sleep",
    "reap", "remove_file", "replace_column", "replace_regex", "replace_result",
    "require", "rmdir", "send", "send_eval", "shutdown_server", "skip", "sleep",
    "sorted_result", "source", "start_timer", "stop_timer", "system", "vertical_results",
    "write_file",
}


def stop(_signum, _frame) -> None:
    global RUNNING
    RUNNING = False


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)


def log(message: str) -> None:
    SCHEDULER_LOG.parent.mkdir(parents=True, exist_ok=True)
    with SCHEDULER_LOG.open("a", encoding="utf-8") as fp:
        fp.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    print(f"[seed_scheduler] {message}", flush=True)


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_duration(value: str) -> int:
    text = str(value).strip().lower()
    if not text:
        return 0
    if text[-1:] in {"s", "m", "h", "d"}:
        amount = float(text[:-1])
        scale = {"s": 1, "m": 60, "h": 3600, "d": 86400}[text[-1]]
        return int(amount * scale)
    return int(float(text))


def apply_scheduler_config(path: str | None) -> None:
    """Apply optional JSON config mounted with SCHEDULER_CONFIG.

    Supported keys intentionally mirror runtime flags so experiments can be
    reproduced by snapshotting a single config file.
    """
    if not path:
        return
    config_path = Path(path)
    if not config_path.exists():
        raise SystemExit(f"scheduler config not found: {config_path}")
    data = load_json(config_path, {})
    if not isinstance(data, dict):
        raise SystemExit(f"scheduler config must be a JSON object: {config_path}")

    global LOW_THRESHOLD_RUNTIME, HIGH_THRESHOLD_RUNTIME
    global LAMBDA_WEIGHT_RUNTIME, ENERGY_MIN_RUNTIME, ENERGY_MAX_RUNTIME
    global LOW_SCORE_ENERGY_RUNTIME, WRITE_ENERGY_RUNTIME, POLL_INTERVAL, REPLICATE_N

    if "low_threshold" in data:
        LOW_THRESHOLD_RUNTIME = float(data["low_threshold"])
    if "high_threshold" in data:
        HIGH_THRESHOLD_RUNTIME = float(data["high_threshold"])
    if "lambda_weight" in data:
        LAMBDA_WEIGHT_RUNTIME = _lambda_weight(data["lambda_weight"])
    if "energy_min" in data:
        ENERGY_MIN_RUNTIME = max(0, int(data["energy_min"]))
    if "energy_max" in data:
        ENERGY_MAX_RUNTIME = max(ENERGY_MIN_RUNTIME, int(data["energy_max"]))
    if "low_score_energy" in data:
        LOW_SCORE_ENERGY_RUNTIME = max(0, int(data["low_score_energy"]))
    if "write_energy" in data:
        WRITE_ENERGY_RUNTIME = bool(data["write_energy"])
    if "poll_interval" in data:
        POLL_INTERVAL = max(1, int(data["poll_interval"]))
    if "replicate_n" in data:
        REPLICATE_N = max(0, int(data["replicate_n"]))


def load_target_lines(dbms: str, bug_type: str = "memory") -> list[str]:
    candidates = [
        TARGETS_DIR / f"{dbms}_{bug_type}.txt",
        TARGETS_DIR / f"{dbms}.targets",
        TARGETS_DIR / "targets.txt",
    ]
    for path in candidates:
        if not path.exists():
            continue
        return [
            line.strip()
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
    return []


def load_distance_map(dbms: str) -> dict[str, float]:
    """Load optional Stage 1/2 distance data in common JSON or text layouts."""
    candidates = [
        TARGETS_DIR / f"{dbms}_distance.json",
        TARGETS_DIR / f"{dbms}_memory_distance.json",
        TARGETS_DIR / "distance.json",
        TARGETS_DIR / "distances.json",
        TARGETS_DIR / f"{dbms}_distance.txt",
        TARGETS_DIR / f"{dbms}_memory.distance.txt",
    ]
    out: dict[str, float] = {}
    for path in candidates:
        if not path.exists():
            continue
        if path.suffix == ".json":
            raw = load_json(path, {})
            if isinstance(raw, dict):
                raw = raw.get(dbms, raw.get("distances", raw))
                if isinstance(raw, dict):
                    for key, value in raw.items():
                        try:
                            out[str(key)] = float(value)
                        except (TypeError, ValueError):
                            continue
            continue
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.replace(",", " ").split()
            if len(parts) < 2:
                continue
            try:
                out[str(parts[0])] = float(parts[1])
            except ValueError:
                continue
    return out


def target_tokens(dbms: str, bug_type: str = "memory") -> set[str]:
    tokens: set[str] = set()
    for line in load_target_lines(dbms, bug_type):
        file_part = line.split(":", 1)[0]
        stem = Path(file_part).stem
        for piece in stem.replace("-", "_").replace(".", "_").split("_"):
            if piece:
                tokens.add(piece)
                tokens.add(piece.lower())
        tokens.add(line)
        tokens.add(line.lower())
    return tokens


def normalized_callchains(raw: dict) -> dict[str, list[dict]]:
    """Load per-DBMS chain rows for proximity scoring.

    Expects top-level keys like ``postgres``, ``sqlite``, ``mysql`` (each a list of
    dicts with ``functions``, ``depth``, ``target`` / ``entry``). Extra metadata keys
    (``source``, ``chains``, ``by_entry``, …) are ignored.
    """
    chains: dict[str, list[dict]] = {dbms: [] for dbms in DBMS_LIST}
    for dbms, entries in raw.items():
        if dbms not in chains:
            continue
        for entry in entries:
            funcs = [str(f) for f in entry.get("functions", [])]
            if not funcs:
                funcs = [str(entry.get("entry", "")), str(entry.get("target", ""))]
            funcs = [f for f in funcs if f]
            if not funcs:
                continue
            depth = int(entry.get("depth") or max(1, len(funcs) - 1))
            chains[dbms].append({
                "functions": funcs,
                "depth": max(1, depth),
                "entry": str(entry.get("entry") or funcs[0]),
                "target": str(entry.get("target") or funcs[-1]),
            })
    return chains


def seed_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def is_hidden_or_temp_seed(path: Path) -> bool:
    """Return true for hidden editor/temp files that must not enter fuzzing."""
    for part in path.parts:
        if part in {".", ".."}:
            continue
        if part.startswith("."):
            return True
    name = path.name
    if name.endswith("~"):
        return True
    return path.suffix.lower() in TEMP_SEED_SUFFIXES


def is_supported_seed_path(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_SEED_SUFFIXES or SQL_LIKE_NUMERIC_SUFFIX.search(path.name) is not None


def iter_seed_candidates(seed_dir: Path) -> list[Path]:
    """Deterministically scan recursive SQL seed candidates.

    The scanner deliberately ignores directories, symlinks, unsupported suffixes,
    and hidden temporary files. Empty files are returned so the caller can record
    an explicit rejection reason in manifests/logs.
    """
    candidates: list[Path] = []
    for path in seed_dir.rglob("*"):
        try:
            rel = path.relative_to(seed_dir)
        except ValueError:
            rel = path
        if is_hidden_or_temp_seed(rel):
            continue
        if path.is_symlink() or not path.is_file():
            continue
        if not is_supported_seed_path(path):
            continue
        candidates.append(path)
    return sorted(candidates, key=lambda p: str(p.relative_to(seed_dir)).lower())


def sanitize_seed_component(value: str) -> str:
    safe = []
    for ch in value:
        if ch.isalnum() or ch in {"-", "_", ".", ":", ",", "=", "+"}:
            safe.append(ch)
        elif ch in {"/", "\\"}:
            safe.append("__")
        else:
            safe.append("_")
    text = "".join(safe).strip("._")
    return text or "seed"


def runtime_seed_priority(path: Path) -> str:
    """Stable SQLRight input ordering; the mounted corpus itself is unchanged."""
    name = path.name
    if name.startswith("sqleek_memory__"):
        return "00"
    if name.startswith("select_only__"):
        return "01"
    if name.startswith("official__"):
        return "02"
    return "03"


def normalized_seed_name(seed_dir: Path, path: Path, digest: str) -> str:
    rel = path.relative_to(seed_dir)
    rel_no_ext = rel.with_suffix("")
    return f"{runtime_seed_priority(path)}__{sanitize_seed_component(rel_no_ext.as_posix())}__{digest[:12]}.sql"


def copy_seed_unique(src: Path, dst_dir: Path, name: str) -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    target = dst_dir / name
    if not target.exists():
        shutil.copy2(src, target)
        return target
    src_digest = hashlib.sha256(src.read_bytes()).hexdigest()
    try:
        if hashlib.sha256(target.read_bytes()).hexdigest() == src_digest:
            return target
    except OSError:
        pass
    stem = target.stem
    suffix = target.suffix or ".sql"
    idx = 1
    while True:
        candidate = dst_dir / f"{stem}_{idx}{suffix}"
        if not candidate.exists():
            shutil.copy2(src, candidate)
            return candidate
        idx += 1


def mysqltest_directive_reason(sql_text: str) -> str:
    """Detect mysqltest control directives that SQLRight should not receive."""
    for lineno, raw in enumerate(sql_text.splitlines(), start=1):
        line = raw.lstrip("\ufeff").strip()
        if not line:
            continue
        token = ""
        if line.startswith("--"):
            directive_text = line[2:].lstrip()
            if not directive_text:
                continue
            match = re.match(r"([A-Za-z_][A-Za-z0-9_]*)", directive_text)
            if match:
                token = match.group(1).lower()
        else:
            match = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\b", line)
            if match:
                token = match.group(1).lower()
        if token in MYSQLTEST_DIRECTIVES:
            return f"mysqltest_directive:{token}:line:{lineno}"
        if re.match(r"^(if|while)\s*\(", line, re.IGNORECASE):
            return f"mysqltest_directive:{token}:line:{lineno}"
        if re.match(r"^(--)?\s*(source|error|let|echo|connect|connection|disconnect|send|reap|sleep)\b", line, re.IGNORECASE):
            shown = line[:40].replace("\t", " ")
            return f"mysqltest_directive:{shown}:line:{lineno}"
    return ""


def classify_mysql_seed_bytes(data: bytes, original_extension: str) -> tuple[str, str]:
    if not data:
        return "rejected", "empty_file"
    text = data.decode("utf-8", errors="ignore")
    # Griffin-compatible MySQL seeds commonly use NUL as a statement separator.
    # Preserve those bytes and do not treat NUL alone as proof of non-SQL data.
    normalized_text = text.replace("\x00", "\n")
    if not normalized_text.strip():
        return "rejected", "blank_sql"
    reason = mysqltest_directive_reason(normalized_text)
    if reason:
        return "deferred", reason
    return "kept", ""


def covered_tokens_from_sql(sql_text: str) -> set[str]:
    """Extract tokens from SQL text only (no bitmap/filename)."""
    tokens: set[str] = set()
    for part in sql_text.replace("(", " ").replace(")", " ").replace(",", " ").replace(";", " ").split():
        cleaned = "".join(ch for ch in part if ch.isalnum() or ch in "_:")
        if cleaned:
            tokens.add(cleaned)
            tokens.add(cleaned.lower())
    return tokens


def execution_trace_reachability(function_trace: list[str], chains: list[dict]) -> tuple[float, list[dict]]:
    """Score the chain whose callchain function was observed most recently."""
    best_observation = None
    for chain_index, chain in enumerate(chains):
        functions = [str(fn) for fn in chain.get("functions", []) if str(fn)]
        if not functions:
            functions = [str(chain.get("entry", "")), str(chain.get("target", ""))]
            functions = [fn for fn in functions if fn]
        if not functions:
            continue
        function_positions: dict[str, int] = {
            fn.casefold(): position for position, fn in enumerate(functions)
        }
        for trace_index, observed in enumerate(function_trace):
            position = function_positions.get(str(observed).casefold())
            if position is None:
                continue
            observation = (trace_index, chain_index, position, chain, functions)
            if best_observation is None or trace_index > best_observation[0]:
                best_observation = observation

    if best_observation is None:
        return 0.0, []

    trace_index, chain_index, position, chain, functions = best_observation
    depth = max(0, int(chain.get("depth", max(0, len(functions) - 1))))
    target = str(chain.get("target") or functions[-1])
    if functions[position].casefold() == target.casefold():
        remaining = 0
    elif len(functions) <= 2 and position == 0:
        remaining = depth
    else:
        remaining = max(0, depth - position)
    score = 1.0 / (1.0 + remaining)
    return score, [{
        "chain_index": chain_index,
        "entry": str(chain.get("entry") or functions[0]),
        "target": target,
        "functions": functions,
        "last_reached_function": functions[position],
        "trace_index": trace_index,
        "remaining_depth": remaining,
        "score": score,
        "selection": "most_recent_trace_observation",
    }]

def _functions_from_events(events: list[dict] | None) -> list[str]:
    trace: list[str] = []
    trace_seen = False
    for event in events or []:
        raw = event.get("function_trace", event.get("execution_trace"))
        if isinstance(raw, dict):
            raw = raw.get("functions")
        if not trace_seen and isinstance(raw, (list, tuple)):
            trace.extend(str(item.get("function") or item.get("name") or "")
                         if isinstance(item, dict) else str(item) for item in raw)
            trace_seen = True
        elif not trace_seen and isinstance(raw, str):
            trace.extend(part.strip() for part in raw.split("->") if part.strip())
            trace_seen = True
        name = event.get("function")
        if event.get("event_kind") == "function" and name:
            trace.append(str(name))
    return [name for name in trace if name]


def _chains_for_template(template: dict, chains: list[dict]) -> list[dict]:
    entry_fn = str(template.get("entry_fn") or "")
    risk_functions = {str(fn) for fn in template.get("risk_functions", []) if fn}
    if not entry_fn and not risk_functions:
        return []
    direct = [
        chain for chain in chains
        if entry_fn and str(chain.get("entry") or "") == entry_fn
    ]
    if direct:
        return direct
    selected = []
    for chain in chains:
        functions = {str(fn) for fn in chain.get("functions", [])}
        functions.update({str(chain.get("entry") or ""), str(chain.get("target") or "")})
        if risk_functions and functions.intersection(risk_functions):
            selected.append(chain)
    return selected


def callchain_reachability(tokens: set[str], chains: list[dict]) -> tuple[float, list[dict]]:
    """Return max 1/(1+d) over SQL-text matches in static callchains.

    Available chains record entry-to-target depth and commonly list only the two
    endpoints. Entry matches use the recorded depth; target matches use d=0.
    Intermediate d is index-adjusted only when a full path is present.
    """
    lower_tokens = {str(token).lower() for token in tokens}
    best = 0.0
    matches = []
    for chain_index, chain in enumerate(chains):
        functions = [str(fn) for fn in chain.get("functions", []) if str(fn)]
        if not functions:
            functions = [str(chain.get("entry", "")), str(chain.get("target", ""))]
            functions = [fn for fn in functions if fn]
        if not functions:
            continue
        entry = str(chain.get("entry") or functions[0])
        target = str(chain.get("target") or functions[-1])
        depth = max(0, int(chain.get("depth", max(0, len(functions) - 1))))
        for index, function in enumerate(functions):
            if function.lower() not in lower_tokens:
                continue
            if function.lower() == target.lower():
                remaining = 0
            elif function.lower() == entry.lower() or len(functions) <= 2:
                remaining = depth
            else:
                remaining = max(0, depth - index)
            score = 1.0 / (1.0 + remaining)
            best = max(best, score)
            matches.append({
                "chain_index": chain_index, "entry": entry, "target": target,
                "functions": functions, "recorded_depth": depth,
                "matched_function": function, "remaining_depth": remaining, "score": score,
            })
    matches.sort(key=lambda row: (-row["score"], row["chain_index"], row["matched_function"].lower()))
    return best, matches

def queue_dirs() -> list[tuple[str, str, Path]]:
    dirs: list[tuple[str, str, Path]] = []
    for dbms in DBMS_LIST:
        for bug_type in BUG_TYPES:
            base = OUTPUT_DIR / f"{dbms}_{bug_type}" / "default" / "queue"
            if base.exists():
                dirs.append((dbms, bug_type, base))
        griffin_base = OUTPUT_DIR / f"{dbms}_memory" / "default" / "queue"
        if griffin_base.exists() and (dbms, "memory", griffin_base) not in dirs:
            dirs.append((dbms, "memory", griffin_base))
    return dirs


def load_weights() -> dict:
    default = {dbms: {bug_type: 1.0 for bug_type in BUG_TYPES} for dbms in DBMS_LIST}
    runtime_path = OUTPUT_DIR / ".scheduler" / "weights.json"
    data = load_json(runtime_path, None)
    if data is None:
        data = load_json(TARGETS_DIR / "weights.json", default)
    for dbms in DBMS_LIST:
        data.setdefault(dbms, {})
        for bug_type in BUG_TYPES:
            data[dbms].setdefault(bug_type, 1.0)
    return data


def save_runtime_weights(weights: dict) -> Path:
    path = OUTPUT_DIR / ".scheduler" / "weights.json"
    save_json(path, weights)
    return path


def load_phi_mapping() -> dict[str, list[str]]:
    """Load function->clause tags mapping (generated in stage1).

    Missing file is treated as an empty mapping.
    """
    path = TARGETS_DIR / "phi_mapping.json"
    if not path.exists():
        return {}
    try:
        raw = load_json(path, {})
    except Exception:
        return {}
    phi = raw.get("phi_mapping") if isinstance(raw, dict) else None
    if isinstance(phi, dict):
        # normalize values to list[str]
        out: dict[str, list[str]] = {}
        for k, v in phi.items():
            if isinstance(v, list):
                out[str(k)] = [str(x) for x in v if str(x).strip()]
        return out
    return {}


def seed_sql_clauses(sql_text: str) -> set[str]:
    """Extract SQL-text features corresponding to Stage 1 Phi labels.

    These lexical signatures estimate SQL constructs. They do not prove function
    execution, source-level behavior, or binding to a particular object.
    """
    upper = sql_text.upper()
    clauses: set[str] = set()

    if re.search(r"\bCREATE\s+TYPE\b", upper): clauses.add("CREATE_TYPE")
    if re.search(r"\bALTER\s+TYPE\b", upper): clauses.add("ALTER_TYPE")
    if re.search(r"\bDECLARE\b.*\bCURSOR\b", upper, re.S): clauses.add("CURSOR")
    if re.search(r"\bFETCH\b", upper): clauses.add("FETCH")
    if re.search(r"\bROW\s*\(", upper): clauses.add("ROW_CONSTRUCTOR")
    if re.search(r"\bPREPARE\b", upper): clauses.add("PREPARE")
    if re.search(r"\bEXECUTE\b", upper): clauses.add("EXECUTE_PREPARED")
    if "::" in sql_text or re.search(r"\bCAST\s*\(", upper):
        clauses.update({"CAST", "TYPE_COERCION"})
    if re.search(r"::\s*TEXT\b|\bAS\s+TEXT\b", upper):
        clauses.update({"CAST_TO_TEXT", "TEXT_OUTPUT"})
    if re.search(r"\bDECLARE\b.*\bCURSOR\b", upper, re.S) and re.search(r"\bFETCH\b", upper):
        clauses.add("CURSOR_FETCH")
    if re.search(r"\bTRIGGER\b", upper): clauses.add("TRIGGER")
    if re.search(r"(?:^|[;\s])BEGIN(?:\s|;|$)", upper): clauses.add("BEGIN")
    if re.search(r"\bCOMMIT\b", upper): clauses.add("COMMIT")
    if re.search(r"\b(?:ALTER\s+TABLE|DROP\s+\w+|RENAME\s+\w+)\b", upper): clauses.add("DDL")

    # Added labels from phi_mapping.json. UNKNOWN is intentionally excluded.
    rules = {
        "BINARY_PAYLOAD": r"\b(?:BINARY|VARBINARY|BLOB|LONGBLOB|BYTEA)\b|\bUNHEX\s*\(|\bX'[0-9A-F]*'|\b0X[0-9A-F]+",
        "COLUMN_STORE": r"\bCOLUMNSTORE\b|\bCOLUMN\s+STORE\b|\bCOLUMNAR\b",
        "COPY": r"(?:^|[;\s])COPY\b|\bLOAD\s+DATA\b",
        "EMBEDDED_API": r"\b(?:MONETDBE_QUERY(?:_INTERNAL)?|SQLITE3_(?:EXEC|PREPARE|STEP)|MYSQL_REAL_QUERY|PQEXEC(?:PARAMS)?)\s*\(",
        "MAL_EXECUTION": r"\bEXPLAIN\s+MAL\b|\bCALL\s+[A-Z_][A-Z0-9_$]*\s*\(",
        "MEMORY_ALLOCATION": r"\bCREATE\s+(?:TEMP|TEMPORARY)\s+TABLE\b|\bALLOCATE\b",
        "MEMORY_COPY": r"(?:^|[;\s])COPY\b|\bLOAD\s+DATA\b|\bINSERT\s+INTO\b[\s\S]*?\bSELECT\b|\bCREATE\s+(?:TEMPORARY\s+)?TABLE\b[\s\S]*?\bAS\s+SELECT\b|\bSELECT\b[\s\S]*?\bINTO\b",
        "MEMORY_MANAGEMENT": r"\bDEALLOCATE\b|\bDROP\s+(?:TEMP|TEMPORARY)\s+TABLE\b|\bTRUNCATE\b|\bLO_(?:CREATE|UNLINK)\s*\(",
        "QUERY_EXECUTION": r"\b(?:SELECT|INSERT|UPDATE|DELETE|MERGE|CALL|EXECUTE)\b",
        "RELATIONAL_OPTIMIZER": r"\b(?:JOIN|WHERE|GROUP\s+BY|HAVING|ORDER\s+BY|UNION|INTERSECT|EXCEPT)\b",
        "SELECT": r"\bSELECT\b",
        "SQL_ENGINE": r"(?:^|[;\s])(?:SELECT|INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|CALL|COPY)\b",
        "SQL_PARSE": r"\bWITH\s+(?:RECURSIVE\s+)?[A-Z_][A-Z0-9_$]*\s+AS\s*\(|\b(?:CASE\s+WHEN|OVER\s*\(|LATERAL\s|JSON_TABLE\s*\()|::\s*[A-Z_]",
        "SQL_REWRITE": r"\b(?:CREATE\s+(?:OR\s+REPLACE\s+)?VIEW|ALTER\s+VIEW|WITH\s+(?:RECURSIVE\s+)?[A-Z_][A-Z0-9_$]*\s+AS\s*\(|UNION\s+(?:ALL\s+)?SELECT|REPLACE\s+INTO)\b",
        "STREAM_IO": r"(?:^|[;\s])COPY\b[\s\S]*?\b(?:FROM|TO)\s+(?:STDIN|STDOUT|['\"])|\bLOAD\s+DATA\b|\bINTO\s+OUTFILE\b|\bINFILE\b",
        "STRING_FUNCTION": r"\b(?:CONCAT|CONCAT_WS|SUBSTRING|SUBSTR|REPLACE|LOWER|UPPER|TRIM|LTRIM|RTRIM|LENGTH|CHAR_LENGTH|POSITION|LPAD|RPAD|REGEXP_REPLACE)\s*\(",
    }
    for tag, pattern in rules.items():
        if re.search(pattern, upper, re.I | re.S):
            clauses.add(tag)
    return clauses

def replicate(seed: Path, score: float) -> None:
    digest = hashlib.sha1(seed.read_bytes()).hexdigest()[:12]
    for idx in range(REPLICATE_N):
        target = seed.parent / f"hi_val_score_{score:.3f}_{idx}_{digest}_{seed.name}"
        if not target.exists():
            shutil.copy2(seed, target)


def defer(seed: Path, dbms: str, bug_type: str) -> None:
    target_dir = OUTPUT_DIR / ".deferred" / dbms / bug_type
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / seed.name
    if target.exists():
        target = target_dir / f"{int(time.time())}_{seed.name}"
    # IMPORTANT: Do NOT remove/move queue entries during AFL++ dry run.
    # We only copy into .deferred/ for bookkeeping; the original queue file stays.
    shutil.copy2(seed, target)


def replicate_into_queue(seed: Path, queue_dir: Path, score: float, reason: str, copies: int | None = None) -> int:
    digest = hashlib.sha1(seed.read_bytes()).hexdigest()[:12]
    made = 0
    for idx in range(REPLICATE_N if copies is None else max(0, copies)):
        target = queue_dir / f"hi_val_{reason}_score_{score:.3f}_{idx}_{digest}_{seed.name}"
        if not target.exists():
            shutil.copy2(seed, target)
            made += 1
    return made


def defer_in_queue(seed: Path, queue_dir: Path) -> None:
    deferred = queue_dir.parent / ".deferred"
    deferred.mkdir(parents=True, exist_ok=True)
    target = deferred / seed.name
    if target.exists():
        target = deferred / f"{int(time.time())}_{seed.name}"
    # IMPORTANT: Keep queue/ stable; only copy to .deferred/.
    shutil.copy2(seed, target)


def online_skip_list_path(dbms: str) -> Path:
    """Host path visible in-container as /fuzz_output/.deferred/skip_list.txt."""
    return OUTPUT_DIR / f"{dbms}_memory" / ".deferred" / "skip_list.txt"


def mark_skip(dbms: str, seed_name: str) -> None:
    path = online_skip_list_path(dbms)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fp:
        fp.write(seed_name + "\n")


def generated_state_sql(dbms: str) -> str:
    """Generate a seed that pushes multi-statement state toward deeper targets."""
    if dbms == "postgres":
        return """-- SQLeek generated state seed: postgres
CREATE TYPE sqleek_t AS (a INT, b INT);
BEGIN;
DECLARE sqleek_c CURSOR FOR SELECT (1, 2)::sqleek_t;
FETCH sqleek_c;
ALTER TYPE sqleek_t ALTER ATTRIBUTE b TYPE TEXT;
FETCH sqleek_c;
COMMIT;
"""
    if dbms in {"mysql", "mariadb"}:
        return """-- SQLeek generated state seed: mysql-compatible
CREATE DATABASE IF NOT EXISTS sqleek_state;
USE sqleek_state;
DROP TABLE IF EXISTS sqleek_t;
CREATE TABLE sqleek_t (id INT PRIMARY KEY, a INT, b VARCHAR(32));
INSERT INTO sqleek_t VALUES (1, 7, 'x'), (2, 11, 'y');
PREPARE sqleek_stmt FROM 'SELECT id, CAST(a AS CHAR), b FROM sqleek_t WHERE a >= ? ORDER BY id';
SET @sqleek_v = 1;
EXECUTE sqleek_stmt USING @sqleek_v;
ALTER TABLE sqleek_t ADD COLUMN c TEXT;
UPDATE sqleek_t SET c = CONCAT(b, a);
EXECUTE sqleek_stmt USING @sqleek_v;
DEALLOCATE PREPARE sqleek_stmt;
"""
    if dbms == "monetdb":
        return """-- SQLeek generated state seed: monetdb
DROP TABLE IF EXISTS sqleek_t;
CREATE TABLE sqleek_t (id INT, a INT, b STRING);
INSERT INTO sqleek_t VALUES (1, 7, 'x'), (2, 11, 'y');
SELECT id, CAST(a AS STRING), b FROM sqleek_t WHERE a >= 1 ORDER BY id;
ALTER TABLE sqleek_t ADD COLUMN c STRING;
UPDATE sqleek_t SET c = b || CAST(a AS STRING);
SELECT id, c FROM sqleek_t WHERE c IS NOT NULL ORDER BY id;
"""
    return """-- SQLeek generated state seed: generic
CREATE TABLE sqleek_t (id INT, a INT);
INSERT INTO sqleek_t VALUES (1, 7);
SELECT * FROM sqleek_t;
ALTER TABLE sqleek_t ADD COLUMN b INT;
SELECT * FROM sqleek_t;
"""


def inject_combined_seed(queue_dir: Path, dbms: str) -> Path | None:
    """Inject a combined seed that enforces a DBMS-appropriate state sequence.

    This is a last-resort injection to avoid relying purely on mutation luck.
    """
    combined_path = queue_dir / "injected_combined_000.sql"
    if combined_path.exists():
        return combined_path

    combined_path.write_text(generated_state_sql(dbms), encoding="utf-8")
    return combined_path


def estimate_text_state_progress(sql_upper: str) -> dict[str, bool]:
    """Diagnostic text features; scheduler T is computed from execution events."""
    # Text checks are estimates, not runtime state evidence.
    # Basic presence checks
    has_create_type = "CREATE TYPE" in sql_upper
    has_cursor = ("DECLARE" in sql_upper and "CURSOR" in sql_upper)
    fetch_positions = [i for i in range(len(sql_upper)) if sql_upper.startswith("FETCH", i)]
    has_first_fetch = len(fetch_positions) >= 1
    has_alter_type = "ALTER TYPE" in sql_upper

    # Order-aware second fetch: must have ALTER TYPE after cursor, and a FETCH after that ALTER.
    cursor_pos = sql_upper.find("CURSOR")
    alter_pos = -1
    if cursor_pos != -1:
        # only consider ALTER TYPE after CURSOR declaration
        after_cursor = sql_upper[cursor_pos:]
        rel = after_cursor.find("ALTER TYPE")
        if rel != -1:
            alter_pos = cursor_pos + rel

    has_second_fetch = False
    if alter_pos != -1:
        for fp in fetch_positions:
            if fp > alter_pos:
                has_second_fetch = True
                break

    execute_positions = [i for i in range(len(sql_upper)) if sql_upper.startswith("EXECUTE", i)]
    select_positions = [i for i in range(len(sql_upper)) if sql_upper.startswith("SELECT", i)]
    ddl_positions = [
        pos for pos in (
            sql_upper.find("ALTER TABLE"),
            sql_upper.find("ALTER TYPE"),
            sql_upper.find("CREATE TABLE"),
            sql_upper.find("DROP TABLE"),
        )
        if pos >= 0
    ]
    first_state_exec = execute_positions[0] if execute_positions else (select_positions[0] if select_positions else -1)
    first_ddl_after_exec = -1
    if first_state_exec >= 0:
        after = [pos for pos in ddl_positions if pos > first_state_exec]
        first_ddl_after_exec = min(after) if after else -1
    exec_after_ddl = False
    if first_ddl_after_exec >= 0:
        exec_after_ddl = any(pos > first_ddl_after_exec for pos in execute_positions + select_positions)

    return {
        "CREATE_TYPE": has_create_type,
        "CURSOR": has_cursor,
        "FIRST_FETCH": has_first_fetch,
        "ALTER_TYPE": has_alter_type,
        "SECOND_FETCH": has_second_fetch,
        "PREPARE": "PREPARE" in sql_upper,
        "STATE_EXEC_BEFORE_DDL": first_state_exec >= 0,
        "DDL_AFTER_EXEC": first_ddl_after_exec >= 0,
        "STATE_EXEC_AFTER_DDL": exec_after_ddl,
    }



def clause_coverage_score(
    seed_clauses: set[str],
    chains: list[dict],
    phi_mapping: dict[str, list[str]],
) -> float:
    """Fraction of the DBMS callchains' distinct clause tags in the seed."""
    risk_tags = {
        tag.strip().upper()
        for chain in chains
        for fn in chain["functions"]
        for tag in phi_mapping.get(fn, [])
    }
    risk_tags.difference_update({"", "UNKNOWN"})
    if not risk_tags:
        return 0.0
    return len(seed_clauses & risk_tags) / len(risk_tags)


def target_lexical_affinity(tokens: set[str], dbms: str, bug_type: str = "memory") -> float:
    """Bounded target-token contribution to reachability.

    Stage 1 target files are source locations, while SQL seeds rarely contain C
    function names. This score is intentionally bounded and secondary; it lets
    hand-authored or generated seeds that name a component/function get a
    little credit when the seed text matches tokens from static target locations.
    """
    t_tokens = target_tokens(dbms, bug_type)
    if not t_tokens:
        return 0.0

    lower = {t.lower() for t in tokens}
    matches = {tok for tok in t_tokens if tok in tokens or tok.lower() in lower}
    if not matches:
        return 0.0

    distance = load_distance_map(dbms)
    if not distance:
        return min(0.2, len(matches) / max(1, len(t_tokens)))

    weighted = 0.0
    for match in matches:
        # Smaller distance means closer to target. Unknown entries receive the
        # weakest positive value.
        d = distance.get(match, distance.get(match.lower(), 1000.0))
        weighted += 1.0 / (1.0 + max(0.0, float(d)))
    return min(0.3, weighted / max(1, len(t_tokens)))


def load_template_index(dbms: str, bug_type: str = "memory") -> list[dict]:
    stage2_seeds = Path(os.environ.get(
        "SQLEEK_STAGE2_SEEDS_DIR",
        "/root/SQLeek/sqleek_pipeline/stage2_setup/output/seeds",
    ))
    candidates = [
        Path("/workspace/seeds") / dbms / bug_type / ".sqleek_template_index.json",
        Path("/workspace/seeds/.sqleek_template_index.json"),
        stage2_seeds / dbms / bug_type / ".sqleek_template_index.json",
        TARGETS_DIR / "template_index" / f"{dbms}_{bug_type}.json",
    ]
    for path in candidates:
        data = load_json(path, None)
        if isinstance(data, list):
            return [row for row in data if isinstance(row, dict)]
    return []


_SEED_REGION_INDEX_CACHE: dict[str, dict[str, dict]] = {}


def _seed_region_index(dbms: str, bug_type: str) -> dict[str, dict]:
    cache_key = f"{dbms}:{bug_type}"
    if cache_key in _SEED_REGION_INDEX_CACHE:
        return _SEED_REGION_INDEX_CACHE[cache_key]
    stage2_dir = Path(os.environ.get(
        "SQLEEK_STAGE2_SEEDS_DIR",
        "/root/SQLeek/sqleek_pipeline/stage2_setup/output/seeds",
    ))
    paths = [
        Path("/workspace/seeds") / dbms / bug_type / ".sqleek_seed_region_index.json",
        stage2_dir / dbms / bug_type / ".sqleek_seed_region_index.json",
    ]
    for path in paths:
        data = load_json(path, None)
        if isinstance(data, dict):
            _SEED_REGION_INDEX_CACHE[cache_key] = data
            return data
    _SEED_REGION_INDEX_CACHE[cache_key] = {}
    return {}


def resolve_seed_region_id(
    seed: Path, queue_dir: Path | None, dbms: str, bug_type: str
) -> str:
    index = _seed_region_index(dbms, bug_type)
    try:
        digest = hashlib.sha256(seed.read_bytes()).hexdigest()
    except OSError:
        digest = ""
    row = index.get(digest, {})
    if isinstance(row, dict) and row.get("risk_region_id"):
        return str(row["risk_region_id"])
    if isinstance(row, dict) and row.get("template_id"):
        return str(row["template_id"])

    # AFL++ queue entries record the source queue id; follow that lineage to
    # the original Stage 2 seed whose SQL hash maps to a risk region.
    if queue_dir is not None:
        visited = set()
        current = seed
        for _ in range(16):
            match = re.search(r"(?:^|,)src:(\d+)(?:,|$)", current.name)
            if not match:
                break
            parent_id = match.group(1)
            if parent_id in visited:
                break
            visited.add(parent_id)
            parents = sorted(queue_dir.glob(f"id:{parent_id},*"))
            if not parents:
                parents = sorted(queue_dir.glob(f"id:{parent_id}"))
            if not parents:
                break
            current = parents[0]
            try:
                parent_hash = hashlib.sha256(current.read_bytes()).hexdigest()
            except OSError:
                break
            parent_row = index.get(parent_hash, {})
            if isinstance(parent_row, dict):
                region = parent_row.get("risk_region_id") or parent_row.get("template_id")
                if region:
                    return str(region)
    return ""


class SeedScore(NamedTuple):
    reachability: float
    clause_coverage: float
    state_fraction: float
    target_affinity: float
    final: float
    state_hits: int
    state_conditions: int
    chain_reachability: float
    matched_chains: tuple
    label_coverage: float = 0.0
    template_status: str = "template_unavailable"
    template_id: str = ""
    template_match: object = None
    state_prefix: int = 0
    state_required: int = 0
    state_reason: str = "state_ops_unavailable"
    state_bindings: object = None
    risk_region_id: str = ""
    trace_available: bool = False
    events_available: bool = False

    @property
    def score_status(self) -> str:
        if self.template_status != "matched":
            return "not_computed"
        if not self.events_available:
            return "runtime_events_missing"
        return "computed_zero" if self.final == 0.0 else "computed"

    def log_fields(self) -> str:
        match_detail = ""
        if self.template_match is not None:
            rows = self.template_match.requirements
            misses = Counter(row.reason for row in rows if row.reason)
            match_detail = (
                f" C_match={sum(row.matched for row in rows)}/{len(rows)}"
                f" C_miss={dict(misses)}"
            )
        return (
            f"source=execution_trace R={self.reachability:.4f} R_chain={self.chain_reachability:.4f} "
            f"R_target={self.target_affinity:.4f} "
            f"C={self.clause_coverage:.4f} C_labels={self.label_coverage:.4f} "
            f"template={self.template_status}:{self.template_id}{match_detail} "
            f"T={self.state_fraction:.4f} T_prefix={self.state_prefix}/{self.state_required} "
            f"T_reason={self.state_reason} R_trace={'present' if self.trace_available else 'missing'} "
            f"events={'present' if self.events_available else 'missing'} score_status={self.score_status} "
            f"region={self.risk_region_id or 'unassigned'} final={self.final:.4f}"
        )


def score_seed(
    sql_text: str,
    dbms: str,
    chains: dict[str, list[dict]],
    phi_mapping: dict[str, list[str]],
    *,
    bug_type: str = "memory",
    templates: list[dict] | None = None,
    state_events: list[dict] | None = None,
    risk_region_id: str = "",
) -> SeedScore:
    """Score R/C/T against one selected risk-region template."""
    dbms_chains = chains.get(dbms, [])
    function_trace = _functions_from_events(state_events)
    label_coverage = clause_coverage_score(seed_sql_clauses(sql_text), dbms_chains, phi_mapping)

    dialect = {"postgres": "postgres", "mysql": "mysql",
               "mariadb": "mariadb", "monetdb": "monetdb"}.get(dbms.lower())
    candidates = []
    template_status = "template_unavailable"
    if match_sql_template is None:
        template_status = "template_matcher_unavailable"
    elif templates and not dialect:
        template_status = "template_dialect_unsupported"
    if templates and match_sql_template is not None and dialect:
        template_outcomes = set()
        for template_record in templates:
            if template_record.get("dbms", dbms) != dbms:
                continue
            if template_record.get("bug_type", bug_type) != bug_type:
                continue
            candidate_region_id = str(template_record.get("template_id") or "")
            if risk_region_id and candidate_region_id != risk_region_id:
                continue
            try:
                template_match = match_sql_template(sql_text, template_record, dialect=dialect)
            except (ValueError, TypeError, ImportError):
                template_outcomes.add("template_match_failed")
                continue
            if not risk_region_id and template_match.c <= 0.0:
                template_outcomes.add("no_template_match")
                continue
            region_chains = _chains_for_template(template_record, dbms_chains)
            chain_reachability, matched_chains = execution_trace_reachability(
                function_trace, region_chains
            )
            target_affinity = target_lexical_affinity(
                covered_tokens_from_sql(sql_text), dbms, bug_type=bug_type
            )
            reachability = min(1.0, chain_reachability + target_affinity)
            state_result = ordered_prefix_progress(
                template_record, state_events, dialect=dialect
            )
            state_fraction = min(1.0, max(0.0, float(state_result.get("score", 0.0))))
            candidate = {
                "region_id": str(template_record.get("template_id") or ""),
                "template_match": template_match,
                "template_record": template_record,
                "R": reachability,
                "R_chain": chain_reachability,
                "R_target": target_affinity,
                "C": float(template_match.c),
                "T": state_fraction,
                "state_result": state_result,
                "matched_chains": matched_chains,
            }
            # C,T in [0,1] and lambda is validated in [0,1], so lambda*T <= 1.
            candidate["final"] = candidate["R"] + candidate["C"] + LAMBDA_WEIGHT_RUNTIME * candidate["T"]
            candidates.append(candidate)
        if "no_template_match" in template_outcomes:
            template_status = "no_template_match"
        elif "template_match_failed" in template_outcomes:
            template_status = "template_match_failed"

    if candidates:
        selected = max(
            candidates,
            key=lambda item: (item["final"], item["region_id"]),
        )
        template_status = "matched"
        template_id = selected["region_id"]
        template_match = selected["template_match"]
        reachability = selected["R"]
        chain_reachability = selected["R_chain"]
        target_affinity = selected["R_target"]
        clause_coverage = selected["C"]
        state_result = selected["state_result"]
        matched = selected["matched_chains"]
        state_fraction = selected["T"]
        final = selected["final"]
    else:
        # Without an eligible template, region-specific scores stay at zero.
        template_id = ""
        template_match = None
        reachability = 0.0
        chain_reachability = 0.0
        target_affinity = 0.0
        clause_coverage = 0.0
        state_result = {
            "score": 0.0, "prefix": 0, "required": 0,
            "reason": "risk_region_template_unavailable" if template_status == "template_unavailable"
            else template_status,
            "bindings": {},
        }
        matched = []
        state_fraction = 0.0
        final = 0.0

    state_hits = int(state_result.get("prefix", 0))
    state_required = int(state_result.get("required", 0))
    return SeedScore(
        reachability, clause_coverage, state_fraction, target_affinity, final,
        state_hits, state_required, chain_reachability, tuple(matched),
        label_coverage, template_status, template_id, template_match,
        state_hits, state_required, str(state_result.get("reason", "")),
        state_result.get("bindings", {}), template_id, bool(function_trace), bool(state_events),
    )

def score_to_energy(score: float) -> int:
    if score < LOW_THRESHOLD_RUNTIME:
        return LOW_SCORE_ENERGY_RUNTIME
    if score >= HIGH_THRESHOLD_RUNTIME:
        return ENERGY_MAX_RUNTIME
    span = max(0.000001, HIGH_THRESHOLD_RUNTIME - LOW_THRESHOLD_RUNTIME)
    ratio = (score - LOW_THRESHOLD_RUNTIME) / span
    return max(ENERGY_MIN_RUNTIME, int(round(ENERGY_MIN_RUNTIME + ratio * (ENERGY_MAX_RUNTIME - ENERGY_MIN_RUNTIME))))


def energy_file_path(dbms: str) -> Path:
    return OUTPUT_DIR / f"{dbms}_memory" / ".deferred" / "energy.tsv"


def write_energy_line(fp, seed_name: str, score: float) -> int:
    energy = score_to_energy(score)
    fp.write(f"{seed_name}\t{score:.6f}\t{energy}\n")
    return energy


def write_energy(dbms: str, seed_name: str, score: float) -> int:
    if not WRITE_ENERGY_RUNTIME:
        return score_to_energy(score)
    path = energy_file_path(dbms)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fp:
        return write_energy_line(fp, seed_name, score)


def process_online_seeds(
    dbms: str,
    queue_dir: Path,
    chains: dict[str, list[dict]],
    seen: set[str],
    phi_mapping: dict[str, list[str]],
) -> int:
    weights = load_weights()
    changed_weights = False
    new_seen = 0


    for seed in sorted(queue_dir.glob("id:*")):
        if not seed.is_file() or seed.name.startswith(".") or seed.name.startswith("hi_val_"):
            continue
        if seed.name in seen:
            continue
        seen.add(seed.name)
        new_seen += 1

        state_events = state_events_for_seed(dbms, seed)
        scores = score_seed(
            seed_text(seed), dbms, chains, phi_mapping,
            templates=load_template_index(dbms, "memory"),
            state_events=state_events,
            risk_region_id=resolve_seed_region_id(seed, queue_dir, dbms, "memory"),
        )


        final = scores.final
        assigned_energy = write_energy(dbms, seed.name, final)
        log(
            f"{dbms}/memory: {seed.name} {scores.log_fields()} "
            f"energy={assigned_energy}"
        )

        if final > HIGH_THRESHOLD_RUNTIME:
            weights[dbms]["memory"] = round(float(weights[dbms]["memory"]) + final, 6)
            changed_weights = True
            log(f"{dbms}/memory: scheduled high-value seed {seed.name} via energy_file energy={assigned_energy}")
        elif final >= LOW_THRESHOLD_RUNTIME and assigned_energy > ENERGY_MIN_RUNTIME:
            log(f"{dbms}/memory: scheduled medium-value seed {seed.name} via energy_file energy={assigned_energy}")
        elif final < LOW_THRESHOLD_RUNTIME:
            try:
                mark_skip(dbms, seed.name)
                log(f"{dbms}/memory: scheduled low-value seed {seed.name} energy={assigned_energy}")
            except OSError as exc:
                log(f"{dbms}/memory: failed to mark skip for {seed.name}: {exc}")

    if changed_weights:
        path = save_runtime_weights(weights)
        log(f"updated runtime weights {path}")

    return new_seen


def run_online_scheduler(dbms: str, duration_s: int | None, inject_after_cycles: int) -> None:
    raw_chains = load_json(TARGETS_DIR / "callchains.json", {})
    chains = normalized_callchains(raw_chains)
    phi_mapping = load_phi_mapping()

    queue_dir = OUTPUT_DIR / f"{dbms}_memory" / "default" / "queue"
    seen: set[str] = set()
    cycle = 0
    injected = False
    start = time.time()

    log(f"online scheduler started dbms={dbms} poll={POLL_INTERVAL}s queue={queue_dir}")

    while RUNNING:
        if duration_s is not None and time.time() - start >= duration_s:
            log("online scheduler duration reached; stopping")
            break

        cycle += 1
        if not queue_dir.exists():
            log(f"[cycle {cycle}] queue not ready: {queue_dir}")
            time.sleep(POLL_INTERVAL)
            continue

        new_seen = process_online_seeds(dbms, queue_dir, chains, seen, phi_mapping)
        if new_seen:
            log(f"[cycle {cycle}] processed new seeds: {new_seen}")
        else:
            log(f"[cycle {cycle}] no new seeds")

        # No direct queue injection here: the closed loop feeds AFL through
        # energy.tsv, and AFL applies it when the queue entry is actually fuzzed.
        if not injected and cycle >= inject_after_cycles:
            injected = True
            log(f"[cycle {cycle}] direct queue injection disabled; scheduler feedback is energy_file")

        time.sleep(POLL_INTERVAL)

    log("online scheduler stopped")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="SQLeek Stage 3 seed scheduler")
    p.add_argument("--mode", choices=["offline", "online", "prefilter", "energy-plan"], default="offline")
    p.add_argument("--dbms", choices=DBMS_LIST, default="postgres")
    p.add_argument("--duration", type=int, default=0, help="seconds; 0 means run until interrupted")
    p.add_argument("--duration-text", type=str, default="", help="duration with suffix, e.g. 60s, 24h")
    p.add_argument("--inject-after-cycles", type=int, default=5, help="inject combined seed after N poll cycles")
    p.add_argument("--seed-dir", type=str, default="", help="prefilter: input seeds directory")
    p.add_argument("--out-keep-dir", type=str, default="", help="prefilter: output keep directory")
    p.add_argument("--out-deferred-dir", type=str, default="", help="prefilter: output deferred directory")
    p.add_argument("--config", type=str, default=os.environ.get("SCHEDULER_CONFIG", ""), help="scheduler JSON config")
    p.add_argument("--target-dir", type=str, default="", help="override target artifact directory")
    p.add_argument("--output-dir", type=str, default="", help="override scheduler/fuzzer output directory")
    p.add_argument("--log-file", type=str, default="", help="override scheduler log file")
    p.add_argument("--poll-interval", type=int, default=None, help="override scheduler poll interval")
    p.add_argument("--replicate-n", type=int, default=None, help="override high-score replication count")
    p.add_argument("--low-threshold", type=float, default=None, help="override LOW_THRESHOLD (default from config.py)")
    p.add_argument("--high-threshold", type=float, default=None, help="override HIGH_THRESHOLD (default from config.py)")
    p.add_argument("--lambda-weight", type=float, default=None, help="lambda in RAS = R + C + lambda*T (default 0.26)")
    p.add_argument("--energy-max", type=int, default=None, help="max mutation energy written to energy.tsv")
    return p.parse_args()


def process_once(chains: dict[str, list[dict]], seen: set[str]) -> None:
    weights = load_weights()
    changed_weights = False
    phi_mapping = load_phi_mapping()

    for dbms, bug_type, qdir in queue_dirs():
        for seed in sorted(qdir.iterdir()):
            if not seed.is_file() or seed.name.startswith("."):
                continue
            key = str(seed.resolve())
            if key in seen or seed.name.startswith("hi_val_"):
                continue
            seen.add(key)

            state_events = state_events_for_seed(dbms, seed)
            scores = score_seed(
                seed_text(seed), dbms, chains, phi_mapping, bug_type=bug_type,
                templates=load_template_index(dbms, bug_type), state_events=state_events,
                risk_region_id=resolve_seed_region_id(seed, qdir, dbms, bug_type),
            )
            score = scores.final
            energy = write_energy(dbms, seed.name, score)
            log(
                f"{dbms}/{bug_type}: {seed.name} {scores.log_fields()} "
                f"energy={energy}"
            )

            if score > HIGH_THRESHOLD_RUNTIME:
                replicate(seed, score)
                weights[dbms][bug_type] = round(float(weights[dbms][bug_type]) + score, 6)
                changed_weights = True
                log(f"{dbms}/{bug_type}: replicated high-value seed {seed.name}")
            elif score < LOW_THRESHOLD_RUNTIME:
                try:
                    defer(seed, dbms, bug_type)
                    log(f"{dbms}/{bug_type}: deferred low-value seed {seed.name}")
                except OSError as exc:
                    log(f"{dbms}/{bug_type}: failed to defer {seed.name}: {exc}")

    if changed_weights:
        path = save_runtime_weights(weights)
        log(f"updated runtime weights {path}")


def run_energy_plan(dbms: str, seed_dir: Path) -> Path:
    """Write deterministic SQLeek energy assignments for AFL input seeds.

    This file is consumed by the SQLRight AFL patch. It is written before AFL
    starts so initial seeds are scheduled by energy rather than copied into the
    output queue after AFL has already built its in-memory queue.
    """
    raw_chains = load_json(TARGETS_DIR / "callchains.json", {})
    chains = normalized_callchains(raw_chains)
    phi_mapping = load_phi_mapping()
    path = energy_file_path(dbms)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    count = 0
    total_energy = 0
    with tmp.open("w", encoding="utf-8") as fp:
        fp.write("# seed_name\tscore\tassigned_energy\n")
        for seed in sorted(seed_dir.iterdir(), key=lambda x: x.name.lower()):
            if not seed.is_file() or seed.name.startswith(".") or seed.stat().st_size <= 0:
                continue
            text = seed_text(seed)
            scores = score_seed(
                text, dbms, chains, phi_mapping,
                templates=load_template_index(dbms, "memory"),
                risk_region_id=resolve_seed_region_id(seed, seed_dir, dbms, "memory"),
            )
            energy = write_energy_line(fp, seed.name, scores.final)
            count += 1
            total_energy += energy
            log(f"energy_plan {dbms}/memory: {seed.name} {scores.log_fields()} energy={energy}")
    os.replace(tmp, path)
    log(f"energy_plan complete dbms={dbms} seeds={count} total_assigned_energy={total_energy} path={path}")
    return path


def run_prefilter(dbms: str, seed_dir: Path, out_keep_dir: Path, out_deferred_dir: Path) -> int:
    """Prefilter Stage2 seeds before starting AFL++.

    We decide *before* fuzzing which seeds should be in the initial corpus,
    so AFL++ dry run never races with a scheduler that mutates queue/.

    This is a compatibility prefilter only: it rejects empty/binary seeds and
    defers mysqltest control scripts that SQLRight cannot safely execute as raw
    SQL. Directed scoring and energy assignment remain in the online scheduler.
    """
    out_keep_dir.mkdir(parents=True, exist_ok=True)
    out_deferred_dir.mkdir(parents=True, exist_ok=True)
    rejected_dir = out_deferred_dir.parent / "rejected_initial"
    rejected_dir.mkdir(parents=True, exist_ok=True)

    kept = 0
    deferred = 0
    rejected = 0
    total = 0
    extension_counts = {".sql": 0, ".test": 0}
    for p in iter_seed_candidates(seed_dir):
        total += 1
        ext = p.suffix.lower()
        extension_counts[ext] = extension_counts.get(ext, 0) + 1
        try:
            data = p.read_bytes()
        except OSError as exc:
            rejected += 1
            log(f"prefilter rejected unreadable seed {p}: {exc}")
            continue
        digest = hashlib.sha256(data).hexdigest()
        name = normalized_seed_name(seed_dir, p, digest)
        if len(data) > SQLRIGHT_MAX_FILE_BYTES:
            copy_seed_unique(p, out_deferred_dir, name)
            deferred += 1
            log(
                f"prefilter deferred {p.relative_to(seed_dir)} "
                f"reason=sqlright_max_file_exceeded:size:{len(data)}:limit:{SQLRIGHT_MAX_FILE_BYTES}"
            )
            continue
        status, reason = classify_mysql_seed_bytes(data, ext)
        if status == "kept":
            copy_seed_unique(p, out_keep_dir, name)
            kept += 1
        elif status == "deferred":
            copy_seed_unique(p, out_deferred_dir, name)
            deferred += 1
            log(f"prefilter deferred {p.relative_to(seed_dir)} reason={reason}")
        else:
            copy_seed_unique(p, rejected_dir, name)
            rejected += 1
            log(f"prefilter rejected {p.relative_to(seed_dir)} reason={reason}")

    log(
        f"prefilter dbms={dbms} seeds_in={total} kept={kept} deferred={deferred} rejected={rejected} "
        f"sql={extension_counts.get('.sql', 0)} test={extension_counts.get('.test', 0)} "
        f"keep_dir={out_keep_dir} deferred_dir={out_deferred_dir} rejected_dir={rejected_dir}"
    )
    return kept

def main() -> None:
    args = parse_args()
    global LOW_THRESHOLD_RUNTIME, HIGH_THRESHOLD_RUNTIME, LAMBDA_WEIGHT_RUNTIME
    global TARGETS_DIR, OUTPUT_DIR, SCHEDULER_LOG, POLL_INTERVAL, REPLICATE_N, ENERGY_MAX_RUNTIME

    if args.target_dir:
        TARGETS_DIR = Path(args.target_dir)
    if args.output_dir:
        OUTPUT_DIR = Path(args.output_dir)
    if args.log_file:
        SCHEDULER_LOG = Path(args.log_file)
    apply_scheduler_config(args.config)
    if args.poll_interval is not None:
        POLL_INTERVAL = max(1, int(args.poll_interval))
    if args.replicate_n is not None:
        REPLICATE_N = max(0, int(args.replicate_n))
    if args.low_threshold is not None:
        LOW_THRESHOLD_RUNTIME = float(args.low_threshold)
    if args.high_threshold is not None:
        HIGH_THRESHOLD_RUNTIME = float(args.high_threshold)
    if args.lambda_weight is not None:
        LAMBDA_WEIGHT_RUNTIME = _lambda_weight(args.lambda_weight)
    if args.energy_max is not None:
        ENERGY_MAX_RUNTIME = max(ENERGY_MIN_RUNTIME, int(args.energy_max))

    if args.mode == "online":
        duration_value = parse_duration(args.duration_text) if args.duration_text else args.duration
        duration_s = None if duration_value <= 0 else int(duration_value)
        run_online_scheduler(args.dbms, duration_s=duration_s, inject_after_cycles=int(args.inject_after_cycles))
        return
    if args.mode == "prefilter":
        if not args.seed_dir or not args.out_keep_dir or not args.out_deferred_dir:
            raise SystemExit("prefilter mode requires --seed-dir --out-keep-dir --out-deferred-dir")
        kept = run_prefilter(
            args.dbms,
            seed_dir=Path(args.seed_dir),
            out_keep_dir=Path(args.out_keep_dir),
            out_deferred_dir=Path(args.out_deferred_dir),
        )
        if kept <= 0:
            raise SystemExit("prefilter produced empty keep set; refusing to proceed")
        return
    if args.mode == "energy-plan":
        if not args.seed_dir:
            raise SystemExit("energy-plan mode requires --seed-dir")
        run_energy_plan(args.dbms, Path(args.seed_dir))
        return

    raw_chains = load_json(TARGETS_DIR / "callchains.json", {})
    chains = normalized_callchains(raw_chains)
    seen: set[str] = set()
    log("scheduler started (offline)")

    while RUNNING:
        process_once(chains, seen)
        for _ in range(POLL_INTERVAL):
            if not RUNNING:
                break
            time.sleep(1)

    log("scheduler stopped (offline)")


if __name__ == "__main__":
    main()
