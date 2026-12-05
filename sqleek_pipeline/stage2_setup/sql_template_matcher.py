from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

Name = tuple[str, ...]
Identity = tuple[str, Name]
OperationKind = Literal[
    "CREATE_TYPE", "ALTER_TYPE", "CAST", "CREATE_VIEW", "ALTER_VIEW",
    "SELECT", "PREPARE", "EXECUTE",
]
ObjectRole = Literal[
    "defined_type", "altered_type", "target_type",
    "defined_view", "altered_view", "referenced_view",
    "defined_statement", "referenced_statement",
]
UnmatchedReason = Literal["missing_operation", "binding_mismatch", "unsupported_syntax"]

_ROLES = {
    ("CREATE_TYPE", "defined_type"): "type",
    ("ALTER_TYPE", "altered_type"): "type",
    ("CAST", "target_type"): "type",
    ("CREATE_VIEW", "defined_view"): "relation",
    ("ALTER_VIEW", "altered_view"): "relation",
    ("SELECT", "referenced_view"): "relation",
    ("PREPARE", "defined_statement"): "statement",
    ("EXECUTE", "referenced_statement"): "statement",
}
_DEFINITIONS = {"defined_type", "defined_view", "defined_statement"}
_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z_0-9]*)\}")


@dataclass(frozen=True)
class OperationRequirement:
    operation: OperationKind
    role: ObjectRole
    placeholder: str | None = None
    object_name: Name | None = None
    in_prepare: bool | None = None


@dataclass(frozen=True)
class RequirementMatch:
    requirement: OperationRequirement
    object_name: Name | None = None
    reason: UnmatchedReason | None = None

    @property
    def matched(self) -> bool:
        return self.reason is None


@dataclass(frozen=True)
class TemplateMatch:
    c: float
    requirements: tuple[RequirementMatch, ...]


@dataclass(frozen=True)
class _Operation:
    kind: OperationKind
    name: Name | None
    in_prepare: bool = False



_TOKEN_RE = re.compile(
    r"\{[A-Za-z_][A-Za-z_0-9]*\}"
    r"|--[^\n]*|/\*[\s\S]*?\*/"
    r"|'(?:''|\\.|[^'])*'"
    r'|"(?: "" | \\. | [^"] )*"'
    r"|\x60(?:\x60\x60|[^\x60])*\x60"
    r"|\[[^\]]*\]"
    r"|::|[A-Za-z_$][A-Za-z_0-9$]*|[0-9]+(?:\.[0-9]+)?|.",
    re.X,
)
_SUPPORTED_DIALECTS = {"postgres", "postgresql", "mysql", "mariadb", "monetdb"}


def _identifier(token: str) -> str | None:
    if not token:
        return None
    if token.startswith('"') and token.endswith('"'):
        return token[1:-1].replace('""', '"')
    if token.startswith(chr(96)) and token.endswith(chr(96)):
        return token[1:-1].replace(chr(96) * 2, chr(96))
    if token.startswith("[") and token.endswith("]"):
        return token[1:-1]
    if re.fullmatch(r"[A-Za-z_$][A-Za-z_0-9$]*", token):
        return token.lower()
    return None


def _tokenize(sql: str) -> list[str]:
    return [
        token for token in _TOKEN_RE.findall(sql)
        if token and not token.isspace() and not token.startswith("--")
        and not (token.startswith("/*") and token.endswith("*/"))
    ]


def _name_at(tokens: list[str], index: int) -> tuple[Name | None, int]:
    parts: list[str] = []
    cursor = index
    while cursor < len(tokens):
        value = _identifier(tokens[cursor])
        if value is None:
            break
        parts.append(value)
        cursor += 1
        if cursor >= len(tokens) or tokens[cursor] != ".":
            break
        cursor += 1
    if not parts or len(parts) > 2:
        return None, index
    return tuple(parts), cursor


def _split_tokens(tokens: list[str]) -> list[list[str]]:
    result: list[list[str]] = []
    current: list[str] = []
    depth = 0
    for token in tokens:
        if token == "(":
            depth += 1
        elif token == ")":
            depth = max(0, depth - 1)
        if token == ";" and depth == 0:
            if current:
                result.append(current)
            current = []
        else:
            current.append(token)
    if current:
        result.append(current)
    return result


