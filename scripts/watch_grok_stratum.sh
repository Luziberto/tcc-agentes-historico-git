#!/usr/bin/env bash
# Resume grok-stratum. Args: shard index, shard count (default 3).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
SHARD="${1:-}"
SHARDS="${2:-3}"
if [[ -n "$SHARD" ]]; then
  LOG="artifacts/grok-stratum/watch-${SHARD}of${SHARDS}.log"
  PY_SHARD=(--shard "$SHARD" --shards "$SHARDS")
else
  LOG="artifacts/grok-stratum/watch.log"
  PY_SHARD=()
fi
mkdir -p "$(dirname "$LOG")"
export TCC_PHASE_DIAGNOSTICS="${TCC_PHASE_DIAGNOSTICS:-1}"

if [[ -z "${CURSOR_API_KEY:-}" ]]; then
  if [[ -f .env ]]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
  fi
fi
[[ -n "${CURSOR_API_KEY:-}" ]] || { echo "CURSOR_API_KEY ausente" >&2; exit 1; }

while true; do
  {
    echo "==== $(date -Is) grok-stratum tick ===="
    .venv/bin/python scripts/run_grok_stratum.py --summary || true
    n=$(.venv/bin/python - <<'PY'
import json
from pathlib import Path
root=Path('results/grok-stratum')
n=0
if root.is_dir():
  for p in root.glob('*/record.json'):
    try:
      r=json.loads(p.read_text())
    except Exception:
      continue
    if r.get('cohort')=='grok_stratum' and r.get('status')=='evaluated':
      n+=1
print(n)
PY
)
    echo "evaluated=$n/60"
    pending=$(.venv/bin/python scripts/run_grok_stratum.py --pending "${PY_SHARD[@]}")
    echo "pending_this_half=$pending"
    if [[ "$pending" -eq 0 ]]; then
      echo "grok_stratum_shard_completed shard=${SHARD:-all}"
      exit 0
    fi
    .venv/bin/python scripts/run_grok_stratum.py --all "${PY_SHARD[@]}"
  } 2>&1 | tee -a "$LOG"
  n=$(.venv/bin/python - <<'PY'
import json
from pathlib import Path
root=Path('results/grok-stratum')
n=0
if root.is_dir():
  for p in root.glob('*/record.json'):
    try:
      r=json.loads(p.read_text())
    except Exception:
      continue
    if r.get('cohort')=='grok_stratum' and r.get('status')=='evaluated':
      n+=1
print(n)
PY
)
  pending=$(.venv/bin/python scripts/run_grok_stratum.py --pending "${PY_SHARD[@]}")
  if [[ "$pending" -eq 0 ]]; then
    echo "grok_stratum_shard_completed shard=${SHARD:-all}" | tee -a "$LOG"
    exit 0
  fi
  sleep 30
done
