#!/usr/bin/env bash
# Leva US$ 20 — ver docs/WAVE_SPEND_20.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY="${ROOT}/.venv/bin/python"
GROK_LIMIT="${GROK_LIMIT:-12}"
GLM_LIMIT="${GLM_LIMIT:-10}"

if [[ -z "${CURSOR_API_KEY:-}" ]]; then
  echo "CURSOR_API_KEY não definida" >&2
  exit 1
fi

echo "=== wave-spend-20: anote % Cursor Models e Other Models no painel AGORA ==="
read -r -p "Enter para continuar com Grok limit=${GROK_LIMIT}… " _

"$PY" scripts/run_observational_block.py \
  --config config/grok_extend25_v1.0.json --all --limit "$GROK_LIMIT"

echo "=== conferir painel; Enter para GLM limit=${GLM_LIMIT} ==="
read -r -p "… " _

"$PY" scripts/run_observational_block.py \
  --config config/glm_extend25_v1.0.json --all --limit "$GLM_LIMIT"

"$PY" scripts/run_observational_block.py --config config/grok_extend25_v1.0.json --summary
"$PY" scripts/run_observational_block.py --config config/glm_extend25_v1.0.json --summary
