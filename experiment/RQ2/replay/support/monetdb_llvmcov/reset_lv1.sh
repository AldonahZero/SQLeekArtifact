#!/usr/bin/env bash
set -euo pipefail
[[ -n ${GRIFFIN_CONTAINER:-} ]] || { echo 'expected Griffin container environment' >&2; exit 1; }
port=${1:?port required}
exe_dir=${2:?MonetDB binary directory required}
name="mon${port}"
proc_path="/workspace/fuzzing/monetdb_data/${name}"
data_dir="/workspace/fuzzing/monetdb_data/data_${port}"
lib_dir="${exe_dir%/}/../lib"
module_dir1="$lib_dir/monetdb5-11.55.5"
module_dir2="$lib_dir/monetdb5"
client=/root/bin_original/usr/local/bin/mclient
client_lib=/root/bin_original/usr/local/lib
profile_file=${LLVM_PROFILE_FILE:-}

# Recover the SQL schema without restarting mserver when the connection is healthy.
# This preserves the active LLVM profile and avoids repeated server startups.
if timeout 10 env LD_LIBRARY_PATH="$client_lib:$lib_dir:$module_dir1:$module_dir2" "$client" -p "$port" >/dev/null 2>&1 <<SQL
SET SCHEMA sys;
CREATE SCHEMA IF NOT EXISTS test;
DROP SCHEMA IF EXISTS test CASCADE;
CREATE SCHEMA test;
SET SCHEMA test;
SQL
then
  exit 0
fi

active_pids() {
  local pid state
  while read -r pid; do
    [[ -n "$pid" ]] || continue
    state=$(ps -o stat= -p "$pid" 2>/dev/null | tr -d ' ' || true)
    [[ -n "$state" && "$state" != Z* ]] && printf '%s\n' "$pid"
  done < <(pgrep -x "$name" 2>/dev/null || true)
}

for pid in $(active_pids); do
  kill -TERM "$pid" >/dev/null 2>&1 || true
done
for _ in $(seq 1 120); do
  [[ -z "$(active_pids)" ]] && break
  sleep 0.25
done
for pid in $(active_pids); do
  kill -KILL "$pid" >/dev/null 2>&1 || true
done
rm -f "$proc_path"
rm -rf "$data_dir"
mkdir -p "$data_dir"
ln -s "${exe_dir%/}/mserver5" "$proc_path"
printf 'user=monetdb\npassword=monetdb\n' > /root/.monetdb
server_log="${GRIFFIN_LOG_PATH:-/workspace/logs/griffin.log}"
mkdir -p "$(dirname "$server_log")"
env LLVM_PROFILE_FILE="$profile_file" \
  LD_LIBRARY_PATH="$lib_dir:$module_dir1:$module_dir2" \
  "$proc_path" --in-memory --set "mapi_port=$port" \
  >> "$server_log" 2>&1 &
pid=$!
if [[ -n "${RQ2_RUN_ID:-}" ]]; then
  echo "$pid" > "/tmp/${RQ2_RUN_ID}.pid"
fi
for _ in $(seq 1 120); do
  if timeout 5 env LD_LIBRARY_PATH="$client_lib:$lib_dir:$module_dir1:$module_dir2" "$client" -p "$port" < /dev/null >/dev/null 2>&1; then
    printf 'CREATE SCHEMA test;\nSET SCHEMA test;\n' | env LD_LIBRARY_PATH="$client_lib:$lib_dir:$module_dir1:$module_dir2" "$client" -p "$port" >/dev/null 2>&1 || true
    exit 0
  fi
  sleep 0.25
done
kill -TERM "$pid" >/dev/null 2>&1 || true
echo "MonetDB reset restart failed on port $port" >&2
exit 1
