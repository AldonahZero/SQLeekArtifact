#!/usr/bin/env python3
import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/root/SQLeek")
SRC = ROOT / "sqleek_pipeline/stage4_triage/output/report/validation/mysql"
POC_MAP = SRC / "poc_mapping.txt"
OUT_DEFAULT = ROOT / "sqleek_pipeline/stage2_setup/output/mysql97_state_deps"
IMAGE_DEFAULT = "griffin_mysql"
TRACKING = {
    "poc01.sql": None, "poc02.sql": "S3019823", "poc03.sql": "S3616927",
    "poc04.sql": "S3019847", "poc05.sql": "S3277573", "poc06.sql": "S3277541",
    "poc07.sql": None, "poc08.sql": None, "poc09.sql": None,
    "poc10.sql": "S3616943", "poc11.sql": "S3019852",
}
TABLE2_COMPONENT = {
    "poc01.sql": "decimal", "poc02.sql": "sql_string", "poc03.sql": "decimal",
    "poc04.sql": "decimal", "poc05.sql": "query optimizer", "poc06.sql": "query optimizer",
    "poc07.sql": "query optimizer", "poc08.sql": "query execution (exact Table 2 row unknown)",
    "poc09.sql": "sql_union", "poc10.sql": "item_geofunc", "poc11.sql": "item_timefunc",
}
CANDIDATES = {
    "poc05.sql": {"reason": "CREATE VIEW -> UPDATE view -> SELECT view; UPDATE success will be checked.",
                  "mutator": "UPDATE x SET", "ops": [("Establish", 3, "CREATE VIEW x"), ("Mutate", 4, "UPDATE x SET"), ("Reuse", 5, "SELECT * FROM x")]},
    "poc06.sql": {"reason": "CREATE VIEW -> INSERT view -> SELECT view; INSERT success will be checked.",
                  "mutator": "INSERT INTO x", "ops": [("Establish", 3, "CREATE VIEW x"), ("Mutate", 4, "INSERT INTO x"), ("Reuse", 5, "SELECT ... FROM x")]},
    "poc07.sql": {"reason": "CREATE VIEW -> INSERT view -> SELECT view; INSERT success will be checked.",
                  "mutator": "INSERT INTO x", "ops": [("Establish", 3, "CREATE VIEW x"), ("Mutate", 4, "INSERT INTO x"), ("Reuse", 5, "SELECT ... FROM x")]},
    "poc08.sql": {"reason": "CREATE TABLE -> INSERT row -> SELECT table; INSERT success will be checked.",
                  "mutator": "INSERT INTO x", "ops": [("Establish", 3, "CREATE TABLE x"), ("Mutate", 4, "INSERT INTO x"), ("Reuse", 5, "SELECT * FROM x")]},
}
EXCLUSIONS = {
    "poc04.sql": "Explicit single-query REGEXP/AVG/filesort CVE; excluded per instruction.",
    "poc09.sql": "CREATE VIEW -> SELECT only; no explicit Mutate/Invalidate operation for the requested deletion control.",
}

