#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Sequence

LAMBDA_WEIGHT = 0.26
VALID_MODES = ("R", "C", "T", "R+C", "R+T", "C+T")


def score_rct(r: float, c: float, t: float, mode: str) -> float:
    """Return the requested ablation score from precomputed R, C, and T.

    R, C, and T use the existing scheduler's normalized [0, 1] scales.
    Unknown modes and out-of-range/non-finite values raise ValueError.
    """
    if mode not in VALID_MODES:
        allowed = ", ".join(VALID_MODES)
        raise ValueError(f"unknown scoring mode {mode!r}; expected one of: {allowed}")

    values = {}
    for name, value in (("R", r), ("C", c), ("T", t)):
        try:
            numeric = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{name} must be a finite number in [0, 1]") from exc
        if not math.isfinite(numeric) or not 0.0 <= numeric <= 1.0:
            raise ValueError(f"{name} must be a finite number in [0, 1]")
        values[name] = numeric

    weighted_t = LAMBDA_WEIGHT * values["T"]
    formulas = {
        "R": values["R"],
        "C": values["C"],
        "T": weighted_t,
        "R+C": values["R"] + values["C"],
        "R+T": values["R"] + weighted_t,
        "C+T": values["C"] + weighted_t,
    }
    return formulas[mode]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score precomputed SQLeek R/C/T values for an RQ4 ablation."
    )
    parser.add_argument("--mode", required=True, help="one of: " + ", ".join(VALID_MODES))
    parser.add_argument("--r", required=True, type=float, help="precomputed R in [0, 1]")
    parser.add_argument("--c", required=True, type=float, help="precomputed C in [0, 1]")
    parser.add_argument("--t", required=True, type=float, help="precomputed T in [0, 1]")
    args = parser.parse_args(argv)

    try:
        score = score_rct(args.r, args.c, args.t, args.mode)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps({
        "mode": args.mode,
        "R": args.r,
        "C": args.c,
        "T": args.t,
        "lambda": LAMBDA_WEIGHT,
        "score": score,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
