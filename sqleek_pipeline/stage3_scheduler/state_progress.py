"""Ordered state-transition progress from Stage 2 requirements and execution events."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

_TOKEN = re.compile(
    r"\{[A-Za-z_][A-Za-z_0-9]*\}"
    r"|--[^\n]*|/\*[\s\S]*?\*/"
    r"|'(?:''|\\.|[^'])*'"
    r'|"(?: "" | \\. | [^"] )*"'
    r"|\x60(?:\x60\x60|[^\x60])*\x60"
    r"|\[[^\]]*\]"
    r"|[A-Za-z_$][A-Za-z_0-9$]*|[0-9]+(?:\.[0-9]+)?|\s+|.",
    re.X,
)
_IDENT = re.compile(r"^[A-Za-z_$][A-Za-z_0-9$]*$")


def _tokens(sql: str) -> list[str]:
    return [
        token for token in _TOKEN.findall(sql)
        if token and not token.isspace() and not token.startswith("--")
        and not (token.startswith("/*") and token.endswith("*/"))
    ]


def split_sql_statements(sql: str) -> list[str]:
    """Split SQL at semicolons outside quoted strings and comments."""
    statements = []
    start = 0
    i = 0
    quote = ""
    dollar_tag = ""
    line_comment = False
    block_depth = 0
    while i < len(sql):
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < len(sql) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
            i += 1
            continue
        if block_depth:
            if ch == "/" and nxt == "*":
                block_depth += 1
                i += 2
            elif ch == "*" and nxt == "/":
                block_depth -= 1
                i += 2
            else:
                i += 1
            continue
        if dollar_tag:
            if sql.startswith(dollar_tag, i):
                i += len(dollar_tag)
                dollar_tag = ""
            else:
                i += 1
            continue
        if quote:
            if ch == quote:
                if nxt == quote:
                    i += 2
                else:
                    quote = ""
                    i += 1
            elif ch == "\\" and quote == "'" and nxt:
                i += 2
            else:
                i += 1
            continue
        if ch == "-" and nxt == "-":
            line_comment = True
            i += 2
        elif ch == "/" and nxt == "*":
            block_depth = 1
            i += 2
        elif ch in ("'", '"', chr(96)):
            quote = ch
            i += 1
        elif ch == "[":
            quote = "]"
            i += 1
        elif ch == "$":
            import re
            match = re.match(r"\$[A-Za-z_0-9]*\$", sql[i:])
            if match:
                dollar_tag = match.group(0)
                i += len(dollar_tag)
            else:
                i += 1
        elif ch == ";":
            statement = sql[start:i].strip()
            if statement:
                statements.append(statement + ";")
            start = i + 1
            i += 1
        else:
            i += 1
    tail = sql[start:].strip()
    if tail:
        statements.append(tail)
    return statements


def _identifier_value(token: str, dialect: str) -> str | None:
    if _IDENT.fullmatch(token):
        return token.lower()
    if len(token) >= 2 and token[0] == token[-1] and token[0] in ('"', "`"):
        return token[1:-1].replace(token[0] * 2, token[0])
    if token.startswith("[") and token.endswith("]"):
        return token[1:-1]
    return None


def _bind_template_statement(
    template_statement: str, executed_statement: str, placeholder: str, dialect: str
) -> str | None:
    from functools import lru_cache

    expected = _tokens(template_statement)
    actual = _tokens(executed_statement)
    marker = "{" + placeholder + "}"
    target_markers = {marker, chr(34) + marker + chr(34), chr(96) + marker + chr(96), "[" + marker + "]"}
    if not any(token in target_markers for token in expected):
        return None

    @lru_cache(maxsize=None)
    def match(i: int, j: int) -> tuple[bool, str | None]:
        if i == len(expected):
            return (j == len(actual), None)
        token = expected[i]
        if token in target_markers:
            if j >= len(actual):
                return (False, None)
            value = _identifier_value(actual[j], dialect)
            if value is None:
                return (False, None)
            ok, later_value = match(i + 1, j + 1)
            if ok and later_value not in (None, value):
                return (False, None)
            return (ok, value if ok else None)
        if token.startswith("{") and token.endswith("}"):
            for stop in range(j, len(actual) + 1):
                ok, later_value = match(i + 1, stop)
                if ok:
                    return (True, later_value)
            return (False, None)
        if j >= len(actual):
            return (False, None)
        if token[:1] in ("'", '"', "`", "["):
            equal = token == actual[j]
        else:
            equal = token.casefold() == actual[j].casefold()
        if not equal:
            return (False, None)
        return match(i + 1, j + 1)

    ok, value = match(0, 0)
    return value if ok else None


def ordered_prefix_progress(
    template: Mapping[str, Any],
    events: Sequence[Mapping[str, Any]] | None,
    *,
    dialect: str,
) -> dict[str, Any]:
    """Score the longest ordered prefix whose statements succeeded with stable bindings."""
    operations = template.get("state_ops")
    template_sql = template.get("template")
    if not isinstance(operations, list) or not operations or not isinstance(template_sql, str):
        return {"score": 0.0, "prefix": 0, "required": 0, "reason": "state_ops_unavailable", "bindings": {}}
    if not events:
        return {"score": 0.0, "prefix": 0, "required": len(operations), "reason": "execution_events_unavailable", "bindings": {}}

    template_statements = split_sql_statements(template_sql)
    by_index: dict[int, list[Mapping[str, Any]]] = {}
    for event in events:
        try:
            index = int(event.get("statement_index", 0))
        except (TypeError, ValueError):
            continue
        by_index.setdefault(index, []).append(event)

    try:
        ordered = sorted(
            (op for op in operations if isinstance(op, Mapping)),
            key=lambda op: (int(op.get("sql_stmt_index", 0)), int(op.get("sequence", 0))),
        )
    except (TypeError, ValueError):
        ordered = []
    if not ordered or len(ordered) != len(operations):
        return {"score": 0.0, "prefix": 0, "required": len(operations), "reason": "invalid_state_ops", "bindings": {}}

    bindings: dict[str, str] = {}
    prefix = 0
    for op in ordered:
        try:
            stmt_index = int(op.get("sql_stmt_index", 0))
        except (TypeError, ValueError):
            break
        placeholder = str(op.get("sql_placeholder") or "").strip()
        if stmt_index < 1 or stmt_index > len(template_statements) or not placeholder:
            break
        concrete_name = None
        matching_events = []
        for event in by_index.get(stmt_index, ()):
            if event.get("success") is not True:
                continue
            statement = event.get("sql")
            if not isinstance(statement, str):
                continue
            bound_name = _bind_template_statement(
                template_statements[stmt_index - 1], statement, placeholder, dialect
            )
            if bound_name is not None:
                matching_events.append((event, bound_name))
        if not matching_events:
            return {
                "score": prefix / len(ordered), "prefix": prefix, "required": len(ordered),
                "reason": "statement_execution_event_unavailable" if not by_index.get(stmt_index)
                          else "statement_sql_binding_unmatched",
                "bindings": bindings,
            }
        concrete_name = None

        expected_transition = str(op.get("op_type") or "")
        state_op_id = str(op.get("id") or "")
        event_match = None
        for event, bound_name in matching_events:
            observed_transition = str(event.get("transition") or event.get("op_type") or "")
            observed_id = str(event.get("state_op_id") or "")
            if observed_transition == expected_transition and (not state_op_id or observed_id == state_op_id):
                event_match = event
                concrete_name = bound_name
                break
        if event_match is None:
            return {
                "score": prefix / len(ordered), "prefix": prefix, "required": len(ordered),
                "reason": "state_transition_event_unavailable", "bindings": bindings,
            }

        observed_bindings = event_match.get("object_bindings")
        if not isinstance(observed_bindings, Mapping) or observed_bindings.get(placeholder) != concrete_name:
            return {
                "score": prefix / len(ordered), "prefix": prefix, "required": len(ordered),
                "reason": "runtime_object_binding_unavailable_or_mismatched", "bindings": bindings,
            }

        placeholder_key = "placeholder:" + placeholder
        object_key = re.sub(r"\s+", "", str(op.get("object_key") or "")).replace("->", "").replace(".", "").casefold()
        for key in (placeholder_key, "object:" + object_key if object_key else ""):
            if not key:
                continue
            bound = bindings.get(key)
            if bound is not None and bound != concrete_name:
                return {
                    "score": prefix / len(ordered), "prefix": prefix, "required": len(ordered),
                    "reason": "object_binding_changed", "bindings": bindings,
                }
            bindings[key] = concrete_name
        prefix += 1

    return {
        "score": prefix / len(ordered), "prefix": prefix, "required": len(ordered),
        "reason": "complete" if prefix == len(ordered) else "prefix_incomplete",
        "bindings": bindings,
    }


def load_events_for_seed(
    event_dirs: Sequence[str],
    seed_name: str,
    *,
    seed_bytes: bytes | None = None,
) -> list[dict[str, Any]]:
    """Return the most recent collected execution record for a queue seed."""
    seed_hash = hashlib.sha256(seed_bytes).hexdigest() if seed_bytes is not None else None
    records: list[dict[str, Any]] = []
    for directory in event_dirs:
        root = Path(directory)
        if not root.exists():
            continue
        for path in sorted(root.glob("*.jsonl")):
            try:
                for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        continue
                    name_match = Path(str(row.get("seed_file", ""))).name == seed_name
                    hash_match = seed_hash is not None and row.get("input_sha256") == seed_hash
                    if name_match or hash_match:
                        records.append(row)
            except (OSError, ValueError):
                continue
    return records[-1].get("events", []) if records else []


class StateEventIndex:
    """Incrementally index execution-event JSONL files by seed name and hash."""

    def __init__(self, event_dirs: Sequence[str]):
        self.event_dirs = [Path(directory) for directory in event_dirs]
        self._offsets: dict[Path, int] = {}
        self._by_name: dict[str, list[dict[str, Any]]] = {}
        self._by_path: dict[str, list[dict[str, Any]]] = {}
        self._by_hash: dict[str, list[dict[str, Any]]] = {}

    def refresh(self) -> None:
        for root in self.event_dirs:
            if not root.exists():
                continue
            for path in sorted(root.glob("*.jsonl")):
                try:
                    size = path.stat().st_size
                    offset = self._offsets.get(path, 0)
                    if size < offset:
                        offset = 0
                    with path.open("rb") as stream:
                        stream.seek(offset)
                        chunk = stream.read()
                    complete_end = chunk.rfind(b"\n") + 1
                    if complete_end == 0:
                        continue
                    self._offsets[path] = offset + complete_end
                    for raw_line in chunk[:complete_end].splitlines():
                        try:
                            row = json.loads(raw_line)
                        except (UnicodeDecodeError, ValueError):
                            continue
                        if not isinstance(row, dict):
                            continue
                        name = Path(str(row.get("seed_file", ""))).name
                        if name:
                            self._by_name.setdefault(name, []).append(row)
                        seed_path = str(row.get("seed_file") or "")
                        if seed_path:
                            self._by_path.setdefault(str(Path(seed_path)), []).append(row)
                        digest = str(row.get("input_sha256") or "").lower()
                        if digest:
                            self._by_hash.setdefault(digest, []).append(row)
                except OSError:
                    continue

    def get(self, seed_name: str, seed_bytes: bytes | None = None) -> list[dict[str, Any]]:
        if seed_bytes is not None:
            digest = hashlib.sha256(seed_bytes).hexdigest()
            records = self._by_hash.get(digest, [])
            if records:
                return self._events_with_trace(records[-1])
        records = self._by_path.get(str(Path(seed_name)), []) or self._by_name.get(Path(seed_name).name, [])
        if not records:
            return []
        return self._events_with_trace(records[-1])

    @staticmethod
    def _events_with_trace(record: Mapping[str, Any]) -> list[dict[str, Any]]:
        events = record.get("events", [])
        if not isinstance(events, list):
            events = []
        trace = record.get("function_trace", record.get("execution_trace"))
        if trace is None and isinstance(record.get("trace"), Mapping):
            trace = record["trace"].get("functions")
        result = []
        for event in events:
            if not isinstance(event, dict):
                continue
            row = dict(event)
            if trace is not None:
                row.setdefault("function_trace", trace)
            result.append(row)
        if trace is not None and not result:
            result.append({"event_kind": "trace", "function_trace": trace})
        return result
