#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: run_with_cov.sh <postgres|mariadb> <sql_file|-> <out_json|->" >&2
  exit 2
}

as_bool() { [[ "$1" == "1" ]] && printf true || printf false; }

collect_functions() {
  local dbms_bin="$1" profile_dir="$2" out_json="$3"
  local profdata_bin="${LLVM_PROFDATA_BIN:-llvm-profdata-12}"
  local llvm_cov_bin="${LLVM_COV_BIN:-llvm-cov-12}"
  shopt -s nullglob
  local raw=("$profile_dir"/*.profraw)
  shopt -u nullglob
  if [[ ${#raw[@]} -eq 0 ]]; then
    printf '[]\n' > "$out_json"
    return 1
  fi
  "$profdata_bin" merge -sparse "${raw[@]}" -o "$profile_dir/merged.profdata" >/dev/null 2>&1 || {
    printf '[]\n' > "$out_json"; return 1;
  }
  "$llvm_cov_bin" export --format=lcov -instr-profile="$profile_dir/merged.profdata" "$dbms_bin" \
    > "$profile_dir/export.lcov" 2>"$profile_dir/llvm-cov.err" || {
      printf '[]\n' > "$out_json"; return 1;
    }
  python3 - "$profile_dir/export.lcov" "$out_json" <<'PY'
import json, sys
src, dst = sys.argv[1:]
hits = set()
with open(src, encoding="utf-8", errors="replace") as report:
    for line in report:
        if not line.startswith("FNDA:"):
            continue
        try:
            count, name = line[5:].rstrip("\n").split(",", 1)
            if int(count) > 0 and name:
                hits.add(name)
        except (TypeError, ValueError):
            continue

# LCOV preserves ABI-mangled C++ symbols; decode them for an inspectable report.
try:
    import shutil, subprocess
    cxxfilt = shutil.which("c++filt")
    if cxxfilt:
        symbols = {}
        for name in hits:
            suffix = name.rsplit(":", 1)[-1]
            if suffix.startswith("_Z"):
                symbols[suffix] = None
        if symbols:
            ordered = sorted(symbols)
            decoded = subprocess.run(
                [cxxfilt], input="\n".join(ordered)+"\n",
                text=True, capture_output=True, check=False
            ).stdout.splitlines()
            for raw, pretty in zip(ordered, decoded):
                symbols[raw] = pretty
            pretty_hits = set()
            for name in hits:
                prefix, sep, suffix = name.rpartition(":")
                key = suffix if sep else name
                pretty_hits.add((prefix+sep if sep else "")+symbols.get(key, key))
            hits = pretty_hits
except Exception:
    pass

with open(dst, "w", encoding="utf-8") as f:
    json.dump(sorted(hits), f)
    f.write("\n")
PY
}

inside_worker() {
  local dbms="$1"
  local work profile_dir bin executed=0 crashed=0 coverage_available=0 error=""
  work=$(mktemp -d /tmp/sqleek_cov.XXXXXX)
  profile_dir="$work/profiles"
  mkdir -p "$profile_dir"
  local hit_json="$work/hit_funcs.json"
  bin=""

  case "$dbms" in
    postgres)
      local pg_root=/usr/local/pgsql
      bin="${PG_BIN:-$pg_root/bin/postgres}"
      local data="$work/data" sock="$work/socket"
      mkdir -p "$data" "$sock"
      chown -R postgres:postgres "$work"
      if ! runuser -u postgres -- env LLVM_PROFILE_FILE=/dev/null \
          "$pg_root/bin/initdb" -D "$data" --no-sync --auth-local=trust --auth-host=trust -U postgres \
          >"$work/initdb.log" 2>&1; then
        error="initdb_failed"
      else
        runuser -u postgres -- env LLVM_PROFILE_FILE="$profile_dir/%p-%m.profraw" \
          "$bin" -D "$data" -c "unix_socket_directories=$sock" -c "listen_addresses=" -c "port=55432" \
          >"$work/postgres.log" 2>&1 &
        local server_pid=$!
        local ready=0
        for _ in $(seq 1 60); do
          if env LLVM_PROFILE_FILE=/dev/null "$pg_root/bin/pg_isready" -h "$sock" -p 55432 >/dev/null 2>&1; then
            ready=1; break
          fi
          kill -0 "$server_pid" 2>/dev/null || break
          sleep 0.25
        done
        if [[ "$ready" -ne 1 ]]; then
          kill -0 "$server_pid" 2>/dev/null || crashed=1
          error="postgres_start_failed"
        else
          set +e
          timeout 90 env LLVM_PROFILE_FILE=/dev/null "$pg_root/bin/psql" -X -h "$sock" -p 55432 \
            -U postgres -d postgres -v ON_ERROR_STOP=1 -f /sqleek/input.sql \
            >"$work/client.out" 2>"$work/client.err"
          local sql_rc=$?
          set -e
          if [[ "$sql_rc" -eq 0 ]]; then
            executed=1
          else
            local client_msg
            client_msg=$(head -c 240 "$work/client.err" | tr '\r\n' ' ' || true)
            error="sql_client_rc=$sql_rc: $client_msg"
          fi
          if ! kill -0 "$server_pid" 2>/dev/null; then crashed=1; fi
          if [[ "$crashed" -eq 0 ]]; then
            env LLVM_PROFILE_FILE=/dev/null "$pg_root/bin/pg_ctl" -D "$data" -m fast -w stop \
              >"$work/stop.log" 2>&1 || true
          fi
        fi
      fi
        if [[ "${SQLEEK_COV_DETECT_BACKEND_CRASH:-0}" == "1" ]] && grep -Eqi "TRAP: failed Assert|client backend .*terminated by signal|AddressSanitizer: (DEADLYSIGNAL|ERROR:)" "$work/postgres.log" 2>/dev/null; then crashed=1; fi
      ;;
    mariadb)
      bin="${MARIADBD_BINARY:-/root/bin_llvmcov/usr/local/mysql/bin/mariadbd}"
      local client="${MARIADB_CLIENT:-/root/bin_llvmcov/usr/local/mysql/bin/mariadb}"
      local data="$work/data" sock="$work/mysql.sock" pidfile="$work/mysql.pid"
      mkdir -p "$data"
      if ! /root/bin_original/usr/local/mysql/scripts/mysql_install_db \
          --auth-root-authentication-method=normal --datadir="$data" --user=root \
          >"$work/install-db.log" 2>&1; then
        error="mysql_install_db_failed"
      else
        env LLVM_PROFILE_FILE="$profile_dir/%p-%m.profraw" "$bin" --no-defaults --user=root \
          --basedir=/usr/local/mysql --datadir="$data" --socket="$sock" --pid-file="$pidfile" \
          --skip-networking --log-error="$work/mariadbd.log" \
          >"$work/server.out" 2>&1 &
        local server_pid=$!
        local ready=0
        for _ in $(seq 1 80); do
          if env LLVM_PROFILE_FILE=/dev/null "$client" --no-defaults --protocol=socket \
              --socket="$sock" -uroot --batch -e 'SELECT 1' >/dev/null 2>&1; then
            ready=1; break
          fi
          kill -0 "$server_pid" 2>/dev/null || break
          sleep 0.25
        done
        if [[ "$ready" -ne 1 ]]; then
          kill -0 "$server_pid" 2>/dev/null || crashed=1
          error="mariadb_start_failed"
        else
          set +e
          timeout 90 env LLVM_PROFILE_FILE=/dev/null "$client" --no-defaults --protocol=socket \
            --socket="$sock" -uroot --batch --raw < /sqleek/input.sql \
            >"$work/client.out" 2>"$work/client.err"
          local sql_rc=$?
          set -e
          if [[ "$sql_rc" -eq 0 ]]; then
            executed=1
          else
            local client_msg
            client_msg=$(head -c 240 "$work/client.err" | tr '\r\n' ' ' || true)
            error="sql_client_rc=$sql_rc: $client_msg"
          fi
          if ! kill -0 "$server_pid" 2>/dev/null; then crashed=1; fi
          if [[ "$crashed" -eq 0 ]]; then
            env LLVM_PROFILE_FILE=/dev/null "$client" --no-defaults --protocol=socket \
              --socket="$sock" -uroot -e 'SHUTDOWN' >/dev/null 2>&1 || true
            for _ in $(seq 1 40); do
              kill -0 "$server_pid" 2>/dev/null || break
              sleep 0.25
            done
            if kill -0 "$server_pid" 2>/dev/null; then kill -TERM "$server_pid" 2>/dev/null || true; fi
          fi
        fi
      fi
      ;;
    *) error="unsupported_dbms";;
  esac

  if [[ -x "$bin" ]] && collect_functions "$bin" "$profile_dir" "$hit_json"; then
    coverage_available=1
  fi
  python3 - "$executed" "$crashed" "$coverage_available" "$hit_json" "$error" "$work/postgres.log" "${SQLEEK_COV_INCLUDE_SERVER_LOG:-0}" <<'PY'
import json, sys
executed, crashed, available, hit_path, error, server_log_path, include_server_log = sys.argv[1:]
try:
    hits = json.load(open(hit_path, encoding="utf-8"))
except Exception:
    hits = []
result = {
    "executed": executed == "1",
    "hit_funcs": hits,
    "crashed": crashed == "1",
    "coverage_available": available == "1",
}
if error:
    result["error"] = error
failure_kind = "none"
server_log = ""
try:
    with open(server_log_path, encoding="utf-8", errors="replace") as log:
        server_log = log.read()[-12000:]
except OSError:
    pass
combined = server_log + "\n" + str(error)
if "AddressSanitizer:" in combined: failure_kind = "asan"
elif "TRAP: failed Assert" in combined: failure_kind = "assertion"
elif "terminated by signal" in combined: failure_kind = "signal"
elif error: failure_kind = "sql_error"
result["failure_kind"] = failure_kind
if failure_kind in ("assertion", "signal", "asan"):
    result["crashed"] = True
if include_server_log == "1":
    try:
        result["server_log_tail"] = server_log
    except OSError:
        pass
print(json.dumps(result, sort_keys=True))
PY
  rm -rf "$work"
}

if [[ "${1:-}" == "--inside" ]]; then
  [[ $# -eq 2 ]] || usage
  inside_worker "$2"
  exit 0
fi

[[ $# -eq 3 ]] || usage
DBMS=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
case "$DBMS" in postgresql) DBMS=postgres ;; esac
SQL_FILE="$2"
OUT_JSON="$3"
SCRIPT_PATH=$(readlink -f -- "$0")
TMP_SQL=""
if [[ "$SQL_FILE" == "-" ]]; then
  TMP_SQL=$(mktemp /tmp/sqleek_cov_sql.XXXXXX)
  cat > "$TMP_SQL"
  SQL_PATH="$TMP_SQL"
else
  SQL_PATH=$(readlink -f -- "$SQL_FILE")
  [[ -f "$SQL_PATH" ]] || { echo "SQL file not found: $SQL_FILE" >&2; exit 2; }
fi
cleanup() {
  if [[ -n "$TMP_SQL" ]]; then rm -f -- "$TMP_SQL"; fi
}
trap cleanup EXIT

case "$DBMS" in
  postgres) IMAGE="${SQLEEK_POSTGRES_COV_IMAGE:-sqleek_postgres_llvmcov:17.6}" ;;
  mariadb) IMAGE="${SQLEEK_MARIADB_COV_IMAGE:-griffin_mariadb_llvmcov:latest}" ;;
  *) echo "unsupported DBMS: $DBMS" >&2; exit 2 ;;
esac

set +e
RESULT=$(docker run --rm --network none \
  -v "$SQL_PATH:/sqleek/input.sql:ro" \
  -v "$SCRIPT_PATH:/sqleek/run_with_cov.sh:ro" \
  "$IMAGE" bash /sqleek/run_with_cov.sh --inside "$DBMS")
DOCKER_RC=$?
set -e
if [[ "$DOCKER_RC" -ne 0 ]]; then
  echo "coverage container failed (image=$IMAGE, rc=$DOCKER_RC)" >&2
  exit "$DOCKER_RC"
fi
if [[ "$OUT_JSON" == "-" ]]; then
  printf '%s\n' "$RESULT"
else
  OUT_DIR=$(dirname -- "$OUT_JSON")
  mkdir -p "$OUT_DIR"
  TMP_OUT=$(mktemp "$OUT_DIR/.coverage.XXXXXX")
  printf '%s\n' "$RESULT" > "$TMP_OUT"
  mv -f -- "$TMP_OUT" "$OUT_JSON"
fi