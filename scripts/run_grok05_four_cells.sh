#!/usr/bin/env bash
# Quatro células Grok main-case-05 (sem --all para não vazar para case 06).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG="$ROOT/logs/grok05_four_cells_$(date +%Y%m%dT%H%M%S).log"
{
  echo "=== grok05 four cells $(date -Iseconds) ==="
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  for spec in "A 1" "A 2" "C 1" "D 1"; do
    set -- $spec
    echo "--- main-case-05-$1-grok-r$2 ---"
    .venv/bin/python scripts/run_observational_block.py \
      --config config/grok_extend25_v1.0.json \
      --case main-case-05 --condition "$1" --repetition "$2"
    sleep 15
  done
  .venv/bin/python scripts/run_observational_block.py \
    --config config/grok_extend25_v1.0.json --summary
  echo "=== end $(date -Iseconds) ==="
} 2>&1 | tee -a "$LOG"
