"""Seed ranking and template expansion helpers."""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any


def compute_seed_weight(template_result: dict[str, Any], chain: list[dict[str, Any]]) -> float:
    """SeedWeight heuristic using only inferred clauses + depth + confidence."""
    clauses = template_result.get("clauses") or []
    clause_set = {str(c).upper() for c in clauses if str(c).strip()}
    if not clause_set:
        return 0.0

    score = 0.0
    for c in chain:
        depth = int(c.get("depth") or 999)
        depth = max(depth, 1)
        score += 1.0 / depth

    conf = template_result.get("confidence", 0.5)
    try:
        conf_f = float(conf)
    except Exception:
        conf_f = 0.5

    return round(score * max(0.0, min(1.0, conf_f)), 4)


def softmax(weights: list[float]) -> list[float]:
    if not weights:
        return []
    m = max(weights)
    exps = [math.exp(w - m) for w in weights]
    s = sum(exps) or 1.0
    return [e / s for e in exps]


def expand_template(template_str: str, k: int = 10) -> list[str]:
    """Instantiate every supported placeholder or fail without emitting a dummy seed."""
    if k <= 0:
        return []
    samples = [
        {
            "type_name": "foo", "type_a": "INT", "type_b": "BIGINT",
            "new_type": "TEXT", "n": "2", "expr": "power(2, 30)",
            "stmt_name": "sqleek_stmt_a", "attrs": "a INTEGER, b TEXT",
            "values": "1, 'x'", "attr_name": "a",
        },
        {
            "type_name": "mytype", "type_a": "BIGINT", "type_b": "REAL",
            "new_type": "VARCHAR(100)", "n": "10", "expr": "i * 1000000",
            "stmt_name": "sqleek_stmt_b", "attrs": "id BIGINT, label VARCHAR(32)",
            "values": "2, 'y'", "attr_name": "id",
        },
        {
            "type_name": "cursor_rowtype", "type_a": "INT", "type_b": "REAL",
            "new_type": "BYTEA", "n": "100", "expr": "2147483647",
            "stmt_name": "sqleek_stmt_c", "attrs": "key INTEGER, payload BYTEA",
            "values": "3, 'payload'", "attr_name": "key",
        },
    ]
    placeholders = set(re.findall(r"\{([A-Za-z_][A-Za-z_0-9]*)\}", template_str))
    supported = set(samples[0])
    unknown = sorted(placeholders - supported)
    if unknown:
        raise ValueError("unsupported template placeholders: " + ", ".join(unknown))

    variants = []
    for index in range(k):
        params = samples[index % len(samples)]
        rendered = template_str
        for key, value in params.items():
            rendered = rendered.replace("{" + key + "}", value)
        if re.search(r"\{[A-Za-z_][A-Za-z_0-9]*\}", rendered):
            raise ValueError("template contains an unresolved placeholder")
        variants.append(rendered.rstrip() + "\n")
    return variants

def write_seed(path: Path, sql: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(sql.rstrip() + "\n", encoding="utf-8")