RUNNER = r"""
set -u
CLEAN=/root/bin_original/usr/local/mysql
DATA=/tmp/mysql-data
SOCK=/tmp/mysql.sock
mkdir -p "$DATA"
"$CLEAN/bin/mysqld" --no-defaults --initialize-insecure --basedir="$CLEAN" --datadir="$DATA" >/tmp/init.log 2>&1
"$CLEAN/bin/mysqld" --no-defaults --basedir="$CLEAN" --datadir="$DATA" --socket="$SOCK" --pid-file=/tmp/mysql.pid --skip-networking --user=root --log-error=/tmp/server.err >/tmp/server.console 2>&1 &
pid=$!
ready=0
for i in $(seq 1 90); do
  if "$CLEAN/bin/mysqladmin" --no-defaults --protocol=socket --socket="$SOCK" -uroot ping >/dev/null 2>&1; then ready=1; break; fi
  if ! kill -0 "$pid" 2>/dev/null; then break; fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  printf '{"executed":false,"failure_kind":"startup_error","crashed":false}\n'
  cat /tmp/init.log /tmp/server.err /tmp/server.console 2>/dev/null || true
  exit 0
fi
timeout --kill-after=3s 45s "$CLEAN/bin/mysql" --no-defaults --protocol=socket --socket="$SOCK" -uroot --force < /run/input.sql >/tmp/client.out 2>&1
client_rc=$?
alive=0
"$CLEAN/bin/mysqladmin" --no-defaults --protocol=socket --socket="$SOCK" -uroot ping >/dev/null 2>&1 && alive=1 || true
if grep -Eqi "AddressSanitizer|ERROR: AddressSanitizer" /tmp/server.err /tmp/server.console /tmp/client.out 2>/dev/null; then kind=asan
elif grep -Eqi "got signal|signal 11|segmentation fault|TRAP: failed Assert|Assertion.*failed" /tmp/server.err /tmp/server.console /tmp/client.out 2>/dev/null || [ "$alive" -eq 0 ]; then kind=signal
elif [ "$client_rc" -eq 124 ] || [ "$client_rc" -eq 137 ]; then kind=timeout
elif grep -Eq "ERROR [0-9]+" /tmp/client.out; then kind=sql_error
else kind=none
fi
if [ "$alive" -eq 1 ]; then
  "$CLEAN/bin/mysqladmin" --no-defaults --protocol=socket --socket="$SOCK" -uroot shutdown >/dev/null 2>&1 || kill -TERM "$pid" 2>/dev/null || true
fi
wait "$pid" 2>/dev/null || true
crashed=false
case "$kind" in signal|asan) crashed=true ;; esac
printf '{"executed":true,"client_rc":%s,"server_alive_after_sql":%s,"crashed":%s,"failure_kind":"%s"}\n' "$client_rc" "$alive" "$crashed" "$kind"
cat /tmp/client.out /tmp/server.err /tmp/server.console 2>/dev/null || true
"""

