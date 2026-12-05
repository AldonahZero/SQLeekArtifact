#!/usr/bin/env python3
import json, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

root = Path("/root/SQLeek/sqleek_pipeline/stage2_setup/output/mysql97_state_deps")
mapping = root / "mysql_candidates.json"
data = json.loads(mapping.read_text())
runs = data.get("replay", {}).get("runs", [])
by_poc = {}
for row in runs:
    log = Path(row["raw_log"])
    text = log.read_text(errors="replace") if log.exists() else ""
    errors = [line.strip() for line in text.splitlines() if re.search(r"\bERROR \d+", line) and "ERROR 2013" not in line]
    signal = next((line.strip() for line in text.splitlines() if "got signal" in line.lower()), "")
    frames = [line.strip() for line in text.splitlines() if re.match(r"\s*#\d+ ", line)][:5]
    row["sql_errors_before_disconnect"] = errors
    row["signal_line"] = signal
    row["top_crash_frames"] = frames
    by_poc.setdefault(row["poc"], {}).setdefault(row["mode"], []).append(row)
summary = {
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "image": data.get("mysql_image"),
    "binary": data.get("mysql_version"),
    "clean_database_policy": "one fresh ephemeral Docker container and newly initialized data directory per run",
    "candidate_count": len(by_poc),
    "selected_case": None,
    "selection_rule": "full 5/5 assertion|signal|asan and control 5/5 none",
    "candidates": {},
}
for poc, modes in sorted(by_poc.items()):
    candidate = next(x for x in data["candidates"] if x["poc"] == poc)
    result = {}
    for mode in ("full", "control"):
        rows = modes.get(mode, [])
        result[mode] = {
            "failure_kind_counts": dict(Counter(x.get("failure_kind", "unknown") for x in rows)),
            "runs": [x["raw_log"] for x in rows],
            "sql_errors_pre_crash": sorted({e for x in rows for e in x.get("sql_errors_before_disconnect", [])}),
            "top_frames": rows[0].get("top_crash_frames", [])[:4] if rows else [],
        }
    full_errors = result["full"]["sql_errors_pre_crash"]
    mutator_applied = not bool(full_errors)
    candidate["mutator_effect_observed"] = mutator_applied
    candidate["mutator_effect_note"] = ("no SQL error preceding crash" if mutator_applied else
        "the full replay reports an SQL error before the connection loss; the annotated DML did not complete, so it is not evidence of a state mutation")
    candidate["observed_summary"] = result
    candidate["meets_5_of_5_selection_rule"] = (
        result["full"]["failure_kind_counts"].get("signal", 0) + result["full"]["failure_kind_counts"].get("assertion", 0) + result["full"]["failure_kind_counts"].get("asan", 0) == 5
        and result["control"]["failure_kind_counts"] == {"none": 5}
    )
    summary["candidates"][poc] = {
        "reported_sql": candidate["reported_sql"],
        "tracking_id": candidate.get("tracking_id") or "unknown",
        "table2_component": candidate["table2_component"],
        "full": result["full"]["failure_kind_counts"],
        "control": result["control"]["failure_kind_counts"],
        "mutator_applied": mutator_applied,
        "full_sql_errors_before_crash": full_errors,
        "top_frame": result["full"]["top_frames"][1] if len(result["full"]["top_frames"]) > 1 else None,
        "selected": candidate["meets_5_of_5_selection_rule"],
    }
data["selected_case"] = None
data["selection_conclusion"] = "no candidate met 5/5 trigger and 5/5 none under the specified deletion controls"
mapping.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
(root / "mysql_replay_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
print(root / "mysql_replay_summary.json")