def _parse_operations(
    sql: str, *, strict: bool = False, dialect: str = "postgres"
) -> tuple[list[_Operation], bool]:
    dialect = dialect.lower()
    if dialect not in _SUPPORTED_DIALECTS:
        if strict:
            raise ValueError(f"Unsupported SQL dialect: {dialect}")
        return [], True

    statements = _split_tokens(_tokenize(sql))
    operations: list[_Operation] = []
    parse_failed = False

    for statement in statements:
        upper = [token.upper() for token in statement]
        in_prepare = bool(upper and upper[0] == "PREPARE")

        if upper and upper[0] == "CREATE":
            cursor = 1
            if upper[cursor:cursor + 2] == ["OR", "REPLACE"]:
                cursor += 2
            if cursor < len(upper) and upper[cursor] in {"TEMP", "TEMPORARY"}:
                cursor += 1
            if cursor < len(upper) and upper[cursor] == "TYPE":
                cursor += 1
                if upper[cursor:cursor + 3] == ["IF", "NOT", "EXISTS"]:
                    cursor += 3
                name, _ = _name_at(statement, cursor)
                if name is None:
                    parse_failed = True
                else:
                    operations.append(_Operation("CREATE_TYPE", name))
            elif cursor < len(upper) and upper[cursor] == "MATERIALIZED":
                cursor += 1
                if cursor < len(upper) and upper[cursor] == "VIEW":
                    cursor += 1
                    if upper[cursor:cursor + 3] == ["IF", "NOT", "EXISTS"]:
                        cursor += 3
                    name, _ = _name_at(statement, cursor)
                    if name is None:
                        parse_failed = True
                    else:
                        operations.append(_Operation("CREATE_VIEW", name))
            elif cursor < len(upper) and upper[cursor] == "VIEW":
                cursor += 1
                if upper[cursor:cursor + 3] == ["IF", "NOT", "EXISTS"]:
                    cursor += 3
                name, _ = _name_at(statement, cursor)
                if name is None:
                    parse_failed = True
                else:
                    operations.append(_Operation("CREATE_VIEW", name))

        if upper[:2] == ["ALTER", "TYPE"]:
            name, _ = _name_at(statement, 2)
            if name is None:
                parse_failed = True
            else:
                operations.append(_Operation("ALTER_TYPE", name))

        if upper[:2] == ["ALTER", "VIEW"]:
            name, _ = _name_at(statement, 2)
            if name is None:
                parse_failed = True
            else:
                operations.append(_Operation("ALTER_VIEW", name))

        # The relation named by FROM/JOIN is part of the SELECT requirement.
        # This also finds relations in nested queries and CREATE VIEW bodies.
        if "SELECT" in upper:
            cursor = 0
            while cursor < len(statement):
                if upper[cursor] in {"FROM", "JOIN"}:
                    name_index = cursor + 1
                    if name_index < len(upper) and upper[name_index] in {"LATERAL", "ONLY"}:
                        name_index += 1
                    name, _ = _name_at(statement, name_index)
                    if name is not None:
                        operations.append(_Operation("SELECT", name, in_prepare))
                cursor += 1

        if in_prepare:
            name, _ = _name_at(statement, 1)
            if name is None or len(name) != 1:
                parse_failed = True
            else:
                operations.append(_Operation("PREPARE", name))

        if upper and upper[0] == "EXECUTE":
            name, _ = _name_at(statement, 1)
            if name is None or len(name) != 1:
                parse_failed = True
            else:
                operations.append(_Operation("EXECUTE", name))

        i = 0
        while i < len(statement):
            token = upper[i]
            if token == "CAST" and i + 1 < len(statement) and statement[i + 1] == "(":
                depth = 1
                cursor = i + 2
                as_index = None
                while cursor < len(statement) and depth:
                    if statement[cursor] == "(":
                        depth += 1
                    elif statement[cursor] == ")":
                        depth -= 1
                    elif depth == 1 and statement[cursor].upper() == "AS":
                        as_index = cursor
                    cursor += 1
                if depth != 0 or as_index is None:
                    parse_failed = True
                else:
                    name, _ = _name_at(statement, as_index + 1)
                    operations.append(_Operation("CAST", name, in_prepare))
                    if name is None:
                        parse_failed = True
                i += 1
                continue
            if statement[i] == "::":
                name, _ = _name_at(statement, i + 1)
                operations.append(_Operation("CAST", name, in_prepare))
                if name is None:
                    parse_failed = True
            i += 1

        # Parse casts embedded in MySQL-family PREPARE FROM string literals.
        if in_prepare and "FROM" in upper:
            from_index = upper.index("FROM")
            for token in statement[from_index + 1:]:
                if token.startswith("'") and token.endswith("'"):
                    embedded = token[1:-1].replace("''", "'")
                    inner_ops, inner_failed = _parse_operations(embedded, dialect=dialect)
                    operations.extend(
                        _Operation(
                            op.kind, op.name,
                            True if op.kind in {"CAST", "SELECT"} else op.in_prepare,
                        )
                        for op in inner_ops if op.kind in {"CAST", "SELECT"}
                    )
                    parse_failed |= inner_failed

    return operations, parse_failed


