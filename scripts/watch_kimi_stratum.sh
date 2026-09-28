#!/usr/bin/env bash
# Resume kimi-stratum until 60 evaluated or a hard stop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOG="${1:-artifacts/kimi-stratum/watch.log}"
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
    echo "==== $(date -Is) kimi-stratum tick ===="
    .venv/bin/python scripts/run_kimi_stratum.py --summary || true
    n=$(.venv/bin/python - <<'PY'
import json
from pathlib import Path
root=Path('results/kimi-stratum')
n=0
if root.is_dir():
  for p in root.glob('*/record.json'):
    try:
      r=json.loads(p.read_text())
    except Exception:
      continue
    if r.get('cohort')=='kimi_stratum' and r.get('status')=='evaluated':
      n+=1
print(n)
PY
)
    echo "evaluated=$n/60"
    if [[ "$n" -ge 60 ]]; then
      echo "kimi_stratum_completed"
      exit 0
    fi
    .venv/bin/python scripts/run_kimi_stratum.py --all
  } 2>&1 | tee -a "$LOG"
  n=$(.venv/bin/python - <<'PY'
import json
from pathlib import Path
root=Path('results/kimi-stratum')
n=0
if root.is_dir():
  for p in root.glob('*/record.json'):
    try:
      r=json.loads(p.read_text())
    except Exception:
      continue
    if r.get('cohort')=='kimi_stratum' and r.get('status')=='evaluated':
      n+=1
print(n)
PY
)
  if [[ "$n" -ge 60 ]]; then
    echo "kimi_stratum_completed" | tee -a "$LOG"
    exit 0
  fi
  sleep 30
done