def split_sql(text):
    return [part.strip() for part in text.split(";") if part.strip()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default=IMAGE_DEFAULT)
    ap.add_argument("--out-dir", type=Path, default=OUT_DEFAULT)
    ap.add_argument("--repetitions", type=int, default=5)
    ap.add_argument("--runner-timeout", type=int, default=110)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    sql_dir, controls_dir, run_dir = (args.out_dir / x for x in ("sql", "controls", "runs"))
    for p in (sql_dir, controls_dir, run_dir):
        p.mkdir(exist_ok=True)
    mapping = {}
    for line in POC_MAP.read_text().splitlines():
        cols = line.split("\t", 1)
        if len(cols) == 2:
            mapping[cols[0]] = cols[1]
    candidates = []
    replay_results = []

    for poc, report in mapping.items():
        path = SRC / poc
        sql_text = path.read_text()
        info = CANDIDATES.get(poc)
        if info:
            stmts = split_sql(sql_text)
            idxs = [i for i, stmt in enumerate(stmts) if info["mutator"].lower() in stmt.lower()]
            if len(idxs) != 1:
                raise RuntimeError(f"{poc}: expected exactly one mutator; got {idxs}")
            removed = stmts.pop(idxs[0])
            control_path = controls_dir / (path.stem + "_control.sql")
            control_path.write_text(";\n".join(stmts) + ";\n")
            mode = "replay_full_and_control"
            ops = [{"op_type": op, "sql_stmt_index": index, "anchor": anchor} for op, index, anchor in info["ops"]]
            reason = info["reason"]
        else:
            control_path = None
            mode = "excluded"
            ops = []
            reason = EXCLUSIONS.get(poc, "Single SELECT (after CREATE DATABASE/USE setup); no explicit state transition.")
            removed = None
        candidates.append({
            "poc": poc, "reported_sql": report, "tracking_id": TRACKING.get(poc),
            "tracking_id_confidence": "known" if TRACKING.get(poc) else "unknown",
            "table2_component": TABLE2_COMPONENT.get(poc, "unknown"),
            "classification": mode, "reason": reason, "state_ops_manual": ops,
            "full_sql": str(path), "control_sql": str(control_path) if control_path else None,
            "mutator_statement_removed_from_control": removed,
        })

    map_path = args.out_dir / "mysql_candidates.json"
    payload = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "mysql_image": args.image,
        "mysql_version": "9.7.0; clean binary /root/bin_original/usr/local/mysql/bin/mysqld inside image",
        "table2_source": "local paper Table 2; components matched by crash stack and trigger description",
        "mapping_note": "Table 2 aggregates by component rather than listing tracking IDs. IDs are null/unknown where the name and trigger evidence do not uniquely identify a report.",
        "candidates": candidates,
        "replay": {"repetitions_per_mode": args.repetitions, "runs": replay_results},
    }
    map_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    for candidate in candidates:
        if candidate["classification"] != "replay_full_and_control":
            continue
        for mode in ("full", "control"):
            sql_path = Path(candidate["full_sql"] if mode == "full" else candidate["control_sql"])
            for rep in range(1, args.repetitions + 1):
                stem = f"{Path(candidate['poc']).stem}_{mode}_{rep}"
                log_path, json_path = run_dir / f"{stem}.log", run_dir / f"{stem}.json"
                cmd = ["docker", "run", "--rm", "--network", "none", "--tmpfs", "/tmp:rw,size=2g",
                       "-v", f"{sql_path}:/run/input.sql:ro", "--entrypoint", "/bin/bash", args.image, "-lc", RUNNER]
                print(f"RUN {candidate['poc']} {mode} {rep}/{args.repetitions}", flush=True)
                try:
                    cp = subprocess.run(cmd, capture_output=True, text=True, timeout=args.runner_timeout)
                    out, err, docker_rc = cp.stdout, cp.stderr, cp.returncode
                except subprocess.TimeoutExpired as exc:
                    out = exc.stdout or ""
                    err = exc.stderr or ""
                    if isinstance(out, bytes): out = out.decode(errors="replace")
                    if isinstance(err, bytes): err = err.decode(errors="replace")
                    docker_rc = None
                first, _, rest = out.partition("\n")
                try:
                    detected = json.loads(first)
                except json.JSONDecodeError:
                    detected = {"executed": False, "crashed": False,
                                "failure_kind": "runner_timeout" if docker_rc is None else "runner_error"}
                    rest = out
                record = {
                    "poc": candidate["poc"], "reported_sql": candidate["reported_sql"],
                    "mode": mode, "replicate": rep, "failure_kind": detected.get("failure_kind", "unknown"),
                    "executed": detected.get("executed", False), "crashed": detected.get("crashed", False),
                    "client_rc": detected.get("client_rc"), "server_alive_after_sql": detected.get("server_alive_after_sql"),
                    "docker_rc": docker_rc, "sql_path": str(sql_path), "raw_log": str(log_path),
                    "started_utc": datetime.now(timezone.utc).isoformat(),
                }
                log_path.write_text(rest + "\n[DOCKER STDERR]\n" + err)
                json_path.write_text(json.dumps(record, indent=2) + "\n")
                replay_results.append(record)
                map_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
                print(f"RESULT {candidate['poc']} {mode} {rep}: {record['failure_kind']}, client_rc={record['client_rc']}", flush=True)

    for candidate in candidates:
        if candidate["classification"] == "replay_full_and_control":
            rows = [r for r in replay_results if r["poc"] == candidate["poc"]]
            full = [r["failure_kind"] for r in rows if r["mode"] == "full"]
            control = [r["failure_kind"] for r in rows if r["mode"] == "control"]
            candidate["observed_summary"] = {"full_failure_kind": full, "control_failure_kind": control}
            full_trigger = len(full) == args.repetitions and all(x in ("signal", "assertion", "asan") for x in full)
            control_clean = len(control) == args.repetitions and all(x == "none" for x in control)
            candidate["meets_5_of_5_selection_rule"] = full_trigger and control_clean
    payload["selected_case"] = next((c["poc"] for c in candidates if c.get("meets_5_of_5_selection_rule")), None)
    payload["selection_conclusion"] = ("selected by 5/5 trigger vs 5/5 clean control" if payload["selected_case"]
                                       else "no candidate met 5/5 trigger and 5/5 none under the specified deletion controls")
    map_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"MAP {map_path}")
    print(f"RUNS {run_dir}")

if __name__ == "__main__":
    main()
