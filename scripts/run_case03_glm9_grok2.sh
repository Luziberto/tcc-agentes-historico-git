#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG="$ROOT/logs/case03_glm9_grok2_$(date +%Y%m%dT%H%M%S).log"
{
  echo "=== case03 glm9+grok2 $(date -Iseconds) ==="
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  .venv/bin/python scripts/archive_bridge_failures.py "$(date +%Y%m%dT%H%M%S)"
  echo "--- GLM limit 9 (caso 03 lacunas) ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/glm_extend25_v1.0.json --all --limit 9
  echo "cooldown ${BRIDGE_COOLDOWN_SEC:-90}s antes do Grok"
  sleep "${BRIDGE_COOLDOWN_SEC:-90}"
  echo "--- Grok limit 2 (retries 03) ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/grok_extend25_v1.0.json --all --limit 2
  echo "=== end $(date -Iseconds) ==="
} 2>&1 | tee -a "$LOG"
