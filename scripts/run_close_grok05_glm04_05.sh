#!/usr/bin/env bash
# Fecha Grok case-05 (4 retries) + GLM case-04 C-r1 + case-05 D block (3).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG="$ROOT/logs/close_grok05_glm04_05_$(date +%Y%m%dT%H%M%S).log"
{
  echo "=== close grok05/glm04-05 $(date -Iseconds) ==="
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  .venv/bin/python scripts/archive_bridge_failures.py "$(date +%Y%m%dT%H%M%S)"
  echo "--- grok limit 4 (case 05 gaps) ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/grok_extend25_v1.0.json --all --limit 4
  sleep "${BRIDGE_COOLDOWN_SEC:-90}"
  echo "--- glm limit 4 (04-C-r1 + 05-D x3) ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/glm_extend25_v1.0.json --all --limit 4
  echo "=== end $(date -Iseconds) ==="
} 2>&1 | tee -a "$LOG"
