#!/usr/bin/env python3
"""Summarize strict patch-differential PGQS results and current-code regions."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--runs-dir", type=Path, required=True)
    args = parser.parse_args()
    selection = json.loads(args.selection.read_text(encoding="utf-8"))
    results = json.loads(args.results.read_text(encoding="utf-8"))
    rows = []
    all_regions = set()
    for result in results:
        run = Path(result["run_dir"])
        stage1 = run / "sqleek_pipeline/stage1_static"
        try:
            log = json.loads((stage1 / "output/pgqs_synthesis_log.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            log = None
        if log is None:
            candidates = validated = patch_diff_validated = "N/A"
            basis = "N/A"
            deduplicated = "N/A"
            region_keys = set()
        else:
            candidates = sum(bool(item.get("rule_signature")) for item in log.get("iterations", []))
            validated_rules = log.get("validated_rules", [])
            validated = len(validated_rules)
            basis = "patch_differential" if log.get("patch_diff", {}).get("available") else "patch_diff_unavailable"
            patch_diff_validated = sum(
                1 for rule in validated_rules
                if (rule.get("validation") or {}).get("basis") == "patch_differential"
            )
            try:
                rule_ir = json.loads((stage1 / "output/pgqs_rule_ir.json").read_text(encoding="utf-8"))
                deduplicated = len(rule_ir.get("deduplicated_rules", []))
            except (OSError, ValueError):
                deduplicated = "N/A (per-run rule IR unavailable)"
            region_keys = set()
            for rule in validated_rules:
                validation = rule.get("validation") or {}
                if validation.get("basis") != "patch_differential":
                    continue
                if validation.get("risk_region_query_ok") is not True:
                    continue
                for region in validation.get("risk_region_rows") or []:
                    region_keys.add(tuple(map(str, region)))
            all_regions.update(region_keys)
        rows.append({
            "hash": result["hash"],
            "run_status": result["status"],
            "candidate_rules": candidates,
            "validated_rules": validated,
            "patch_diff_validated_rules": patch_diff_validated,
            "validation_basis": basis,
            "deduplicated_rules": deduplicated,
            "distinct_risk_regions_in_current_codeql_db": len(region_keys),
            "risk_region_rows": [list(region) for region in sorted(region_keys)],
            "patch_diff_build_seconds": result.get("patch_diff_build_seconds"),
            "synthesis_validation_seconds": result.get("synthesis_validation_seconds"),
            "total_seconds": result.get("total_seconds"),
        })
    report = {
        "mode": selection["mode"],
        "top_k": selection["top_k"],
        "seed": selection.get("seed"),
        "scanned_count": selection["scanned_count"],
        "passed_filter_count": selection["passed_filter_count"],
        "submitted_count": selection["submitted_for_synthesis_count"],
        "attempted_count": len(results),
        "succeeded_count": sum(item["status"] == "succeeded" for item in results),
        "failed_count": sum(item["status"] != "succeeded" for item in results),
        "patch_diff_validated_rule_count": sum(
            int(row["patch_diff_validated_rules"])
            for row in rows
            if isinstance(row["patch_diff_validated_rules"], int)
        ),
        "distinct_risk_regions_in_current_codeql_db": len(all_regions),
        "patch_diff_build_seconds": round(sum(float(item.get("patch_diff_build_seconds") or 0) for item in results), 3),
        "synthesis_validation_seconds": round(sum(float(item.get("synthesis_validation_seconds") or 0) for item in results), 3),
        "total_experiment_seconds": round(sum(float(item.get("total_seconds") or 0) for item in results), 3),
        "runs": rows,
    }
    output = args.runs_dir / "summary.json"
    if output.exists():
        raise SystemExit(f"refusing to overwrite {output}")
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
