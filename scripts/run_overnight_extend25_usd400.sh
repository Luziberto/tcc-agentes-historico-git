#!/usr/bin/env bash
# Noite extend25 (US$ 400): Docker 08–12 → Grok → pausa → GLM.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG_DIR="$ROOT/logs"
mkdir -p "$LOG_DIR"
STAMP="$(date +%Y%m%dT%H%M%S)"
LOG="$LOG_DIR/overnight_extend25_usd400_${STAMP}.log"

GROK_LIMIT="${GROK_LIMIT:-18}"
GLM_LIMIT="${GLM_LIMIT:-14}"
DOCKER_CASES="${DOCKER_CASES:-08 09 10 11 12}"

{
  echo "=== overnight extend25 start $(date -Iseconds) ==="
  echo "GROK_LIMIT=$GROK_LIMIT GLM_LIMIT=$GLM_LIMIT DOCKER_CASES=$DOCKER_CASES"
  echo "panel snapshot (manual): anote Composer % e Other % antes de dormir"

  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  if [[ -z "${CURSOR_API_KEY:-}" ]]; then
    echo "CURSOR_API_KEY ausente em .env"
    exit 1
  fi

  echo "--- docker prefetch ---"
  if ((${#DOCKER_CASES})); then
    if ! ./scripts/ensure_docker_cases.sh $DOCKER_CASES; then
      echo "AVISO: prefetch Docker falhou; Grok pode parar no próximo caso sem imagem."
    fi
  else
    echo "skip docker prefetch (DOCKER_CASES vazio)"
  fi

  .venv/bin/python scripts/archive_bridge_failures.py "$STAMP"

  echo "--- grok block ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/grok_extend25_v1.0.json \
    --all --limit "$GROK_LIMIT"

  echo "pausa ${BRIDGE_COOLDOWN_SEC:-90}s antes do GLM"
  sleep "${BRIDGE_COOLDOWN_SEC:-90}"

  echo "--- glm block ---"
  .venv/bin/python scripts/run_observational_block.py \
    --config config/glm_extend25_v1.0.json \
    --all --limit "$GLM_LIMIT"

  echo "=== overnight extend25 end $(date -Iseconds) ==="
} 2>&1 | tee -a "$LOG"
