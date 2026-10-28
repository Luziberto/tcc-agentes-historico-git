#!/usr/bin/env bash
# Espera o PID do probe terminar, pausa para o bridge, roda GLM extend25 com --limit.
set -euo pipefail
WAIT_PID="${1:?uso: glm_extend25_chain_after_pid.sh <pid> [limit]}"
LIMIT="${2:-11}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG="$ROOT/logs/glm_extend25_continue_$(date +%Y%m%dT%H%M%S).log"
cd "$ROOT"

{
  echo "=== glm chain wait pid=$WAIT_PID limit=$LIMIT start $(date -Iseconds) ==="
  while kill -0 "$WAIT_PID" 2>/dev/null; do
    echo "probe pid $WAIT_PID still running $(date -Iseconds)"
    sleep 60
  done
  echo "probe finished; bridge cooldown 90s"
  sleep 90
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  .venv/bin/python scripts/archive_bridge_failures.py "$(date +%Y%m%dT%H%M%S)"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/glm_extend25_v1.0.json \
    --all --limit "$LIMIT"
  echo "=== glm chain end $(date -Iseconds) ==="
} 2>&1 | tee -a "$LOG"
