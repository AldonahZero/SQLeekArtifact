#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
STAGE2_DIR=$(cd -- "$SCRIPT_DIR/.." && pwd)
DOCKERFILE="$STAGE2_DIR/configs/postgres_llvmcov.Dockerfile"
IMAGE="${SQLEEK_POSTGRES_COV_IMAGE:-sqleek_postgres_llvmcov:18.3}"
PG_TAG="${PG_TAG:-REL_18_3}"
MAKE_JOBS="${MAKE_JOBS:-16}"
LOG_DIR="$STAGE2_DIR/output/coverage-build"
mkdir -p "$LOG_DIR"
TS=$(date -u +%Y%m%d_%H%M%S)
LOG="$LOG_DIR/postgres_llvmcov_$TS.log"

docker image inspect griffin_base:latest >/dev/null
DOCKER_BUILDKIT=1 docker build --progress=plain   --build-arg "PG_TAG=$PG_TAG"   --build-arg "MAKE_JOBS=$MAKE_JOBS"   -t "$IMAGE"   -f "$DOCKERFILE"   "$STAGE2_DIR" 2>&1 | tee "$LOG"

docker run --rm --entrypoint /bin/bash "$IMAGE" -lc   'command -v llvm-profdata-12 && command -v llvm-cov-12 &&    test -x "$PG_BIN" && strings "$PG_BIN" | grep -q __llvm_prf && "$PG_BIN" --version'

echo "$IMAGE"