def _requirements_from_template(
    sql: str, *, dialect: str = "postgres"
) -> tuple[OperationRequirement, ...]:
    """Extract supported operation and shared-object requirements from a SQL template."""
    prefix = "sqleek_template_placeholder_"
    while prefix in sql.lower():
        prefix = "_" + prefix
    placeholders: dict[str, str] = {}
    markers: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        placeholder = match.group(1)
        marker = markers.setdefault(placeholder, f"{prefix}{len(markers)}")
        placeholders[marker] = placeholder
        return marker

    normalized_sql = _PLACEHOLDER.sub(replace, sql)
    operations, _ = _parse_operations(normalized_sql, strict=True, dialect=dialect)
    requirements = []
    for op in operations:
        role = next(role for kind, role in _ROLES if kind == op.kind)
        if op.name is None:
            raise ValueError(f"Cannot resolve the template object for {op.kind}")
        placeholder = placeholders.get(op.name[0]) if len(op.name) == 1 else None
        if placeholder is None and any(marker in part for marker in placeholders for part in op.name):
            raise ValueError("An object placeholder must occupy a whole, unqualified name")
        requirements.append(
            OperationRequirement(
                op.kind, role, placeholder, None if placeholder else op.name,
                op.in_prepare if op.kind == "CAST" else None,
            )
        )
    return tuple(dict.fromkeys(requirements))


def match_sql_template(
    seed_sql: str,
    template: Sequence[OperationRequirement] | Mapping[str, object],
    *,
    dialect: str = "postgres",
) -> TemplateMatch:
    """Match explicit requirements or a Stage 2 record with a 'template' field.

    Explicit object_name tuples use PostgreSQL's already-normalized spelling.
    An empty set of requirements scores 0.0, as in the existing clause score.
    """
    if isinstance(template, Mapping):
        sql = template.get("template")
        if not isinstance(sql, str):
            raise ValueError("Expected a Stage 2 record with a SQL 'template' field")
        if dialect.lower() not in _SUPPORTED_DIALECTS:
            raise ValueError(f"Unsupported SQL dialect: {dialect}")
        requirements = _requirements_from_template(sql, dialect=dialect)
    else:
        requirements = tuple(template)

    if not requirements:
        return TemplateMatch(0.0, ())
    if dialect.lower() not in _SUPPORTED_DIALECTS:
        return TemplateMatch(
            0.0, tuple(RequirementMatch(req, reason="unsupported_syntax") for req in requirements)
        )

    operations, parse_failed = _parse_operations(seed_sql, dialect=dialect)
    candidates: list[set[Identity]] = []
    absent: list[UnmatchedReason] = []
    groups: dict[str, list[int]] = defaultdict(list)
    for index, req in enumerate(requirements):
        namespace = _ROLES.get((req.operation, req.role))
        relevant = [
            op for op in operations
            if op.kind == req.operation
            and (req.in_prepare is None or req.in_prepare == op.in_prepare)
        ]
        names = {op.name for op in relevant if op.name is not None}
        candidates.append({
            (namespace, name) for name in names
            if namespace is not None and (req.object_name is None or req.object_name == name)
        })
        if namespace is None or any(op.name is None for op in relevant) or (parse_failed and not names):
            absent.append("unsupported_syntax")
        elif names:
            absent.append("binding_mismatch")
        else:
            absent.append("missing_operation")
        if req.placeholder is not None:
            groups[req.placeholder].append(index)

    bindings: dict[str, Identity] = {}
    for placeholder, indices in groups.items():
        # Each supported operation has one object role, so the maximizing
        # choices for distinct placeholders are independent.
        counts: Counter[Identity] = Counter(
            identity for index in indices for identity in candidates[index]
        )
        defined = {
            identity for index in indices if requirements[index].role in _DEFINITIONS
            for identity in candidates[index]
        }
        if counts:
            bindings[placeholder] = min(defined or counts.keys(), key=lambda value: (-counts[value], value))

    matches = []
    for index, req in enumerate(requirements):
        allowed = candidates[index]
        binding = bindings.get(req.placeholder) if req.placeholder is not None else None
        if binding is not None:
            allowed = allowed & {binding}
        if allowed:
            matches.append(RequirementMatch(req, min(allowed)[1]))
        else:
            reason = "binding_mismatch" if candidates[index] else absent[index]
            matches.append(RequirementMatch(req, reason=reason))
    return TemplateMatch(sum(match.matched for match in matches) / len(requirements), tuple(matches))
